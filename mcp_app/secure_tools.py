
import json
import logging
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Awaitable, Callable

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


@dataclass(frozen=True)
class UserContext:
    user_id: str
    role: str
    request_id: str


ROLE_PERMISSIONS = {
    "support": {"search_knowledge_base", "search_policies"},
    "refund_manager": {
        "search_knowledge_base",
        "search_policies",
        "issue_refund",
    },
}


class RefundArguments(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    customer_id: str = Field(min_length=1, max_length=50)
    amount: float = Field(gt=0, le=5000, allow_inf_nan=False)

    @field_validator("customer_id")
    @classmethod
    def validate_customer_id(cls, value: str) -> str:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
            raise ValueError("Invalid customer ID")
        return value


class SearchArguments(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    query: str = Field(min_length=1, max_length=500)

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Query cannot be empty")
        return value


AUDIT_PATH = Path("security_audit.jsonl")

audit_logger = logging.getLogger("security_audit")
audit_logger.setLevel(logging.INFO)
audit_logger.propagate = False

if not audit_logger.handlers:
    handler = logging.FileHandler(AUDIT_PATH, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(message)s"))
    audit_logger.addHandler(handler)


def audit_event(
    user: UserContext,
    tool_name: str,
    outcome: str,
    reason: str | None = None,
) -> None:
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request_id": user.request_id,
        "user_id": user.user_id,
        "role": user.role,
        "tool": tool_name,
        "outcome": outcome,
        "reason": reason,
    }
    audit_logger.info(json.dumps(event))


def authorize_tool(tool_name: str, user: UserContext) -> None:
    allowed = ROLE_PERMISSIONS.get(user.role, set())
    if tool_name not in allowed:
        raise PermissionError("Tool not authorized")


def validate_arguments(tool_name: str, arguments: dict[str, Any]) -> dict:
    if tool_name == "issue_refund":
        return RefundArguments.model_validate(arguments).model_dump()

    if tool_name in {"search_policies", "search_knowledge_base"}:
        return SearchArguments.model_validate(arguments).model_dump()

    raise PermissionError("Unknown or disallowed tool")


async def execute_secure_tool(
    tool_name: str,
    raw_arguments: str,
    user: UserContext,
    call_mcp_tool: Callable[[str, dict], Awaitable[Any]],
) -> dict:
    try:
        authorize_tool(tool_name, user)
    except PermissionError:
        audit_event(user, tool_name, "denied", "insufficient_permissions")
        return {"success": False, "error": "Tool not authorized"}

    try:
        arguments = json.loads(raw_arguments)
        if not isinstance(arguments, dict):
            raise ValueError("Arguments must be a JSON object")

        arguments = validate_arguments(tool_name, arguments)
    except (json.JSONDecodeError, ValueError, ValidationError, TypeError):
        audit_event(user, tool_name, "rejected", "invalid_arguments")
        return {"success": False, "error": "Invalid tool arguments"}

    try:
        result = await call_mcp_tool(tool_name, arguments)

        if getattr(result, "is_error", False):
            audit_event(user, tool_name, "failed", "mcp_tool_error")
            return {"success": False, "error": "Tool execution failed"}

        audit_event(user, tool_name, "success")
        return {"success": True, "result": result}

    except Exception:
        audit_event(user, tool_name, "failed", "unexpected_error")
        return {"success": False, "error": "Tool execution failed"}
