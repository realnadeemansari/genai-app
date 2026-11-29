
class ToolRegistry:

    def __init__(self):
        self.tools = {}

    def register(
        self,
        server_name,
        tool_name,
        description,
        input_schema,
        client,
        category,
        allowed_roles
    ):
        qualified_name = f"{server_name}__{tool_name}"

        self.tools[qualified_name] = {
            "server": server_name,
            "tool_name": tool_name,
            "description": description,
            "input_schema": input_schema,
            "client": client,
            "category": category,
            "allowed_roles": set(allowed_roles)
        }

    def get_all_tools(self):
        return self.tools

    def get_tool(self, name):
        return self.tools.get(name)

    def remove_server_tools(self, server_name):
        self.tools = {
            name: tool
            for name, tool in self.tools.items()
            if tool["server"] != server_name
        }
