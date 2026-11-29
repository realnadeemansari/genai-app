
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from mcp.server import MCPServer
from mcp.server.mcpserver import (
    Resolve,
    Elicit,
    ElicitationResult,
)

mcp = MCPServer("Refund Clarification Server")


class RefundDetails(BaseModel):
    reason: Literal[
        "damaged_product",
        "wrong_product",
        "not_needed",
    ] = Field(
        description="Select the reason for requesting a refund"
    )

    replacement_preferred: bool = Field(
        description="Would you prefer a replacement instead?"
    )


async def collect_refund_details() -> Elicit[RefundDetails]:
    return Elicit(
        message=(
            "Please provide additional information "
            "about your refund request."
        ),
        schema=RefundDetails,
    )


@mcp.tool()
async def collect_refund_request(
    details: Annotated[
        ElicitationResult[RefundDetails],
        Resolve(collect_refund_details),
    ],
) -> dict:

    if details.action == "accept":

        return {
            "status": "accepted",
            "reason": details.data.reason,
            "replacement_preferred": (
                details.data.replacement_preferred
            ),
            "message": "Refund information collected successfully.",
        }

    if details.action == "decline":
        return {
            "status": "declined",
            "message": "User declined to provide refund details.",
        }

    return {
        "status": "cancelled",
        "message": "User cancelled the refund information request.",
    }


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8002,
    )
