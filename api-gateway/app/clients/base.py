from abc import ABC, abstractmethod
from typing import Optional


class BaseLLMClient(ABC):
    """Abstract base class for all LLM clients."""

    @abstractmethod
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Generate a text response from the LLM.

        Args:
            prompt: The user prompt / query.
            system_prompt: Optional system instruction.

        Returns:
            str: The generated text response.
        """
        pass
