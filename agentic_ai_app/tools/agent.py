import json
from tools.base import AgentState, AgentStateV1, AgentPlan, LLMClient, AgentDecision
# from tools.rag import EvidenceEvaluation
from tools.registry import ToolRegistry, ToolRegistryV1
#=================================== Third Solution =========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                             But it uses the Agent class                                    #
#                                                                                            #
#=================================== Third Solution =========================================#
class Agent:
    def __init__(self, llm, tool_registry, max_iterations=10):
        self.llm = llm
        self.tool_registry = tool_registry
        self.max_iterations = max_iterations

    def get_tool_definitions(self):
        return [
            {
                "type": "function",
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.args_schema.model_json_schema()
            }
            for tool in self.tool_registry.list_tools()
        ]

    async def run(self, user_input, system_prompt=None):
        response = await self.llm.agenerate_with_tools(
            user_input=user_input,
            tools=self.get_tool_definitions(),
            system_prompt=system_prompt
        )

        for _ in range(self.max_iterations):
            if not response.tool_calls:
                return response.text
            tool_outputs = []
            for tool_call in response.tool_calls:
                arguments = json.loads(tool_call.arguments)
                result = await self.tool_registry.aexecute(
                    name=tool_call.name,
                    arguments=arguments,
                    tool_call_id=tool_call.call_id
                )
                tool_outputs.append(
                    {
                        "type": "function_call_output",
                        "call_id": result.tool_call_id,
                        "output": str(result.output)
                    }
                )
            response = await self.llm.continue_with_tool_result(
                response_id=response.response_id,
                tool_outputs=tool_outputs
            )
        raise RuntimeError("Agent exceeded maximum iterations")
#=================================== Third Solution =========================================#




#=================================== Fourth Solution ========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                 But it uses the Agent class and Agent State and Memory.                    #
#                                                                                            #
#=================================== Fourth Solution ========================================#
class AgentV1:
    def __init__(self, llm, tool_registry, max_iterations=10):
        self.llm = llm
        self.tool_registry = tool_registry
        self.max_iterations = max_iterations

    def get_tool_definitions(self):
        return [
            {
                "type": "function",
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.args_schema.model_json_schema()
            }
            for tool in self.tool_registry.list_tools()
        ]

    async def run(self, state: AgentState):
        state.iteration = 0
        state.tool_call_count = 0
        state.final_answer = None
        response = await self.llm.agenerate_with_tools(
            messages=state.messages,
            tools=self.get_tool_definitions(),
        )

        while state.iteration < self.max_iterations:
            # print(response)
            state.iteration += 1
            if not response.tool_calls:
                state.final_answer = response.text
                state.messages.append(
                    {
                        "role": "assistant",
                        "content": state.final_answer
                    }
                )
                return response.text
            
            tool_outputs = []
            for tool_call in response.tool_calls:
                arguments = json.loads(tool_call.arguments)
                result = await self.tool_registry.aexecute(
                    name=tool_call.name,
                    arguments=arguments,
                    tool_call_id=tool_call.call_id
                )
                state.tool_call_count += 1
                tool_outputs.append(
                    {
                        "type": "function_call_output",
                        "call_id": tool_call.call_id,
                        "output": result.output if result.success else f"Tool execution failed: {result.output}"
                    }
                )
            response = await self.llm.continue_with_tool_result(
                response_id=response.response_id,
                tool_outputs=tool_outputs
            )
        raise RuntimeError("Agent exceeded maximum iterations")
#=================================== Fourth Solution ========================================#





#==================================== Fifth Solution ========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                            But it uses Planning and ReAct.                                 #
#                                                                                            #
#==================================== Fifth Solution ========================================#
class AgentV2:
    def __init__(
        self,
        llm: LLMClient,
        tool_registry: ToolRegistryV1,
        max_iterations: int = 10,
        max_tool_calls: int = 20
    ):
        self.llm = llm
        self.tool_registry = tool_registry
        self.max_iterations = max_iterations
        self.max_tool_calls = max_tool_calls

    async def acreate_plan(self, state: AgentStateV1) -> None:
        system_prompt = """
Your are a planning component.
Create a concise actionable plan for completing the user's task.

Return only:
- goal
- actionable steps

Do not provide hidden reasoning.
Do not include unnecessary steps.
"""
        state.plan = await self.llm.agenerate_structured(
            messages = [
                {
                    "role": "user",
                    "content": state.user_input
                }
            ],
            system_prompt=system_prompt,
            response_model=AgentPlan
        )
    async def aexecute(
        self,
        state: AgentStateV1,
    ) -> str:
        state.iteration = 0
        state.tool_call_count = 0
        state.final_answer = None
        tools = self.tool_registry.get_definitions()
        while state.iteration < self.max_iterations:
            state.iteration += 1
            if state.current_step_count >= len(state.plan.steps):
                break
            state.current_step = state.plan.steps[state.current_step_count]
            messages = [
                {
                    "role": "user",
                    "content": state.user_input
                },
                {
                    "role": "developer",
                    "content": (
                        f"Current plan:\n"
                        f"{state.plan.steps}\n\n"
                        f"Current step:\n"
                        f"{state.current_step}\n\n"
                        f"Previous observations:\n"
                        f"{state.observations}"
                    )
                }
            ]     
            response = await self.llm.agenerate_with_tools(
                messages=messages,
                tools=tools,
                system_prompt="""
You are an execution agent.

Execute the current plan step using the available tools when necessary.

If a tool is not required, provide the answer.

Do not expose hidden chain-of-thoughts.
"""
            )
            if not response.tool_calls:
                state.final_answer = response.text
                state.current_step_count += 1
                continue
            for tool_call in response.tool_calls:
                if state.tool_call_count >= self.max_tool_calls:
                    raise RuntimeError("Maximum tool calls exceeded")
                state.tool_call_count += 1
                try:
                    result = await self.tool_registry.aexecute(name=tool_call.name, arguments=tool_call.arguments)
                except Exception as e:
                    result = f"Tool execution failed: {str(e)}"
                state.observations.append(f"{tool_call.name}: {result}")
            state.current_step_count += 1
        if state.final_answer:
            return state.final_answer
        return await self.agenerate_final_answer(state)
        
    async def agenerate_final_answer(self, state: AgentStateV1):
        messages = [
            {
                "role": "user",
                "content": state.user_input,
            },
            {
                "role": "developer",
                "content": (
                    f"Plan:\n{state.plan.steps}\n\n"
                    f"Observations:\n"
                    f"{state.observations}\n\n"
                    "Provide the final answer."
                )
            }
        ]
        response = await self.llm.agenerate(
            messages=messages,
            system_prompt="""
Answer the user using the available observations.

Do not mention internal planning, agent state, or hidden reasoning.
"""
        )
        state.final_answer = response
        return response

    async def run(self, user_input):
        state = AgentStateV1(user_input=user_input)
        await self.acreate_plan(state)
        return await self.aexecute(state)
#==================================== Fifth Solution ========================================#




#===================================== 6th Solution =========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                            But it uses Planning and ReAct.                                 #
#                                                                                            #
#===================================== 6th Solution =========================================#
class AgentV3:
    def __init__(
        self,
        llm: LLMClient,
        tool_registry: ToolRegistryV1,
        max_iterations: int = 10,
        max_tool_calls: int = 20
    ):
        self.llm = llm
        self.tool_registry = tool_registry
        self.max_iterations = max_iterations
        self.max_tool_calls = max_tool_calls

    async def acreate_plan(self, state: AgentStateV1) -> None:
        print(f"Inside acreate_plan")
        system_prompt = """
Your are a planning component.
Create a concise actionable plan for completing the user's task.

Return only:
- goal
- actionable steps

Do not provide hidden reasoning.
Do not include unnecessary steps.
"""
        state.plan = await self.llm.agenerate_structured(
            messages = [
                {
                    "role": "user",
                    "content": state.user_input
                }
            ],
            system_prompt=system_prompt,
            response_model=AgentPlan
        )
        print(f"\nInside the acreate_plan: {state.plan}\n\n")

    async def aevaluate_step(self, state: AgentStateV1, observation: str) -> AgentDecision:
        messages = [
            {
                "role": "user",
                "content": state.user_input
            },
            {
                "role": "developer",
                "content": (
                    f"Current plan:\n"
                    f"{state.plan.steps}\n\n"
                    f"Current step:\n"
                    f"{state.current_step}\n\n"
                    f"Latest observation:\n"
                    f"{observation}\n\n"
                    f"Previous observations:\n"
                    f"{state.observations}"
                )
            }
        ]
        print(f"\nInside the aevaluate_step: {state.plan}\n\n")
        return await self.llm.agenerate_structured(
            messages=messages,
            response_model=AgentDecision,
            system_prompt="""
Evaluate the latest agent observation.

Choose exactly one action:

continue:
The current plan is still alive.

replan:
The observation means the plan needs to change.

finish:
The user's task can now be answered.

Do not expose hidden chain-of-thought.
Return only the structured decision.
"""
        )

    async def areplan(self, state: AgentStateV1):
        messages = [
            {
                "role": "user",
                "content": state.user_input
            },
            {
                "role": "developer",
                "content": (
                    f"Previous plan:\n"
                    f"{state.plan.steps}\n\n"
                    f"Observations:\n"
                    f"{state.observations}"
                )
            }
        ]
        print(f"\nInside the Replan: {messages}\n\n")
        state.plan = await self.llm.agenerate_structured(
            messages=messages,
            response_model=AgentPlan,
            system_prompt="""
Create a revised actionable plan based on the latest observations.

Remove completed steps.

Do not expose hidden reasoning.
Return only the goal and actionable steps.
"""
        )
        state.current_step_count = 0
    
    async def aexecute(
        self,
        state: AgentStateV1,
    ) -> str:
        state.iteration = 0
        state.tool_call_count = 0
        state.final_answer = None
        tools = self.tool_registry.get_definitions()
        while state.iteration < self.max_iterations:
            state.iteration += 1
            if state.current_step_count >= len(state.plan.steps):
                break
            state.current_step = state.plan.steps[state.current_step_count]
            messages = [
                {
                    "role": "user",
                    "content": state.user_input
                },
                {
                    "role": "developer",
                    "content": (
                        f"Current plan:\n"
                        f"{state.plan.steps}\n\n"
                        f"Current step:\n"
                        f"{state.current_step}\n\n"
                        f"Previous observations:\n"
                        f"{state.observations}"
                    )
                }
            ]   
            print(f"Inside the aexecute: {messages}")  
            response = await self.llm.agenerate_with_tools(
                messages=messages,
                tools=tools,
                system_prompt="""
You are an execution agent.

Execute the current plan step using the available tools when necessary.

If a tool is not required, provide the answer.

Do not expose hidden chain-of-thoughts.
"""
            )
            if not response.tool_calls:
                state.final_answer = response.text
                state.current_step_count += 1
                decision = await self.aevaluate_step(state, response.text)
                # continue
            else:
                latest_observation = ""
                for tool_call in response.tool_calls:
                    if state.tool_call_count >= self.max_tool_calls:
                        raise RuntimeError("Maximum tool calls exceeded")
                    state.tool_call_count += 1
                    try:
                        result = await self.tool_registry.aexecute(name=tool_call.name, arguments=tool_call.arguments)
                    except Exception as e:
                        result = f"Tool execution failed: {str(e)}"
                    latest_observation = f"{tool_call.name}: {result}"
                    state.observations.append(latest_observation)
                decision = await self.aevaluate_step(state, latest_observation)
            print(f"Decision: {decision}")
            if decision.action == "finish":
                return await self.agenerate_final_answer(state)
            if decision.action == "replan":
                await self.areplan(state)
                continue
            if decision.action == "continue":
                state.current_step_count += 1
                continue
            raise ValueError(f"Unknown agent action: {decision.action}")
        raise RuntimeError("Maximum agent iterations exceeded")
        # if state.final_answer:
        #     return state.final_answer
        # return await self.agenerate_final_answer(state)
    
    async def agenerate_final_answer(self, state: AgentStateV1):
        messages = [
            {
                "role": "user",
                "content": state.user_input,
            },
            {
                "role": "developer",
                "content": (
                    f"Plan:\n{state.plan.steps}\n\n"
                    f"Observations:\n"
                    f"{state.observations}\n\n"
                    "Provide the final answer."
                )
            }
        ]
        print(f"Inside the agenerate_final_answer: {messages}")
        response = await self.llm.agenerate(
            messages=messages,
            system_prompt="""
Answer the user using the available observations.

Do not mention internal planning, agent state, or hidden reasoning.
"""
        )
        state.final_answer = response
        return response

    async def run(self, user_input):
        state = AgentStateV1(user_input=user_input)
        await self.acreate_plan(state)
        return await self.aexecute(state)
#===================================== 6th Solution =========================================#




#===================================== 7th Solution =========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                            But it uses Planning and ReAct.                                 #
#                                                                                            #
#===================================== 7th Solution =========================================#
# class AgentV4:
#     def __init__(
#         self,
#         llm: LLMClient,
#         tool_registry: ToolRegistryV1,
#         max_iterations: int = 10,
#         max_tool_calls: int = 20,
#         max_retrievals=3,
#     ):
#         self.llm = llm
#         self.tool_registry = tool_registry
#         self.max_iterations = max_iterations
#         self.max_tool_calls = max_tool_calls
#         self.max_retrievals = max_retrievals

#     async def aevaluate_evidence(
#         self,
#         state,
#     ):
#         documents = "\n\n".join(state.retrieved_documents)
#         return await self.llm.generate_structured(
#             messages=[
#                 {
#                     "role": "user",
#                     "content": state.user_query,
#                 },
#                 {
#                     "role": "developer",
#                     "content": (
#                         f"Retrieved evidence:\n"
#                         f"{documents}"
#                     ),
#                 },
#             ],
#             response_model=EvidenceEvaluation,
#             system_prompt="""
#     Determine whether the retrieved evidence
#     is sufficient to answer the user's question.

#     Return:

#     sufficient:
#     true if the evidence directly supports
#     a reliable answer.

#     reason:
#     short explanation.

#     next_action:
#     what information should be retrieved if
#     the evidence is insufficient.

#     Do not expose hidden reasoning.
#     """,
#         )

#     async def acreate_plan(self, state: AgentStateV1) -> None:
#         print(f"Inside acreate_plan")
#         system_prompt = """
# Your are a planning component.
# Create a concise actionable plan for completing the user's task.

# Return only:
# - goal
# - actionable steps

# Do not provide hidden reasoning.
# Do not include unnecessary steps.
# """
#         state.plan = await self.llm.agenerate_structured(
#             messages = [
#                 {
#                     "role": "user",
#                     "content": state.user_input
#                 }
#             ],
#             system_prompt=system_prompt,
#             response_model=AgentPlan
#         )
#         print(f"\nInside the acreate_plan: {state.plan}\n\n")

#     async def aevaluate_step(self, state: AgentStateV1, observation: str) -> AgentDecision:
#         messages = [
#             {
#                 "role": "user",
#                 "content": state.user_input
#             },
#             {
#                 "role": "developer",
#                 "content": (
#                     f"Current plan:\n"
#                     f"{state.plan.steps}\n\n"
#                     f"Current step:\n"
#                     f"{state.current_step}\n\n"
#                     f"Latest observation:\n"
#                     f"{observation}\n\n"
#                     f"Previous observations:\n"
#                     f"{state.observations}"
#                 )
#             }
#         ]
#         print(f"\nInside the aevaluate_step: {state.plan}\n\n")
#         return await self.llm.agenerate_structured(
#             messages=messages,
#             response_model=AgentDecision,
#             system_prompt="""
# Evaluate the latest agent observation.

# Choose exactly one action:

# continue:
# The current plan is still alive.

# replan:
# The observation means the plan needs to change.

# finish:
# The user's task can now be answered.

# Do not expose hidden chain-of-thought.
# Return only the structured decision.
# """
#         )

#     async def agenerate_answer(self, state,):
#         context = "\n\n".join(
#             state.retrieved_documents
#         )
#         response = await self.llm.generate(
#             messages=[
#                 {
#                     "role": "user",
#                     "content": state.user_query,
#                 },
#                 {
#                     "role": "developer",
#                     "content": (
#                         "Answer using only the "
#                         "following evidence:\n\n"
#                         f"{context}"
#                     ),
#                 },
#             ],
#             system_prompt="""
#     Answer the user's question using the
#     provided evidence.

#     If the evidence does not support a claim,
#     say that the information is unavailable.

#     Do not invent facts.
#     """,
#         )
#         return response

#     async def areplan(self, state: AgentStateV1):
#         messages = [
#             {
#                 "role": "user",
#                 "content": state.user_input
#             },
#             {
#                 "role": "developer",
#                 "content": (
#                     f"Previous plan:\n"
#                     f"{state.plan.steps}\n\n"
#                     f"Observations:\n"
#                     f"{state.observations}"
#                 )
#             }
#         ]
#         print(f"\nInside the Replan: {messages}\n\n")
#         state.plan = await self.llm.agenerate_structured(
#             messages=messages,
#             response_model=AgentPlan,
#             system_prompt="""
# Create a revised actionable plan based on the latest observations.

# Remove completed steps.

# Do not expose hidden reasoning.
# Return only the goal and actionable steps.
# """
#         )
#         state.current_step_count = 0
    
#     async def aexecute(
#         self,
#         state: AgentStateV1,
#     ) -> str:
#         state.iteration = 0
#         state.tool_call_count = 0
#         state.final_answer = None
#         tools = self.tool_registry.get_definitions()
#         while state.iteration < self.max_iterations:
#             state.iteration += 1
#             if state.current_step_count >= len(state.plan.steps):
#                 break
#             state.current_step = state.plan.steps[state.current_step_count]
#             messages = [
#                 {
#                     "role": "user",
#                     "content": state.user_input
#                 },
#                 {
#                     "role": "developer",
#                     "content": (
#                         f"Current plan:\n"
#                         f"{state.plan.steps}\n\n"
#                         f"Current step:\n"
#                         f"{state.current_step}\n\n"
#                         f"Previous observations:\n"
#                         f"{state.observations}"
#                     )
#                 }
#             ]   
#             print(f"Inside the aexecute: {messages}")  
#             response = await self.llm.agenerate_with_tools(
#                 messages=messages,
#                 tools=tools,
#                 system_prompt="""
# You are an execution agent.

# Execute the current plan step using the available tools when necessary.

# If a tool is not required, provide the answer.

# Do not expose hidden chain-of-thoughts.
# """
#             )
#             if not response.tool_calls:
#                 state.final_answer = response.text
#                 state.current_step_count += 1
#                 decision = await self.aevaluate_step(state, response.text)
#                 # continue
#             else:
#                 latest_observation = ""
#                 for tool_call in response.tool_calls:
#                     if state.tool_call_count >= self.max_tool_calls:
#                         raise RuntimeError("Maximum tool calls exceeded")
#                     state.tool_call_count += 1
#                     try:
#                         result = await self.tool_registry.aexecute(name=tool_call.name, arguments=tool_call.arguments)
#                     except Exception as e:
#                         result = f"Tool execution failed: {str(e)}"
#                     latest_observation = f"{tool_call.name}: {result}"
#                     state.observations.append(latest_observation)
#                 decision = await self.aevaluate_step(state, latest_observation)
#             print(f"Decision: {decision}")
#             if decision.action == "finish":
#                 return await self.agenerate_final_answer(state)
#             if decision.action == "replan":
#                 await self.areplan(state)
#                 continue
#             if decision.action == "continue":
#                 state.current_step_count += 1
#                 continue
#             raise ValueError(f"Unknown agent action: {decision.action}")
#         raise RuntimeError("Maximum agent iterations exceeded")
#         # if state.final_answer:
#         #     return state.final_answer
#         # return await self.agenerate_final_answer(state)
    
#     async def agenerate_final_answer(self, state: AgentStateV1):
#         messages = [
#             {
#                 "role": "user",
#                 "content": state.user_input,
#             },
#             {
#                 "role": "developer",
#                 "content": (
#                     f"Plan:\n{state.plan.steps}\n\n"
#                     f"Observations:\n"
#                     f"{state.observations}\n\n"
#                     "Provide the final answer."
#                 )
#             }
#         ]
#         print(f"Inside the agenerate_final_answer: {messages}")
#         response = await self.llm.agenerate(
#             messages=messages,
#             system_prompt="""
# Answer the user using the available observations.

# Do not mention internal planning, agent state, or hidden reasoning.
# """
#         )
#         state.final_answer = response
#         return response

#     async def run(self, user_input):
#         state = AgentStateV1(user_input=user_input)
#         await self.acreate_plan(state)
#         return await self.aexecute(state)
#===================================== 6th Solution =========================================#