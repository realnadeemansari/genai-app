
from mcp.server.mcpserver import MCPServer, Context

mcp = MCPServer("Policy Subscription Server")

POLICIES = {
    "refund": {
        "version": 1,
        "content": "Refunds are allowed within 30 days."
    }
}


@mcp.resource("policy://{name}")
def get_policy(name: str) -> str:
    policy = POLICIES.get(name)
    if policy is None:
        raise ValueError("Policy not found")
    return (
        f"Version: {policy['version']}\n"
        f"Policy: {policy['content']}"
    )


@mcp.tool()
async def update_policy(
    name: str,
    content: str,
    ctx: Context,
) -> dict:
    if name not in POLICIES:
        raise ValueError("Policy not found")
    POLICIES[name]["version"] += 1
    POLICIES[name]["content"] = content
    uri = f"policy://{name}"
    await ctx.notify_resource_updated(uri)
    return {
        "success": True,
        "uri": uri,
        "version": POLICIES[name]["version"],
        "message": "Policy updated successfully."
    }

from mcp.server.mcpserver import Context

@mcp.tool()
async def enable_reporting(ctx: Context):
    def generate_report() -> str:
        return "Monthly policy report generated."
    mcp.add_tool(generate_report)
    await ctx.notify_tools_changed()
    return {"success": True}


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8000,
    )
