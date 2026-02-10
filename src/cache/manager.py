import json
import hashlib
import redis.asyncio as redis
from ..config import settings
from typing import Optional

class CacheManager:
    def __init__(self):
        # Connect to Redis (The "Hard Drive" for our cache)
        self.redis = redis.from_url(settings.REDIS_URL)
        self.ttl = 3600  # Remember things for 1 hour (Time To Live)

    def _generate_key(self, prompt: str) -> str:
        """
        Turns a long prompt into a short, unique fingerprint (Hash).
        "Hello World" -> "a591a6d40bf420404a011733cfb7b190d62c65bf0bcda32b57b277d9ad9f146e"
        """
        return hashlib.sha256(prompt.encode()).hexdigest()

    async def get_exact_match(self, prompt: str) -> Optional[dict]:
        """
        Checks if we have seen this EXACT text before.
        """
        key = self._generate_key(prompt)
        cached_data = await self.redis.get(key)
        
        if cached_data:
            print(f"💰 CACHE HIT: Saved money on '{prompt[:20]}...'")
            return json.loads(cached_data)
            
        return None

    async def save_response(self, prompt: str, response: dict):
        """
        Saves the expensive AI answer into Redis.
        """
        key = self._generate_key(prompt)
        # Serialize dict to string for storage
        await self.redis.set(key, json.dumps(response), ex=self.ttl)