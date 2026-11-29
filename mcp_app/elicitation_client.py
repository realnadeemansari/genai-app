
import asyncio

from mcp import Client
from mcp.client import ClientRequestContext
from mcp.types import (
    ElicitRequestParams,
    ElicitResult,
)


async def handle_elicitation(
    context: ClientRequestContext,
    params: ElicitRequestParams,
) -> ElicitResult:

    print("\nMCP ELICITATION REQUEST")
    print("=======================")

    print("Question:", params.message)
    print("Mode:", params.mode)

    if params.mode != "form":
        return ElicitResult(action="decline")

    print("\nRequested schema:")
    print(params.requested_schema)

    print("\nSelect refund reason:")
    print("1. Damaged product")
    print("2. Wrong product")
    print("3. No longer needed")

    choice = input("Enter choice: ").strip()

    reason_mapping = {
        "1": "damaged_product",
        "2": "wrong_product",
        "3": "not_needed",
    }

    reason = reason_mapping.get(choice)

    if reason is None:
        return ElicitResult(action="cancel")

    replacement = input(
        "Would you prefer a replacement? (yes/no): "
    ).strip().lower()

    if replacement not in ("yes", "no"):
        return ElicitResult(action="cancel")

    return ElicitResult(
        action="accept",
        content={
            "reason": reason,
            "replacement_preferred": replacement == "yes",
        },
    )


async def main():

    async with Client(
        "http://127.0.0.1:8002/mcp",
        elicitation_callback=handle_elicitation,
    ) as client:

        tools = await client.list_tools()

        print("Available MCP tools:")

        for tool in tools.tools:
            print(tool.name)
            print("Input schema:", tool.input_schema)

        print("\nCalling refund clarification tool...")

        result = await client.call_tool(
            "collect_refund_request",
            {},
        )

        print("\nFINAL RESULT")

        if result.structured_content:
            print(result.structured_content)
        else:
            for content in result.content:
                print(getattr(content, "text", content))


if __name__ == "__main__":
    asyncio.run(main())
