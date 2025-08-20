import os
import json
import pandas as pd
import faiss
import numpy as np
from typing import List, Dict, Any
import asyncio
from app.services.embeddings import embedding_service
from app.core.config import settings
from app.core.logging import logger

class VectorDB:
    """FAISS-based vector database for property search"""
    
    def __init__(self):
        self.index = None
        self.metadata = []
        self.dimension = None  # Will be determined from first embedding
    
    async def build_from_csv(self, csv_path: str):
        """Build vector index from CSV data"""
        logger.info(f"Building vector index from {csv_path}")
        
        # Load data
        df = pd.read_csv(csv_path)
        
        # Create searchable texts
        texts = []
        for _, row in df.iterrows():
            text = f"{row['title']} | {row['description']} | {row['location']} | {row['amenities']}"
            texts.append(text)
        
        # Get embeddings in batches to avoid rate limits
        embeddings = []
        batch_size = 10
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i+batch_size]
            batch_embeddings = await embedding_service.get_embeddings(batch)
            embeddings.extend(batch_embeddings)
            logger.info(f"Processed {min(i+batch_size, len(texts))}/{len(texts)} texts")
        
        # Create FAISS index
        embeddings_array = np.array(embeddings, dtype=np.float32)
        
        # Set dimension based on first embedding
        if self.dimension is None:
            self.dimension = embeddings_array.shape[1]
            logger.info(f"Using embedding dimension: {self.dimension}")
        
        self.index = faiss.IndexFlatIP(self.dimension)
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings_array)
        self.index.add(embeddings_array)
        
        # Store metadata
        self.metadata = df.to_dict(orient="records")
        
        logger.info(f"Built index with {len(embeddings)} documents")
    
    def save(self, path: str):
        """Save index and metadata to disk"""
        if self.index is None:
            raise ValueError("Index not built yet")
        
        # Save FAISS index
        faiss.write_index(self.index, path)
        
        # Save metadata
        metadata_path = path + ".meta.json"
        with open(metadata_path, "w") as f:
            json.dump(self.metadata, f, indent=2)
        
        logger.info(f"Saved index to {path}")
    
    def load(self, path: str):
        """Load index and metadata from disk"""
        if not os.path.exists(path):
            raise FileNotFoundError(f"Index file not found: {path}")
        
        # Load FAISS index
        self.index = faiss.read_index(path)
        
        # Set dimension from loaded index
        self.dimension = self.index.d
        logger.info(f"Loaded index with dimension: {self.dimension}")
        
        # Load metadata
        metadata_path = path + ".meta.json"
        with open(metadata_path, "r") as f:
            self.metadata = json.load(f)
        
        logger.info(f"Loaded index from {path}")
    
    async def search(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """Search for similar documents"""
        if self.index is None:
            raise ValueError("Index not loaded")
        
        try:
            # Get query embedding
            query_embedding = await embedding_service.get_single_embedding(query)
            
            # Ensure embedding is a correctly shaped numpy array
            if not isinstance(query_embedding, list):
                logger.warning(f"Unexpected embedding type: {type(query_embedding)}")
                # Handle as empty result set
                return []
            
            query_vector = np.array([query_embedding], dtype=np.float32)
            
            # Ensure the vector has the correct dimension
            if query_vector.shape[1] != self.dimension:
                logger.warning(f"Embedding dimension mismatch: got {query_vector.shape[1]}, expected {self.dimension}")
                # Resize to match index dimension - simple zero padding/truncation
                if query_vector.shape[1] > self.dimension:
                    query_vector = query_vector[:, :self.dimension]
                else:
                    padded = np.zeros((1, self.dimension), dtype=np.float32)
                    padded[:, :query_vector.shape[1]] = query_vector
                    query_vector = padded
            
            faiss.normalize_L2(query_vector)
            
            # Search
            scores, indices = self.index.search(query_vector, k)
            
            # Format results
            results = []
            for i, score in zip(indices[0], scores[0]):
                if i == -1:  # Invalid index
                    continue
                
                doc = self.metadata[i].copy()
                doc["_score"] = float(score)
                results.append(doc)
            
            return results
            
        except Exception as e:
            logger.error(f"Vector search error: {e}")
            return []
    
    async def ensure_index(self, csv_path: str):
        """Ensure index exists, create if necessary"""
        if os.path.exists(settings.VECTOR_DB_PATH):
            self.load(settings.VECTOR_DB_PATH)
        else:
            await self.build_from_csv(csv_path)
            self.save(settings.VECTOR_DB_PATH)

# Global instance
vector_db = VectorDB()

