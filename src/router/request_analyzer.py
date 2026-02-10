class RequestAnalyzer:
    def analyze(self, prompt: str) -> str:
        """
        Returns 'simple', 'moderate', or 'complex' based on the prompt.
        """
        char_count = len(prompt)
        
        # Keyword heuristics (Simple but effective for this task)
        complex_keywords = ["code", "python", "function", "debug", "algorithm"]
        reasoning_keywords = ["explain", "why", "compare", "analyze", "implications"]
        
        # 1. If it's very short, it's likely simple.
        if char_count < 50:
            return "simple"
            
        # 2. If it asks for code, it's complex.
        if any(word in prompt.lower() for word in complex_keywords):
            return "complex"
            
        # 3. If it asks for reasoning, it's moderate.
        if any(word in prompt.lower() for word in reasoning_keywords):
            return "moderate"
            
        # Default fallback
        return "simple"