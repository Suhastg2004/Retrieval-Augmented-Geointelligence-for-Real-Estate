from typing import AsyncGenerator, Dict, Any, List, Callable
from langgraph.graph import StateGraph, END
from app.graph.nodes.router import router_node
from app.graph.nodes.rag_node import rag_node
from app.graph.nodes.places_node import places_node
from app.graph.nodes.synth_node import synth_node
from app.core.logging import logger

# Define conditional routing functions
def should_call_rag(state: Dict[str, Any]) -> str:
    """Determine if RAG node should be called"""
    intent = state.get("intent", "")
    return "rag" if intent in ["rag", "mixed"] else "synth"

def should_call_places(state: Dict[str, Any]) -> str:
    """Determine if Places node should be called"""  
    intent = state.get("intent", "")
    return "places" if intent in ["places", "mixed"] else "synth"

# Create and configure the graph
def create_graph() -> StateGraph:
    """Create a new LangGraph workflow"""
    # Create a new graph with Dict state type
    graph = StateGraph(state_type=Dict)
    
    # Add nodes to the graph
    graph.add_node("router", router_node)
    graph.add_node("rag", rag_node)
    graph.add_node("places", places_node)
    graph.add_node("synth", synth_node)
    
    # Set the entry point
    graph.set_entry_point("router")
    
    # Define conditional edges
    graph.add_conditional_edges(
        "router",
        should_call_rag,
        {
            "rag": "rag",
            "synth": "synth"
        }
    )
    
    graph.add_conditional_edges(
        "rag", 
        should_call_places,
        {
            "places": "places",
            "synth": "synth"
        }
    )
    
    # All paths lead to synthesis
    graph.add_edge("places", "synth")
    graph.add_edge("synth", END)
    
    return graph.compile()

# Create the workflow once at module import time
workflow = create_graph()

async def run_graph_stream(query: str, session_id: str = None) -> AsyncGenerator[Dict[str, Any], None]:
    """Run the graph and stream results"""
    try:
        # Initialize complete state with all possible fields
        initial_state = {
            "user_query": query,
            "session_id": session_id or "demo_session",
            "intent": None,
            "rag_results": [],
            "places_results": [],
            "final_response": "",
            "processing_steps": [],
            "error_message": ""
        }
        
        # Yield initial event
        yield {"event": "start", "data": {"query": query}}
        
        # Run the graph in a single call and get the final state
        try:
            final_state = await workflow.ainvoke(initial_state)
            
            # Yield processing steps
            if "processing_steps" in final_state and final_state["processing_steps"]:
                for step in final_state["processing_steps"]:
                    yield {"event": "step", "data": step}
            
            # Yield error if any
            if "error_message" in final_state and final_state["error_message"]:
                yield {"event": "error", "data": final_state["error_message"]}
            
            # Yield final response
            if "final_response" in final_state and final_state["final_response"]:
                yield {"event": "response", "data": final_state["final_response"]}
            
            # Yield completion event
            yield {"event": "done", "data": "Processing complete"}
            
        except Exception as e:
            logger.error(f"Graph execution error: {str(e)}")
            yield {"event": "error", "data": f"Error executing graph: {str(e)}"}
    
    except Exception as e:
        logger.error(f"Setup error: {str(e)}")
        yield {"event": "error", "data": f"Setup error: {str(e)}"}
