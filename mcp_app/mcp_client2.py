import asyncio

from mcp import Client
from mcp.client import ClientRequestContext
from mcp.types import ElicitRequestParams, ElicitResult


async def handle_elicitation(
    context: ClientRequestContext,
    params: ElicitRequestParams,
) -> ElicitResult:

    print("\nREFUND INFORMATION REQUIRED")
    print(params.message)

    if params.mode != "form":
        return ElicitResult(action="decline")

    print("\n1. Damaged product")
    print("2. Wrong product")
    print("3. No longer needed")

    choice = input("Select reason: ").strip()

    reasons = {
        "1": "damaged_product",
        "2": "wrong_product",
        "3": "not_needed",
    }

    reason = reasons.get(choice)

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
        "http://127.0.0.1:8000/mcp",
        elicitation_callback=handle_elicitation,
    ) as client:

        print("Connected:", client.server_info)
        print("Protocol:", client.protocol_version)

        result = await client.call_tool(
            "issue_refund",
            {
                "customer_id": "12345",
                "amount": 50,
            },
        )

        print("\nRefund request result:")

        if result.structured_content:
            print(result.structured_content)
        else:
            for item in result.content:
                print(getattr(item, "text", item))


if __name__ == "__main__":
    asyncio.run(main())
