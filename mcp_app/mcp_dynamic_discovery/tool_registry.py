class ToolRegistry:

    def __init__(self):
        self.tools = {}

    def register(
        self,
        server_name,
        tool_name,
        description,
        input_schema,
        client
    ):
        qualified_name = f"{server_name}__{tool_name}"
        self.tools[qualified_name] = {
            "server": server_name,
            "tool_name": tool_name,
            "description": description,
            "input_schema": input_schema,
            "client": client
        }

    def get_tool(self, tool_name):
        return self.tools.get(tool_name)

    def get_all_tools(self):
        return self.tools

    def remove_server_tools(self, server_name):
        self.tools = {
            name: tool
            for name, tool in self.tools.items()
            if tool["server"] != server_name
        }
