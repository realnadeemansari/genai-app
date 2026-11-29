import os
import asyncio
from tools.base import LLMConfig, AgentState, Tool, CalculatorInput
from tools.openai_client import OpenAIClient, OpenAIClientV1, OpenAIClientV2, OpenAIClientV3
# from tools.definitions import calculator_tool # Disabled for pydantic validation
from tools.registry import ToolRegistry, ToolRegistryV1, calculator_tool, to_openai_tool, weather_tool
from tools.agent import Agent, AgentV1, AgentV2, AgentV3
from tools.tools import calculate
from dotenv import load_dotenv

load_dotenv("../sbx.env")
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

# prompt = "What is the result of 25 + 4? And tell me how is the weather in meerut today"
# system_prompt = "You are a helpful assistant that performs takes the the decision and call the specified tool to fullfill the user requiremnt."

# config = LLMConfig(
#     model="gpt-4o",
#     temperature=0.0,
#     max_output_tokens=500
# )

#=================================== First Solution =========================================#
#                                                                                            #
#     This is the normal for AI-Agent using tool creation and tool call from AI-Agent.       #
#                                                                                            #
#=================================== First Solution =========================================#
# llm = OpenAIClient(config=config)

# async def main(llm, prompt, system_prompt=None):
#     gen_task = llm.agenerate_with_tools(
#         user_input=prompt,
#         tools=[calculator_tool],
#         system_prompt=system_prompt
#     )
#     return await asyncio.gather(gen_task)

# if __name__ == "__main__":
    # result = asyncio.run(main(llm, prompt, system_prompt))
    # print(result[0])
#=================================== First Solution =========================================#



#=================================== Second Solution ========================================#
#                                                                                            #
#           This is for AI-Agent using tool creation and tool call from AI-Agent.            #
#                          But it uses Pydantic validation                                   #
#                                                                                            #
#=================================== Second Solution ========================================#
# With Pydantic Validation
# tool_registry = ToolRegistry()
# tool_registry.register(calculator_tool)
# tool_registry.register(weather_tool)
# openai_tools = [to_openai_tool(tool) for tool in tool_registry.list_tools()]

# async def main(llm, prompt, system_prompt=None):
#     gen_task = llm.agenerate_with_tools(
#         user_input=prompt,
#         tools=openai_tools,
#         tool_registry=tool_registry,
#         system_prompt=system_prompt
#     )
#     return await asyncio.gather(gen_task)
# if __name__ == "__main__":
    # result = asyncio.run(main(llm, prompt, system_prompt))
    # print(result[0])
#================== Second Solution ========================



#=================================== Third Solution =========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                             But it uses the Agent class                                    #
#                                                                                            #
#=================================== Third Solution =========================================#
# tool_registry = ToolRegistry()
# tool_registry.register(calculator_tool)
# tool_registry.register(weather_tool)

# llm = OpenAIClientV1(config=config)
# agent = Agent(llm=llm, tool_registry=tool_registry)



# if __name__ == "__main__":
#     # result = asyncio.run(main(llm, prompt, system_prompt))
#     result = asyncio.run(agent.run(prompt, system_prompt))
#     print(result)
#=================================== Third Solution =========================================#


#=================================== Fourth Solution ========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                 But it uses the Agent class and Agent State and Memory.                    #
#                                                                                            #
#=================================== Fourth Solution ========================================#
# tool_registry = ToolRegistry()
# tool_registry.register(calculator_tool)
# tool_registry.register(weather_tool)

# llm = OpenAIClientV2(config=config)
# agent = AgentV1(llm=llm, tool_registry=tool_registry)



# if __name__ == "__main__":
#     user_input = input("Ask: ")
#     state = AgentState(user_input=user_input)
#     state.messages.append(
#         {
#             "role": "user",
#             "content": state.user_input
#         }
#     )
#     result = asyncio.run(agent.run(state=state))
#     print("Answer: ", result)
#     while user_input != "exit":
#         user_input = input("Ask: ")
#         state.messages.append(
#             {
#                 "role": "user",
#                 "content": user_input
#             }
#         )
#         result = asyncio.run(agent.run(state=state))
#         print("Answer: ", result)
#=================================== Fourth Solution ========================================#




#==================================== Fifth Solution ========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                            But it uses Planning and ReAct.                                 #
#                                                                                            #
#==================================== Fifth Solution ========================================#
#===================================== 6th Solution =========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                            But it uses Planning and ReAct.                                 #
#                                                                                            #
#===================================== 6th Solution =========================================#
# async def main():
#     config = LLMConfig(
#         model="gpt-4o",
#         temperature=0.0,
#         max_output_tokens=500
#     )
#     llm = OpenAIClientV3(config=config) # User OpenAIClientV2 for Fifth Solution, user OpenAIClientV3 for 6th solution
#     registry = ToolRegistryV1()
#     registry.register(
#         Tool(
#             name="calculate",
#             description="Calculate a mathematical expression",
#             function=calculate,
#             args_schema=CalculatorInput
#         )
#     )
#     agent = AgentV3(
#         llm=llm,
#         tool_registry=registry,
#         max_iterations=10,
#         max_tool_calls=20
#     )# User AgentV2 for Fifth Solution, user AgentV3 for 6th solution
#     answer = await agent.run(
#         """Does customer 123 qualify for a refund?"""
#     )
#     print(answer)

# if __name__ == "__main__":
#     asyncio.run(main())
#==================================== Sixth Solution ========================================#
#===================================== 6th Solution =========================================#





#===================================== 7th Solution =========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                    But it uses Planning and ReAct and Agentic RAG                          #
#                                                                                            #
#===================================== 7th Solution =========================================#

#===================================== 7th Solution =========================================#