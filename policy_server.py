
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

@mcp.tool()
def issue_refund(customer_id: str, amount: any):
    """
    Issue a refund for a given customer and order.
    """
    # In a real application, you would have logic to process the refund.
    # Here, we just return a success message for demonstration purposes.
    return {
        "status": "success",
        "message": "Simulated refund issued",
        "customer_id": customer_id,
        "amount": amount,
    }

if __name__ == "__main__":
    mcp.run()
