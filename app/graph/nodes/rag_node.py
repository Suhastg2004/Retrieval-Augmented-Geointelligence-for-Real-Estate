from typing import Dict, Any
from app.services.vectordb import vector_db
from app.core.logging import logger

async def rag_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """Retrieve relevant property information from vector database"""
    # Create a new state object instead of modifying the original
    new_state = {**state}
    
    try:
        # Get search results
        results = await vector_db.search(state["user_query"], k=5)
        
        # Update state with results
        new_state["rag_results"] = results
        
        # Initialize processing_steps if it doesn't exist
        if "processing_steps" not in new_state:
            new_state["processing_steps"] = []
        
        # Add the step
        processing_steps = new_state["processing_steps"].copy()
        processing_steps.append(f"rag: found {len(results)} relevant properties")
        new_state["processing_steps"] = processing_steps
        
        logger.info(f"RAG found {len(results)} properties for query: {state['user_query']}")
        
        return new_state
        
    except Exception as e:
        logger.error(f"RAG node error: {e}")
        
        # Create error state
        error_state = {**new_state}
        error_state["error_message"] = f"RAG search error: {str(e)}"
        
        return error_state
