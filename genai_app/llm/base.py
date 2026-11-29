from abc import ABC, abstractmethod
from typing import Type, TypeVar
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

class LLMClient(ABC):
    @abstractmethod
    def generate(self, user_input: str, system_prompt: str | None = None) -> str:
        pass

    @abstractmethod
    def generate_structured(self, user_input: str, system_prompt: str | None = None, response_model: Type[T] | None = None) -> T:
        pass

    @abstractmethod
    async def agenerate(self, user_input: str, system_prompt: str | None = None) -> str:
        pass

    @abstractmethod
    async def agenerate_structured(self, user_input: str, system_prompt: str | None = None, response_model: Type[T] | None = None) -> T:
        pass