from contextlib import AsyncExitStack
from mcp import Client
from mcp_app.mcp_dynamic_discovery.tool_registry import ToolRegistry


class MCPManager:

    def __init__(self):
        self.registry = ToolRegistry()
        self.clients = {}
        self.exit_stack = AsyncExitStack()

    async def connect_server(self, server_name, server_url):
        client = await self.exit_stack.enter_async_context(
            Client(server_url)
        )
        self.clients[server_name] = client
        await self.discover_tools(server_name, client)

    async def discover_tools(self, server_name, client):
        response = await client.list_tools()
        self.registry.remove_server_tools(server_name)
        for tool in response.tools:
            self.registry.register(
                server_name=server_name,
                tool_name=tool.name,
                description=tool.description or "",
                input_schema=tool.input_schema,
                client=client
            )

    async def refresh_tools(self):
        for server_name, client in self.clients.items():
            await self.discover_tools(server_name, client)

    async def call_tool(self, qualified_name, arguments):
        tool = self.registry.get_tool(qualified_name)
        if not tool:
            raise ValueError(
                f"Tool not found: {qualified_name}"
            )
        client = tool["client"]
        return await client.call_tool(
            tool["tool_name"],
            arguments
        )

    async def close(self):
        await self.exit_stack.aclose()
