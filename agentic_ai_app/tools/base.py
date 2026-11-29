from dataclasses import dataclass, field
from typing import Callable, Type, Any
from pydantic import BaseModel, Field
from abc import ABC, abstractmethod


class LLMClient(ABC):
    @abstractmethod
    async def agenerate_with_tools(self, user_input: str, tools: list, system_prompt: str | None = None) -> str:
        pass

@dataclass
class LLMConfig:
    model: str
    temperature: float = 0.0,
    max_output_tokens: int = 500


#=================================== Second Solution ========================================#
#                                                                                            #
#           This is for AI-Agent using tool creation and tool call from AI-Agent.            #
#                          But it uses Pydantic validation                                   #
#                                                                                            #
#=================================== Second Solution ========================================#
#=================================== Third Solution =========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                             But it uses the Agent class                                    #
#                                                                                            #
#=================================== Third Solution =========================================#
@dataclass
class Tool:
    name: str
    description: str
    function: Callable
    args_schema: Type[BaseModel]

class CalculatorInput(BaseModel):
    expression: str = Field(description="Mathematical expression to calculate")

class WeatherInput(BaseModel):
    city: str = Field(description="City name")
#=================================== Second Solution ========================================#


class ToolResult(BaseModel):
    tool_call_id: str
    output: str
    success: bool

class LLMResponse:
    def __init__(self, text: str | None = None, tool_calls=None, response_id: str | None = None):
        self.text = text
        self.tool_calls = tool_calls or []
        self.response_id = response_id
#=================================== Third Solution =========================================#



#=================================== Fourth Solution ========================================#
#                                                                                            #
#          This is for AI-Agent using tool creation and tool call from AI-Agent.             #
#                 But it uses the Agent class and Agent State and Memory.                    #
#                                                                                            #
#=================================== Fourth Solution ========================================#
@dataclass
class AgentState:
    user_input: str
    messages: list[dict[str, Any]] = field(default_factory=list)
    iteration: int = 0
    tool_call_count: int = 0
    final_answer: str | None = None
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
class AgentPlan(BaseModel):
    goal: str = Field(description="Goal that needs to be achieved.")
    steps: list[str] = Field(description="Returned steps that needs to executed sequencially.")

@dataclass
class ToolCall:
    call_id: str
    name: str
    arguments: dict[str, Any]

@dataclass
class LLMResponseV1:
    text: str | None = None
    tool_calls: list[ToolCall] = field(default_factory=list)
    response_id: str | None = None

@dataclass
class AgentStateV1:
    user_input: str
    messages: list[dict[str, Any]] = field(default_factory=list)
    plan: AgentPlan | None = None
    current_step_count: int = 0
    current_step: str | None = None
    observations: list[str] = field(default_factory=list)
    iteration: int = 0
    tool_call_count: int = 0
    retrieved_documents: list[str] = field(default_factory=list)
    search_queries: list[str] = field(default_factory=list)
    retrieval_count: int = 0
    final_answer: str | None = None
#==================================== Fifth Solution ========================================#

class AgentDecision(BaseModel):
    action: str
    next_step: str | None = None
    reason: str
#===================================== 6th Solution =========================================#

#===================================== 7th Solution =========================================#