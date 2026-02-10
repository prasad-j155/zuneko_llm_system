import os
import time
import requests
import json
from .base import BaseLLMProvider

class GroqProvider(BaseLLMProvider):
    def __init__(self):
        # Get Key
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            print("❌ ERROR: GROQ_API_KEY is missing from .env file!")
            
        self.base_url = "https://api.groq.com/openai/v1/chat/completions"
        
        self.pricing = {
            "llama-3.1-8b-instant": {"input": 0.05, "output": 0.10},
            "llama-3.3-70b-versatile": {"input": 0.59, "output": 0.79},
            "meta-llama/llama-guard-4-12b": {"input": 0.27, "output": 0.27}
        }

    def calculate_cost(self, tokens_in: int, tokens_out: int, model: str) -> float:
        price = self.pricing.get(model, self.pricing["llama-3.1-8b-instant"])
        input_cost = (tokens_in / 1_000_000) * price["input"]
        output_cost = (tokens_out / 1_000_000) * price["output"]
        return round(input_cost + output_cost, 7)

    async def generate(self, prompt: str, model: str, system_message: str = "You are helpful."):
        start_time = time.time()
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt}
            ]
        }
        
        try:
            # Make the Request
            response = requests.post(self.base_url, headers=headers, json=data)
            response_json = response.json()
            
            # --- DEBUGGING: PRINT ERROR IF IT FAILS ---
            if "error" in response_json:
                print(f"\n❌ GROQ API ERROR: {json.dumps(response_json, indent=2)}\n")
                return {"provider": "groq", "status": "error", "error": response_json['error']['message']}
                
            # Parse Success
            content = response_json['choices'][0]['message']['content']
            tokens_in = response_json['usage']['prompt_tokens']
            tokens_out = response_json['usage']['completion_tokens']
            
            return {
                "provider": "groq",
                "model": model,
                "text": content,
                "tokens_in": tokens_in,
                "tokens_out": tokens_out,
                "cost": self.calculate_cost(tokens_in, tokens_out, model),
                "latency": round(time.time() - start_time, 4),
                "status": "success"
            }
            
        except Exception as e:
            # Print the raw response if it crashes
            print(f"❌ CRASH: {str(e)}")
            return {"provider": "groq", "status": "error", "error": str(e)}