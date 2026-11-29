import asyncio
import sys

from mcp import Client, StdioServerParameters

async def main():
    params = StdioServerParameters(
        command=sys.executable,
        args=["policy_server.py"],
    )
    async with Client(params) as client:
        response = await client.list_tools()
        tools = dict(response)["tools"]

        for tool in tools:
            print(f"Tool: {tool.name}")
            print(f"Description: {tool.description}")

        result = await client.call_tool(
            "search_policies",
            {"query": "premium refund"},
        )
        print("Result:", result, type(result), dict(result))

if __name__ == "__main__":
    asyncio.run(main())