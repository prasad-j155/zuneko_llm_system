import json
import time
import uuid
from typing import Dict, Any

class Observability:
    def __init__(self):
        # In a real app, you might connect to Datadog or Prometheus here
        self.log_file = "outputs/trace.jsonl"

    def generate_trace_id(self) -> str:
        """Generates a unique ID for every request (e.g., 'req_123abc')"""
        return str(uuid.uuid4())

    def log_request(self, 
                    trace_id: str, 
                    prompt: str, 
                    complexity: str, 
                    response: Dict[str, Any], 
                    total_latency: float):
        """
        Creates a detailed receipt for the request.
        """
        
        # 1. Calculate Costs (If cost is not in response, assume 0)
        cost = response.get("cost", 0.0)
        
        # 2. Build the Log Object
        log_entry = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "trace_id": trace_id,
            "request": {
                "complexity": complexity,
                "prompt_length": len(prompt)
            },
            "response": {
                "provider": response.get("provider", "cache"),
                "model": response.get("model", "unknown"),
                "status": response.get("status", "success"),
                "tokens_in": response.get("tokens_in", 0),
                "tokens_out": response.get("tokens_out", 0)
            },
            "performance": {
                "latency_ms": round(total_latency * 1000, 2),
                "cost_usd": cost
            }
        }
        
        # 3. Print to Console (for Docker/CloudWatch)
        print(json.dumps(log_entry))
        
        # 4. Save to File (for your submission proof)
        with open(self.log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")
            
        return log_entry