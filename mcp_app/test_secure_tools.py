
import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

from secure_tools import UserContext, execute_secure_tool, AUDIT_PATH


async def main():
    mcp_calls = []

    async def fake_mcp_tool(tool_name, arguments):
        mcp_calls.append((tool_name, arguments))
        return SimpleNamespace(is_error=False, content=[])

    support_user = UserContext(
        user_id="user-101",
        role="support",
        request_id="test-denied-001",
    )

    refund_manager = UserContext(
        user_id="user-202",
        role="refund_manager",
        request_id="test-success-001",
    )

    # Test 1: support user must not execute a refund.
    denied = await execute_secure_tool(
        "issue_refund",
        '{"customer_id":"12345","amount":50}',
        support_user,
        fake_mcp_tool,
    )
    assert denied["success"] is False
    assert denied["error"] == "Tool not authorized"
    assert len(mcp_calls) == 0

    # Test 2: invalid amount must not execute a refund.
    invalid = await execute_secure_tool(
        "issue_refund",
        '{"customer_id":"12345","amount":6000}',
        refund_manager,
        fake_mcp_tool,
    )
    assert invalid["success"] is False
    assert invalid["error"] == "Invalid tool arguments"
    assert len(mcp_calls) == 0

    # Test 3: authorized, valid request reaches the fake MCP tool.
    success = await execute_secure_tool(
        "issue_refund",
        '{"customer_id":"12345","amount":50}',
        refund_manager,
        fake_mcp_tool,
    )
    assert success["success"] is True
    assert len(mcp_calls) == 1
    assert mcp_calls[0] == (
        "issue_refund",
        {"customer_id": "12345", "amount": 50.0},
    )

    # Verify the three audit events were persisted.
    audit_lines = [
        json.loads(line)
        for line in Path(AUDIT_PATH).read_text().splitlines()
        if line.strip()
    ]

    expected = {
        "test-denied-001": ("denied", "issue_refund"),
        "test-success-001": ("success", "issue_refund"),
    }

    events = {
        event["request_id"]: event
        for event in audit_lines
        if event.get("request_id") in {
            "test-denied-001",
            "test-success-001",
        }
    }

    # Two events use test-success-001, so inspect all three events below.
    relevant = [
        event for event in audit_lines
        if event.get("request_id") in {
            "test-denied-001",
            "test-invalid-001",
            "test-success-001",
        }
    ]

    assert any(e["outcome"] == "denied" for e in relevant)
    assert any(e["outcome"] == "rejected" for e in relevant)
    assert any(e["outcome"] == "success" for e in relevant)

    print("All security tests passed.")
    print("MCP executions:", len(mcp_calls))
    print("Audit events verified:", len(relevant))


if __name__ == "__main__":
    asyncio.run(main())
