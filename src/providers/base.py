from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class BaseLLMProvider(ABC):
    """
    The strict blueprint that all providers (OpenAI, Anthropic, etc.) must follow.
    """

    @abstractmethod
    async def generate(self, prompt: str, model: str, system_message: str = None) -> Dict[str, Any]:
        """
        Sends a prompt to the LLM and returns a standardized response.
        Output format must be:
        {
            "text": "The answer...",
            "tokens_in": 100,
            "tokens_out": 50,
            "cost": 0.002,
            "latency": 1.23,
            "provider": "openai"
        }
        """
        pass

    @abstractmethod
    def calculate_cost(self, tokens_in: int, tokens_out: int, model: str) -> float:
        """
        Calculates the cost of the request based on current pricing.
        """
        pass