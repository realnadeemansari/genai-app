
from contextlib import AsyncExitStack
from mcp import Client

class MCPManager:
    def __init__(self, servers: dict):
        self.servers = servers
        self.clients = {}
        self.tool_registry = {}
        self.exit_stack = AsyncExitStack()

    async def connect(self):
        for server_name, url in self.servers.items():
            client = await self.exit_stack.enter_async_context(
                Client(url)
            )
            self.clients[server_name] = client
            result = await client.list_tools()
            for tool in result.tools:
                exposed_name = f"{server_name}__{tool.name}"
                if exposed_name in self.tool_registry:
                    raise ValueError(
                        f"Duplicate tool: {exposed_name}"
                    )
                self.tool_registry[exposed_name] = {
                    "server": server_name,
                    "original_name": tool.name,
                    "schema": tool.input_schema,
                    "description": tool.description or "",
                }
        return self.get_openai_tools()

    def get_openai_tools(self):
        tools = []
        for exposed_name, metadata in self.tool_registry.items():
            tools.append({
                "type": "function",
                "name": exposed_name,
                "description": metadata["description"],
                "parameters": metadata["schema"],
                "strict": False,
            })
        return tools

    async def call_tool(self, exposed_name: str, arguments: dict):
        metadata = self.tool_registry.get(exposed_name)
        if metadata is None:
            raise PermissionError("Unknown tool")
        server_name = metadata["server"]
        original_name = metadata["original_name"]
        client = self.clients[server_name]
        result = await client.call_tool(
            original_name,
            arguments,
        )
        if result.is_error:
            raise RuntimeError(
                f"Tool failed: {exposed_name}"
            )
        if result.structured_content is not None:
            return result.structured_content
        return [
            getattr(item, "text", str(item))
            for item in result.content
        ]

    async def close(self):
        await self.exit_stack.aclose()
