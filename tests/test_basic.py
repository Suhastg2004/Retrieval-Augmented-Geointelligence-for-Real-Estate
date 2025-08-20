import pytest
import asyncio
from app.services.vectordb import VectorDB
from app.graph.nodes.router import detect_intent

def test_intent_detection():
    """Test intent detection logic"""
    
    # RAG queries
    assert detect_intent("Show me 3BHK apartments in Indiranagar") == "rag"
    assert detect_intent("Compare properties in Koramangala vs JP Nagar") == "rag"
    
    # Places queries  
    assert detect_intent("Find hospitals within 2 km of Indiranagar") == "places"
    assert detect_intent("Show me parks near Koramangala") == "places"
    
    # Mixed queries
    assert detect_intent("2BHK apartments near metro with hospitals within 1 km") == "mixed"

@pytest.mark.asyncio
async def test_vector_db():
    """Test vector database functionality"""
    
    # This test would require actual data and embeddings
    # For now, just test that the class can be instantiated
    db = VectorDB()
    assert db.dimension == 1536
    assert db.index is None

if __name__ == "__main__":
    pytest.main([__file__])
