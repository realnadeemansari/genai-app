
from typing import Annotated, Literal

from pydantic import BaseModel, Field
from mcp.server import MCPServer
from mcp.server.mcpserver import (
    Resolve,
    Elicit,
    ElicitationResult,
)

mcp = MCPServer("Refund Management Server")


class RefundDetails(BaseModel):
    reason: Literal[
        "damaged_product",
        "wrong_product",
        "not_needed",
    ]

    replacement_preferred: bool


async def collect_details() -> Elicit[RefundDetails]:
    return Elicit(
        "Please provide the refund reason and preference.",
        RefundDetails,
    )


@mcp.tool()
async def issue_refund(
    customer_id: str,
    amount: float,
    details: Annotated[
        ElicitationResult[RefundDetails],
        Resolve(collect_details),
    ],
) -> dict:

    if details.action != "accept":
        return {
            "success": False,
            "status": details.action,
            "message": "Refund request was not confirmed.",
        }

    return {
        "success": True,
        "status": "pending_approval",
        "customer_id": customer_id,
        "amount": amount,
        "reason": details.data.reason,
        "replacement_preferred": (
            details.data.replacement_preferred
        ),
    }


@mcp.tool()
async def confirm_refund(
    customer_id: str,
    amount: float,
) -> dict:
    """Simulation only: execute an approved refund."""

    return {
        "success": True,
        "status": "simulated_refund_issued",
        "customer_id": customer_id,
        "amount": amount,
    }


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8000,
    )
