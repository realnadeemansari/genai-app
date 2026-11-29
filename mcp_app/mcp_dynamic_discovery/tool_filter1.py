
class ToolFilter:

    def __init__(self, registry, metadata):
        self.registry = registry
        self.metadata = metadata

    def filter_tools(self, categories, user_role):

        selected_tools = []

        for name, tool in self.registry.get_all_tools().items():

            metadata = self.metadata.get(name)

            if not metadata:
                continue

            if metadata["category"] not in categories:
                continue

            if user_role not in metadata["allowed_roles"]:
                continue

            selected_tools.append(tool)

        return selected_tools
