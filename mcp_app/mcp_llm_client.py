import asyncio
import json
import os
import sys

from mcp import Client, StdioServerParameters
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv("../sbx.env")

openai_client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

async def main():
    params = StdioServerParameters(
        command=sys.executable,
        args=["policy_server.py"],
    )
    async with Client(params) as mcp_client:
        response = await mcp_client.list_tools()
        tool_results = dict(response)["tools"]
        tools = [
            {
                "type": "function",
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.input_schema,
                "strict": False,
            }
            for tool in tool_results
        ]
        question = "Can premium customers get a refund after 45 days?"
        response = await openai_client.responses.create(
            model="gpt-4.1-mini",
            instructions=(
                "Answer policy questions using the available tools. "
                "Do not invent policy details."
            ),
            input=question,
            tools=tools,
        )
        while True:
            function_calls = [
                item for item in response.output if item.type == "function_call"
            ]
            if not function_calls:
                print(response.output_text)
                break
            tool_outputs = []
            for call in function_calls:
                result = await mcp_client.call_tool(
                    call.name,
                    json.loads(call.arguments)
                )
                if result.is_error:
                    output = {
                        "error": [
                            getattr(block, "text", str(block))
                            for block in result.content
                        ]
                    }
                else:
                    output = result.structured_content
                    if output is None:
                        output = [
                            getattr(block, "text", str(block)) for block in result.content
                        ]
                tool_outputs.append({
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": json.dumps(output, default=str),
                })
            response = await openai_client.responses.create(
                model="gpt-4.1-mini",
                instructions=(
                    "Answer policy questions using the available tools. "
                    "Do not invent policy details."
                ),
                input=[
                    *response.output,
                    *tool_outputs,
                ],
                tools=tools,
            )
if __name__ == "__main__":
    asyncio.run(main())