import time
from .request_analyzer import RequestAnalyzer
from ..cache.manager import CacheManager
from ..cache.semantic import SemanticCache
from ..observability.logger import Observability

# --- PROVIDERS ---
# from ..providers.openai_provider import OpenAIProvider       # <--- COMMENTED OUT
# from ..providers.anthropic_provider import AnthropicProvider # <--- COMMENTED OUT
from ..providers.groq_provider import GroqProvider             # <--- NEW FREE PROVIDER

class IntelligentRouter:
    def __init__(self):
        self.analyzer = RequestAnalyzer()
        self.observer = Observability()
        self.exact_cache = CacheManager()
        self.semantic_cache = SemanticCache()
        
        # --- INITIALIZE WORKERS ---
        self.providers = {
            # "openai": OpenAIProvider(),       # <--- SLEEPING
            # "anthropic": AnthropicProvider(), # <--- SLEEPING
            "groq": GroqProvider()              # <--- ACTIVE
        }
        
        # --- ROUTING RULES (MAPPING TO FREE MODELS) ---
        self.routes = {
            # Simple tasks -> Llama 3 8B (Fast & Cheap)
            "simple":   {"provider": "groq", "model": "llama-3.1-8b-instant"},
            
            # Moderate tasks -> Mixtral (Balanced)
            "moderate": {"provider": "groq", "model": "llama-3.3-70b-versatile"},
            
            # Complex tasks -> Llama 3 70B (Smartest Open Source)
            "complex":  {"provider": "groq", "model": "meta-llama/llama-guard-4-12b"}
        }
        
        # --- ORIGINAL ROUTES (SAVED FOR LATER) ---
        # self.routes = {
        #     "simple":   {"provider": "openai",    "model": "gpt-3.5-turbo"},
        #     "moderate": {"provider": "anthropic", "model": "claude-3-sonnet"},
        #     "complex":  {"provider": "openai",    "model": "gpt-4-turbo"}
        # }

    async def route_request(self, prompt: str):
        start_time = time.time()
        trace_id = self.observer.generate_trace_id()
        complexity = "cached"
        response = None

        # 1. CACHE CHECK (Same as before)
        cached_response = await self.exact_cache.get_exact_match(prompt)
        if cached_response:
            response = cached_response

        # 2. GENERATION
        if not response:
            complexity = self.analyzer.analyze(prompt)
            
            # Get the route (now points to Groq)
            route = self.routes.get(complexity)
            provider = self.providers[route["provider"]]
            model = route["model"]

            # Execute
            response = await provider.generate(prompt, model)
            
            # Save to Cache
            if response.get("status") == "success":
                await self.exact_cache.save_response(prompt, response)

        # 3. LOGGING
        total_latency = time.time() - start_time
        self.observer.log_request(trace_id, prompt, complexity, response, total_latency)
        
        return response