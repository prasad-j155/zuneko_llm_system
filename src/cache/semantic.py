import numpy as np
from typing import List, Dict

class SemanticCache:
    def __init__(self):
        # In a real app, you'd use a model like 'sentence-transformers/all-MiniLM-L6-v2'
        # For this assignment, we store vectors in memory (Python List)
        self.vector_store: List[Dict] = [] 
        
    def mock_embedding(self, text: str) -> np.array:
        """
        FAKE EMBEDDING for demonstration. 
        In production, call OpenAI's embedding API here.
        """
        # Creates a random vector based on hash (consistent for same text)
        np.random.seed(hash(text) % 2**32) 
        return np.random.rand(128)

    def find_similar(self, prompt: str, threshold: float = 0.9):
        """
        Loops through past questions to find a match.
        """
        input_vector = self.mock_embedding(prompt)
        
        best_score = -1
        best_match = None
        
        for item in self.vector_store:
            # Calculate Cosine Similarity
            cached_vector = item['vector']
            score = np.dot(input_vector, cached_vector) / (
                np.linalg.norm(input_vector) * np.linalg.norm(cached_vector)
            )
            
            if score > best_score:
                best_score = score
                best_match = item['response']
                
        if best_score >= threshold:
            print(f"🧠 SEMANTIC HIT: Similarity {best_score:.2f}")
            return best_match
            
        return None

    def save(self, prompt: str, response: dict):
        """
        Save the vector and response in memory.
        """
        vector = self.mock_embedding(prompt)
        self.vector_store.append({
            "vector": vector,
            "response": response
        })