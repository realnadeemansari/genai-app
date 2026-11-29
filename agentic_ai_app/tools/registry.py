from typing import Any
from .tools import calculate, get_weather
from .base import Tool, WeatherInput, CalculatorInput, ToolResult
import traceback

TOOLS = {
    "calculate": calculate
}

def execute_tool(name: str, arguments: dict):
    if name not in TOOLS:
        raise ValueError(f"Tool '{name}' not found.")
    return TOOLS[name](**arguments)


#=================================== Second Solution ========================================#
#                                                                                            #
#           This is for AI-Agent using tool creation and tool call from AI-Agent.            #
#                          But it uses Pydantic validation                                   #
#                                                                                            #
#=================================== Second Solution ========================================#
calculator_tool = Tool(
    name="calculate",
    description="Calculate a mathematical expression.",
    function=calculate,
    args_schema=CalculatorInput,
)

weather_tool = Tool(
    name="get_weather",
    description="Get the current weather for a city.",
    function=get_weather,
    args_schema=WeatherInput
)

#=================================== Second Solution ========================================#
#                                                                                            #
#           This is for AI-Agent using tool creation and tool call from AI-Agent.            #
#                          But it uses Pydantic validation                                   #
#                                                                                            #
#=================================== Second Solution ========================================#
def to_openai_tool(tool: Tool) -> dict:
    return {
        "type": "function",
        "name": tool.name,
        "description": tool.description,
        "parameters": tool.args_schema.model_json_schema()
    }

#=================================== Third Solution =========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                             But it uses the Agent class                                    #
#                                                                                            #
#=================================== Third Solution =========================================#
class ToolRegistry:
    def __init__(self):
        self._tools = {}
    def register(self, tool: Tool):
        self._tools[tool.name] = tool
    def get(self, name: str) -> Tool:
        if name not in self._tools:
            raise ValueError(f"Unknown tool: {name}")
        return self._tools[name]
    def list_tools(self):
        return list(self._tools.values())
    async def aexecute(self, name, arguments, tool_call_id) -> ToolResult:
        try:
            tool = self.get(name)
            validated_args = tool.args_schema.model_validate(arguments)
            output = tool.function(**validated_args.model_dump())
            return ToolResult(
                tool_call_id=tool_call_id,
                output=output,
                success=True
            )
        except Exception:
            return ToolResult(
                tool_call_id=tool_call_id,
                output=traceback.format_exc(),
                success=False
            )
#=================================== Second Solution ========================================#
#=================================== Third Solution =========================================#




#==================================== Fifth Solution ========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                            But it uses Planning and ReAct.                                 #
#                                                                                            #
#==================================== Fifth Solution ========================================#

class ToolRegistryV1:
    def __init__(self):
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        if name not in self._tools:
            raise ValueError(
                f"Unknown tool: {name}"
            )
        return self._tools[name]

    def list_tools(self) -> list[Tool]:
        return list(self._tools.values())

    def get_definitions(self) -> list[dict[str, Any]]:
        return [
            {
                "type": "function",
                "name": tool.name,
                "description": tool.description,
                "parameters": (
                    tool.args_schema.model_json_schema()
                ),
            }
            for tool in self._tools.values()
        ]

    async def aexecute(
        self,
        name: str,
        arguments: dict[str, Any],
    ) -> str:
        tool = self.get(name)
        validated_args = (
            tool.args_schema.model_validate(arguments)
        )
        result = tool.function(
            **validated_args.model_dump()
        )
        return str(result)
#==================================== Fifth Solution ========================================#