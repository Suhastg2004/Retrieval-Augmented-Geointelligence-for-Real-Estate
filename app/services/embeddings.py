from typing import List
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from app.core.config import settings
from app.core.logging import logger

class EmbeddingService:
    """Service for generating embeddings using scikit-learn TF-IDF"""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=384)  # Dimension similar to small embedding models
        # Initialize with an empty document to fit the vectorizer
        self.vectorizer.fit(["This is a placeholder document to initialize the vectorizer"])
    
    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for a list of texts"""
        try:
            # Transform texts to TF-IDF vectors
            vectors = self.vectorizer.transform(texts).toarray()
            # Normalize vectors
            norms = np.linalg.norm(vectors, axis=1, keepdims=True)
            norms[norms == 0] = 1  # Avoid division by zero
            normalized_vectors = vectors / norms
            return normalized_vectors.tolist()
        except Exception as e:
            logger.error(f"Error getting embeddings: {e}")
            raise
    
    async def get_single_embedding(self, text: str) -> List[float]:
        """Get embedding for a single text"""
        embeddings = await self.get_embeddings([text])
        return embeddings[0]

# Global instance
embedding_service = EmbeddingService()
