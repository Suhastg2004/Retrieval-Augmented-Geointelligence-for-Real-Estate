from typing import Dict, List, Any, Optional, Literal, TypedDict

class GraphState(TypedDict, total=False):
    """State dictionary that flows through the LangGraph"""
    
    # Input
    user_query: str
    session_id: str
    
    # Intent and routing
    intent: str
    
    # Node outputs
    rag_results: List[Dict[str, Any]]
    places_results: List[Dict[str, Any]]
    
    # Final output
    final_response: str
    
    # Metadata
    processing_steps: List[str]
    error_message: str
