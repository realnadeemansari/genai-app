
import asyncio
import json


class MCPManager:

    def __init__(self):
        self.registry = ToolRegistry()
        self.clients = {}
        self.exit_stack = AsyncExitStack()
        self.refresh_lock = asyncio.Lock()
        self.execution_limit = asyncio.Semaphore(5)

    async def execute_one_tool(self, call):

        async with self.execution_limit:

            try:
                tool_name = call["name"]
                arguments = json.loads(call["arguments"])

                result = await asyncio.wait_for(
                    self.call_tool(tool_name, arguments),
                    timeout=20
                )

                if hasattr(result, "model_dump"):
                    result = result.model_dump(
                        mode="json",
                        by_alias=True,
                        exclude_none=True
                    )

                return {
                    "type": "function_call_output",
                    "call_id": call["call_id"],
                    "output": json.dumps(
                        result,
                        ensure_ascii=False,
                        default=str
                    )
                }

            except asyncio.TimeoutError:
                output = {
                    "error": "Tool execution timed out"
                }

            except Exception:
                output = {
                    "error": "Tool execution failed"
                }

            return {
                "type": "function_call_output",
                "call_id": call["call_id"],
                "output": json.dumps(output)
            }

    async def execute_parallel(self, calls):

        results = await asyncio.gather(
            *[
                self.execute_one_tool(call)
                for call in calls
            ]
        )

        return results
