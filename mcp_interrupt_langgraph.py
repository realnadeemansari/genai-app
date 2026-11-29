
import asyncio
import json
import os
import sys
from typing import Any, TypedDict

from mcp import Client, StdioServerParameters
from openai import AsyncOpenAI
from langgraph.graph import StateGraph, START, END

from rag_retriever import retriever
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver
import traceback
from langgraph.errors import GraphInterrupt

openai_client = AsyncOpenAI(
    api_key=os.environ["OPENAI_API_KEY"],
    timeout=30.0,
)

MODEL = "gpt-4.1-mini"
MAX_TOOL_ROUNDS = 5
TOOL_TIMEOUT = 10

TOOLS = [
    {
        "type": "function",
        "name": "search_knowledge_base",
        "description": "Search internal documents using RAG.",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "search_policies",
        "description": "Search company policies using MCP.",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
            "type": "function",
            "name": "issue_refund",
            "description": "Issue a refund for a given customer and order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {"type": "string"},
                    "amount": {"type": "number"}
                },
                "required": ["customer_id", "amount"],
                "additionalProperties": False,
            },
            "strict": True,
        },
]

ALLOWED_TOOLS = {
    "search_knowledge_base",
    "search_policies",
    "issue_refund",
}


class AgentState(TypedDict):
    response_input: list[Any]
    pending_calls: list[Any]
    answer: str
    tool_rounds: int


def serialize_output(value: Any) -> str:
    return json.dumps(value, default=str)


async def main():
    params = StdioServerParameters(
        command=sys.executable,
        args=["policy_server.py"],
    )

    async with Client(params) as mcp_client:

        async def agent_node(state: AgentState):
            response = await openai_client.responses.create(
                model=MODEL,
                instructions=(
                    "You are an enterprise assistant. Use RAG for "
                    "internal knowledge and MCP for company policies. "
                    "Base answers on tool evidence. Never invent facts."
                ),
                input=state["response_input"],
                tools=TOOLS,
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

            return {
                "response_input": [
                    *state["response_input"],
                    *output_items,
                ],
                "pending_calls": calls,
                "answer": response.output_text if not calls else "",
            }

            # calls = [
            #     item for item in response.output
            #     if item.type == "function_call"
            # ]

            # updated_input = [
            #     *state["response_input"],
            #     *response.output,
            # ]

            # return {
            #     "response_input": updated_input,
            #     "pending_calls": calls,
            #     "answer": response.output_text if not calls else "",
            # }

        async def tools_node(state: AgentState):
            outputs = []
            print("Pending calls: ", state["pending_calls"])
            for call in state["pending_calls"]:
                if call['name'] not in ALLOWED_TOOLS:
                    output = {"error": "Tool is not allowed."}
                else:
                    try:
                        arguments = json.loads(call['arguments'])
                        query = arguments.get("query")
                        customer_id = arguments.get("customer_id")
                        amount = arguments.get("amount")

                        # if not isinstance(query, str) or not query.strip():
                        #     raise ValueError("A non-empty query is required.")

                        if call['name'] == "search_policies":
                            result = await asyncio.wait_for(
                                mcp_client.call_tool(
                                    "search_policies",
                                    {"query": query},
                                ),
                                timeout=TOOL_TIMEOUT,
                            )
                            if result.is_error:
                                raise RuntimeError("MCP tool execution failed.")

                            output = result.structured_content

                            if output is None:
                                output = [
                                    getattr(block, "text", str(block))
                                    for block in result.content
                                ]

                        elif call['name'] == "issue_refund":
                            print(f"Issuing refund for customer_id: {customer_id}, amount: {amount}")
                            if not isinstance(customer_id, str) or not customer_id.strip():
                                raise ValueError("A non-empty customer_id is required.")
                            if not isinstance(amount, (int, float)) or amount <= 0:
                                raise ValueError("A positive amount is required.")
                            decision = interrupt(
                                {
                                    "message": f"Are you sure you want to issue a refund of ${amount} for customer ID {customer_id}? (yes/no)"
                                }
                            )
                            if decision not in ("yes", "no"):
                                raise ValueError("Decision must be 'yes' or 'no'")
                            if "yes" == decision:
                                result = await asyncio.wait_for(
                                    mcp_client.call_tool(
                                        "issue_refund",
                                        {"customer_id": customer_id, "amount": amount},
                                    ),
                                    timeout=TOOL_TIMEOUT,
                                )
                                print(f"Refund result: {result}")
                                if result.is_error:
                                    raise RuntimeError("MCP tool execution failed.")
                                output = result.structured_content
                                print(f"Refund output: {output}")
                                if output is None:
                                    output = [
                                        getattr(block, "text", str(block))
                                        for block in result.content
                                    ]
                                    output = [json.loads(block) for block in output]
                                    print(f"Refund output from content: {output}")
                            else:
                                output = {'success': False, "message": "Refund request rejected by user."}

                        else:
                            result = await asyncio.wait_for(
                                asyncio.to_thread(
                                    retriever().search,
                                    query=query,
                                    top_k=5,
                                ),
                                timeout=TOOL_TIMEOUT,
                            )
                            output = result
                    except GraphInterrupt as exc:
                        print(f"Graph interrupted for tool {call['name']}: {exc}")
                        raise
                    except asyncio.TimeoutError:
                        output = {"error": "Tool timed out."}
                    except (ValueError, json.JSONDecodeError) as exc:
                        output = {"error": str(exc)}
                        print(f"Error during tool execution: {exc}")
                    except Exception as exc:
                        output = {"error": "Tool execution failed."}
                        traceback.print_exc()

                outputs.append({
                    "type": "function_call_output",
                    "call_id": call['call_id'],
                    "output": serialize_output(output),
                })

            return {
                "response_input": [
                    *state["response_input"],
                    *outputs,
                ],
                "pending_calls": [],
                "tool_rounds": state["tool_rounds"] + 1,
            }

        def route_after_agent(state: AgentState):
            if not state["pending_calls"]:
                return END

            if state["tool_rounds"] >= MAX_TOOL_ROUNDS:
                return "limit"

            return "tools"

        def limit_node(state: AgentState):
            return {
                "answer": (
                    "I couldn't complete the request within the "
                    "maximum tool-call limit."
                ),
                "pending_calls": [],
            }
        builder = StateGraph(AgentState)

        builder.add_node("agent", agent_node)
        builder.add_node("tools", tools_node)
        builder.add_node("limit", limit_node)

        builder.add_edge(START, "agent")
        builder.add_conditional_edges(
            "agent",
            route_after_agent,
        )
        builder.add_edge("tools", "agent")
        builder.add_edge("limit", END)

        checkpointer = InMemorySaver()
        graph = builder.compile(checkpointer=checkpointer)

        config = {
            "configurable": {
                "thread_id": "refund-request-001"
            }
        }
        # graph = builder.compile()

        result = await graph.ainvoke({
            "response_input": [
                {
                    "role": "user",
                    "content": (
                        "Issue a refund of $50 for customer ID 12345."
                    ),
                }
            ],
            "pending_calls": [],
            "answer": "",
            "tool_rounds": 0,
        },
        config=config
        )
        print("Review request:", result)
        decision = input("Enter yes or no: ").strip().lower()
        result = await graph.ainvoke(
            Command(resume=decision),
            config=config
        )
        print(result["answer"])


if __name__ == "__main__":
    asyncio.run(main())
