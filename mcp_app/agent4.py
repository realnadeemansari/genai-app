
import asyncio
import json
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from mcp_manager import MCPManager

load_dotenv("../sbx.env")
openai_client = AsyncOpenAI(
    api_key=os.environ["OPENAI_API_KEY"]
)

MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
SERVERS = {
    "policy": "http://127.0.0.1:8001/mcp",
    "customer": "http://127.0.0.1:8002/mcp",
    "payment": "http://127.0.0.1:8003/mcp",
}

async def run_agent(manager: MCPManager, query: str):
    tools = manager.get_openai_tools()
    response_input = [
        {
            "role": "user",
            "content": query,
        }
    ]
    max_rounds = 5
    for _ in range(max_rounds):
        response = await openai_client.responses.create(
            model=MODEL,
            instructions=(
                "You are an enterprise support assistant. "
                "Use the available tools to retrieve information. "
                "Never invent customer or payment information. "
                "Never claim that a simulated refund is a real refund. "
                "Do not execute sensitive actions without authorization."
            ),
            input=response_input,
            tools=tools,
        )
        output_items = [
            item.model_dump(
                mode="json",
                by_alias=True,
                exclude_none=True,
            )
            for item in response.output
        ]
        calls = [
            item for item in output_items
            if item.get("type") == "function_call"
        ]
        response_input.extend(output_items)
        if not calls:
            return response.output_text
        for call in calls:
            tool_name = call["name"]
            try:
                arguments = json.loads(call["arguments"])
                result = await manager.call_tool(
                    tool_name,
                    arguments,
                )
                tool_output = {
                    "success": True,
                    "result": result,
                }
            except Exception as exc:
                tool_output = {
                    "success": False,
                    "error": str(exc),
                }
            response_input.append({
                "type": "function_call_output",
                "call_id": call["call_id"],
                "output": json.dumps(
                    tool_output,
                    default=str,
                ),
            })
    raise RuntimeError("Maximum tool rounds exceeded")

async def main():
    manager = MCPManager(SERVERS)
    try:
        tools = await manager.connect()
        print("Connected MCP servers:")
        for server in SERVERS:
            print(server)
        print("\nDiscovered tools:")
        for tool in tools:
            print(tool["name"])
        query = input("\nAsk your question: ")
        answer = await run_agent(manager, query)
        print("\nAgent response:")
        print(answer)
    finally:
        await manager.close()


if __name__ == "__main__":
    asyncio.run(main())
