from openai import (
    AsyncOpenAI,
    APIConnectionError,
    APIError,
    APITimeoutError,
    OpenAI,
    RateLimitError
)
from typing import TypeVar, Type
from pydantic import BaseModel
from llm.base import LLMClient
from llm.config import LLMConfig


T = TypeVar("T", bound=BaseModel)

class OpenAIResponsesClient(LLMClient):
    def __init__(self, config: LLMConfig):
        self.config = config
        self.aclient = AsyncOpenAI(
            max_retries=3,
            timeout=30
        )
        self.client = OpenAI(
            max_retries=3,
            timeout=30
        )

    def generate(self, user_input: str, system_prompt: str | None = None) -> str:
            response = self.client.responses.create(
                model=self.config.model,
                instructions=system_prompt,
                input=user_input,
                stream=True,
                temperature=self.config.temperature,
                max_output_tokens=self.config.max_output_tokens
            )
            # return response.output_text
            return response
    
    def generate_structured(self, user_input: str, system_prompt: str | None = None, response_model: Type[T] | None = None) -> T:
        response = self.client.responses.parse(
            model=self.config.model,
            instructions=system_prompt,
            input=user_input,
            # stream=True,
            temperature=self.config.temperature,
            max_output_tokens=self.config.max_output_tokens,
            text_format=response_model
        )
        # if response_model:
        #     return response_model.parse_raw(response.output_text)
        return response.output_parsed

    async def agenerate(self, user_input: str, system_prompt: str | None = None) -> str:
        try:
            response = await self.aclient.responses.create(
                model=self.config.model,
                instructions=system_prompt,
                input=user_input,
                stream=True,
                temperature=self.config.temperature,
                max_output_tokens=self.config.max_output_tokens
            )
            return response.output_text
        except RateLimitError as e:

            raise RuntimeError(
                "LLM rate limit exceeded"
            ) from e

        except APITimeoutError as e:

            raise RuntimeError(
                "LLM request timed out"
            ) from e

        except APIConnectionError as e:

            raise RuntimeError(
                "Unable to connect to LLM service"
            ) from e

        except APIError as e:

            raise RuntimeError(
                "LLM API error"
            ) from e

    async def agenerate_structured(self, user_input: str, system_prompt: str | None = None, response_model: Type[T] | None = None) -> T:
        try:
            response = await self.aclient.responses.parse(
                model=self.config.model,
                instructions=system_prompt,
                input=user_input,
                # stream=True,
                temperature=self.config.temperature,
                max_output_tokens=self.config.max_output_tokens,
                text_format=response_model
            )
            return response.output_parsed
        except RateLimitError as e:

            raise RuntimeError(
                "LLM rate limit exceeded"
            ) from e

        except APITimeoutError as e:

            raise RuntimeError(
                "LLM request timed out"
            ) from e

        except APIConnectionError as e:

            raise RuntimeError(
                "Unable to connect to LLM service"
            ) from e

        except APIError as e:

            raise RuntimeError(
                "LLM API error"
            ) from e