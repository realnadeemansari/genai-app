from mcp.server import MCPServer

mcp = MCPServer("Policy Server", version="1.0.0", description="A server for handling policy-related queries.")

POLICIES = [
    {
        "id": "refund-01",
        "text": "Standard customers can request refunds within 30 days.",
    },
    {
        "id": "refund-02",
        "text": "Premium customers can request refunds within 60 days.",
    },
    {
        "id": "shipping-01",
        "text": "Standard shipping typically takes 3 to 7 business days.",
    },
]

@mcp.tool()
def search_policies(query: str) -> list[dict[str, str]]:
    """
    Search for policies that match the given query.
    """
    keywords = query.lower().split()
    results = [policy for policy in POLICIES if any(keyword in policy["text"].lower() for keyword in keywords)]
    return results

@mcp.resource("policy://refund")
def get_refund_policy() -> str:
    return "Refunds are allowed within 30 days."

@mcp.resource("policy://category/{category}")
def get_category_policy(category: str) -> str:
    policies = {
        "refund": "Refunds are allowed within 30 days.",
        "cancellation": "Cancellation is allowed before dispatch.",
        "replacement": "Replacement is allowed for damaged products.",
    }

    return policies.get(category, "Policy not found.")

@mcp.prompt()
def investigate_refund(customer_id: str, issue: str) -> str:
    """Generate a structured refund investigation prompt."""

    return f"""
    Investigate the following refund request.

    Customer ID: {customer_id}
    Issue: {issue}

    Follow these steps:
    1. Review the refund policy.
    2. Identify the relevant eligibility conditions.
    3. Summarize the available evidence.
    4. Explain whether the request appears eligible.
    5. Do not issue a refund or bypass approval.
    """

@mcp.tool()
def create_support_ticket(
    customer_id: str,
    issue: str,
) -> dict:
    """Create a support ticket for a customer."""

    return {
        "status": "created",
        "customer_id": customer_id,
        "issue": issue,
        "ticket_id": "TICKET-1001",
    }

if __name__ == "__main__":
    mcp.run(transport="streamable-http",
            host="127.0.0.1",
            port=8000)