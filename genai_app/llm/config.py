from dataclasses import dataclass

@dataclass
class LLMConfig:
    model: str
    temperature: float = 0.0,
    max_output_tokens: int = 500


# With Pydantic Validation
    