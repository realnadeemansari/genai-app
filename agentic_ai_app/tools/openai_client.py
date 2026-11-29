import json
from openai import AsyncOpenAI
from .registry import execute_tool, ToolRegistry
from .base import LLMClient, LLMResponse, LLMResponseV1, LLMConfig, ToolCall
from typing import Any, TypeVar, Type
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


#=================================== First Solution =========================================#
#                                                                                            #
#     This is the normal for AI-Agent using tool creation and tool call from AI-Agent.       #
#                                                                                            #
#=================================== First Solution =========================================#
#=================================== Second Solution ========================================#
#                                                                                            #
#           This is for AI-Agent using tool creation and tool call from AI-Agent.            #
#                          But it uses Pydantic validation                                   #
#                                                                                            #
#=================================== Second Solution ========================================#
class OpenAIClient(LLMClient):
    def __init__(self, config):
        self.config = config
        self.client = AsyncOpenAI(
            max_retries=3,
            timeout=30
        )

    async def agenerate_with_tools(
        self,
        user_input: str,
        tools: list,
        system_prompt: str | None = None,
        tool_registry=None
    ):
        response = await self.client.responses.create(
            model=self.config.model,
            input=user_input,
            instructions=system_prompt,
            tools=tools
        )
        count = 0
        while True:
            tool_calls = [item for item in response.output if item.type == "function_call"]
            if not tool_calls:
                return response.output_text
            tool_outputs = []
            for tool_call in tool_calls:
                arguments = json.loads(tool_call.arguments)
                if tool_registry:
                    tool = tool_registry.get(tool_call.name)
                    validated_args = tool.args_schema.model_validate(arguments)
                    result = tool.function(**validated_args.model_dump())
                else: 
                    result = execute_tool(tool_call.name, arguments)
                tool_outputs.append({
                    "type": "function_call_output",
                    "call_id": tool_call.call_id,
                    "output": str(result)
                })
            response = await self.client.responses.create(
                model=self.config.model,
                input=tool_outputs,
                previous_response_id=response.id
            )
            count += 1
#=================================== First Solution =========================================#
#=================================== Second Solution ========================================#


#=================================== Third Solution =========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                             But it uses the Agent class                                    #
#                                                                                            #
#=================================== Third Solution =========================================#
# With Agent class and separation
class OpenAIClientV1(LLMClient):
    def __init__(self, config):
        self.config = config
        self.client = AsyncOpenAI(
            max_retries=3,
            timeout=30
        )

    async def agenerate_with_tools(
        self,
        user_input: str,
        tools: list,
        system_prompt: str | None = None,
    ):
        response = await self.client.responses.create(
            model=self.config.model,
            input=user_input,
            instructions=system_prompt,
            tools=tools
        )
        tool_calls = [item for item in response.output if item.type == "function_call"]
        return LLMResponse(
            text=response.output_text,
            tool_calls=tool_calls,
            response_id=response.id,
        )

    async def continue_with_tool_result(self, response_id, tool_outputs):
        response = await self.client.responses.create(
            model=self.config.model,
            input=tool_outputs,
            previous_response_id=response_id
        )
        tool_calls = [item for item in response.output if item.type == "function_call"]
        return LLMResponse(
            text=response.output_text,
            tool_calls=tool_calls,
            response_id=response.id,
        )
#=================================== Third Solution =========================================#




#=================================== Fourth Solution ========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                 But it uses the Agent class and Agent State and Memory.                    #
#                                                                                            #
#=================================== Fourth Solution ========================================#
class OpenAIClientV2(LLMClient):
    def __init__(self, config):
        self.config = config
        self.client = AsyncOpenAI(
            max_retries=3,
            timeout=30
        )

    async def agenerate_with_tools(
        self,
        messages: list,
        tools: list,
        system_prompt: str | None = None,
    ):
        response = await self.client.responses.create(
            model=self.config.model,
            input=messages,
            instructions=system_prompt,
            tools=tools
        )
        tool_calls = [item for item in response.output if item.type == "function_call"]
        return LLMResponse(
            text=None if tool_calls else response.output_text,
            tool_calls=tool_calls,
            response_id=response.id,
        )

    async def continue_with_tool_result(self, response_id, tool_outputs):
        response = await self.client.responses.create(
            model=self.config.model,
            input=tool_outputs,
            previous_response_id=response_id
        )
        tool_calls = [item for item in response.output if item.type == "function_call"]
        return LLMResponse(
            text=None if tool_calls else response.output_text,
            tool_calls=tool_calls,
            response_id=response.id,
        )
#=================================== Fourth Solution ========================================#





#==================================== Fifth Solution ========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                            But it uses Planning and ReAct.                                 #
#                                                                                            #
#==================================== Fifth Solution ========================================#
class OpenAIClientV3(LLMClient):
    def __init__(self, config: LLMConfig):
        self.config = config
        self.client = AsyncOpenAI(
            max_retries=3,
            timeout=30.0,
        )

    async def agenerate(
        self,
        messages: list[dict[str, Any]],
        system_prompt: str | None = None,
    ) -> str:
        response = await self.client.responses.create(
            model=self.config.model,
            instructions=system_prompt,
            input=messages,
            max_output_tokens=self.config.max_output_tokens,
        )
        return response.output_text

    async def agenerate_structured(
        self,
        messages: list[dict[str, Any]],
        response_model: Type[T],
        system_prompt: str | None = None,
    ):
        response = await self.client.responses.parse(
            model=self.config.model,
            instructions=system_prompt,
            input=messages,
            text_format=response_model,
            max_output_tokens=self.config.max_output_tokens,
        )
        return response.output_parsed

    async def agenerate_with_tools(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        system_prompt: str | None = None,
    ) -> LLMResponseV1:
        response = await self.client.responses.create(
            model=self.config.model,
            instructions=system_prompt,
            input=messages,
            tools=tools,
            max_output_tokens=self.config.max_output_tokens,
        )
        tool_calls = []
        for item in response.output:
            if item.type == "function_call":
                tool_calls.append(
                    ToolCall(
                        call_id=item.call_id,
                        name=item.name,
                        arguments=json.loads(
                            item.arguments
                        ),
                    )
                )
        return LLMResponseV1(
            text=response.output_text
            if not tool_calls
            else None,
            tool_calls=tool_calls,
            response_id=response.id,
        )
#==================================== Fifth Solution ========================================#