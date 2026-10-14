from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Completion:
    text: str
    model: str
    input_tokens: int
    output_tokens: int


class Provider(ABC):
    """Every LLM provider the gateway talks to must look like this."""
    name: str

    @abstractmethod
    def complete(self, prompt: str, model: str, max_tokens: int = 256) -> Completion:
        ...