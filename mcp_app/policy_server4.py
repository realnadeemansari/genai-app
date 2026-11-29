
from mcp.server import MCPServer

mcp = MCPServer("Policy Server")

POLICIES = {
    "refund": "Refunds are allowed within 30 days.",
    "cancellation": "Cancellation is allowed before dispatch.",
}

@mcp.tool()
async def search_policies(query: str) -> dict:
    query = query.lower()

    results = {
        name: policy
        for name, policy in POLICIES.items()
        if query in name or query in policy.lower()
    }

    return {"results": results}

@mcp.tool()
async def get_policy(name: str) -> dict:
    return {
        "name": name,
        "policy": POLICIES.get(name, "Policy not found"),
    }

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8001)
