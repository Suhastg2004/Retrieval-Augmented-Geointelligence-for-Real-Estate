import re
from typing import Dict, Any
from app.core.logging import logger

def detect_intent(query: str) -> str:
    """Detect user intent from query"""
    query_lower = query.lower()
    
    # Places/location keywords
    places_keywords = [
        "near", "nearby", "within", "around", "km", "distance", 
        "closest", "find", "show me", "locate", "search for",
        "hospital", "school", "park", "restaurant", "shop", "mall",
        "metro", "station", "airport", "temple", "church"
    ]
    
    # Real estate/RAG keywords
    rag_keywords = [
        "bhk", "bedroom", "apartment", "villa", "property", "listing",
        "amenities", "price", "cost", "budget", "society", "gated",
        "project", "builder", "locality", "area", "neighborhood",
        "recommend", "suggest", "compare"
    ]
    
    places_score = sum(1 for keyword in places_keywords if keyword in query_lower)
    rag_score = sum(1 for keyword in rag_keywords if keyword in query_lower)
    
    logger.info(f"Intent detection - Places: {places_score}, RAG: {rag_score}")
    
    # If both have significant scores, it's mixed
    if places_score >= 2 and rag_score >= 1:
        return "mixed"
    elif places_score >= 1 and rag_score == 0:
        return "places"
    else:
        return "rag"  # Default to RAG for property queries

async def router_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """Route the query based on detected intent"""
    # Create a new state object instead of modifying the original
    new_state = {**state}
    
    # Detect intent
    intent = detect_intent(state["user_query"])
    new_state["intent"] = intent
    
    # Initialize processing_steps if it doesn't exist
    if "processing_steps" not in new_state:
        new_state["processing_steps"] = []
    
    # Add the step
    processing_steps = new_state["processing_steps"].copy()
    processing_steps.append(f"router: detected intent '{intent}'")
    new_state["processing_steps"] = processing_steps
    
    logger.info(f"Query: '{state['user_query']}' -> Intent: {intent}")
    
    return new_state
