import time
import openai
from .base import BaseLLMProvider
from ..config import settings

class OpenAIProvider(BaseLLMProvider):
    def __init__(self):
        self.client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        
        # Pricing Table (per 1k tokens) - Keep this updated!
        self.pricing = {
            "gpt-4": {"input": 0.03, "output": 0.06},
            "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
            "gpt-4-turbo": {"input": 0.01, "output": 0.03}
        }

    def calculate_cost(self, tokens_in: int, tokens_out: int, model: str) -> float:
        price = self.pricing.get(model, self.pricing["gpt-3.5-turbo"])
        input_cost = (tokens_in / 1000) * price["input"]
        output_cost = (tokens_out / 1000) * price["output"]
        return round(input_cost + output_cost, 6)

    async def generate(self, prompt: str, model: str, system_message: str = "You are a helpful assistant."):
        start_time = time.time()
        
        try:
            # The actual API call
            response = await self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ]
            )
            
            # Measuring performance
            latency = time.time() - start_time
            content = response.choices[0].message.content
            
            # Token usage from the API response
            tokens_in = response.usage.prompt_tokens
            tokens_out = response.usage.completion_tokens
            
            # Calculate cost immediately
            cost = self.calculate_cost(tokens_in, tokens_out, model)
            
            return {
                "provider": "openai",
                "model": model,
                "text": content,
                "tokens_in": tokens_in,
                "tokens_out": tokens_out,
                "cost": cost,
                "latency": round(latency, 4),
                "status": "success"
            }
            
        except Exception as e:
            # Simple error handling for now
            return {
                "provider": "openai",
                "status": "error",
                "error": str(e),
                "latency": round(time.time() - start_time, 4)
            }