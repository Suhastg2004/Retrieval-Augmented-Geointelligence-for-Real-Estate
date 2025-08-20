from typing import Dict, Any
from app.services.llm import llm_service
from app.core.logging import logger

SYSTEM_PROMPT = """You are a helpful real estate assistant in Bangalore, India. Your job is to provide concise, friendly, and informative responses about properties and locations.

Guidelines:
- If you have property information (RAG results), summarize key details like location, price range, amenities, and bedrooms
- If you have places information, list the top locations with name, rating (if available), and address
- For mixed queries, provide property recommendations followed by relevant nearby places
- Use Indian Rupee format (₹) for prices
- Keep responses conversational but informative
- If information is limited, acknowledge this and suggest what else the user might want to know
- Structure your response with clear sections when presenting multiple types of information

Format prices as: ₹75,00,000 (75 lakhs) for clarity."""

def format_price(price):
    """Format price in Indian style"""
    if price >= 10000000:  # 1 crore
        crores = price / 10000000
        return f"₹{crores:.1f} crore"
    elif price >= 100000:  # 1 lakh
        lakhs = price / 100000
        return f"₹{lakhs:.1f} lakh"
    else:
        return f"₹{price:,}"

async def synth_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """Synthesize final response from available information"""
    # Create a new state object instead of modifying the original
    new_state = {**state}
    
    try:
        # Build context from available data
        context_parts = []
        
        if "rag_results" in state and state["rag_results"]:
            context_parts.append("PROPERTY INFORMATION:")
            for i, prop in enumerate(state["rag_results"][:5], 1):
                formatted_price = format_price(prop.get('price', 0))
                context_parts.append(
                    f"{i}. {prop.get('title', 'Unknown')} - {prop.get('location', 'Unknown location')}\n"
                    f"   Price: {formatted_price} | {prop.get('bedrooms', '?')}BHK\n"
                    f"   Amenities: {prop.get('amenities', 'Not specified')}\n"
                    f"   Description: {prop.get('description', 'No description')}"
                )
        
        if "places_results" in state and state["places_results"]:
            context_parts.append("\nNEARBY PLACES:")
            for i, place in enumerate(state["places_results"][:8], 1):
                rating_text = f"({place['rating']}★)" if place.get('rating') else "(No rating)"
                context_parts.append(
                    f"{i}. {place['name']} {rating_text}\n"
                    f"   Address: {place['address']}"
                )
        
        if not context_parts:
            context_parts.append("No specific property or location data found for this query.")
        
        context = "\n".join(context_parts)
        
        # Generate response using LLM
        user_message = f"User Query: {state['user_query']}\n\nAvailable Information:\n{context}\n\nPlease provide a helpful response based on this information."
        
        # Generate complete response
        response = await llm_service.generate_complete(SYSTEM_PROMPT, user_message)
        
        # Update state with the response
        new_state["final_response"] = response
        
        # Initialize processing_steps if it doesn't exist
        if "processing_steps" not in new_state:
            new_state["processing_steps"] = []
        
        # Add the step
        processing_steps = new_state["processing_steps"].copy()
        processing_steps.append("synth: generated final response")
        new_state["processing_steps"] = processing_steps
        
        logger.info(f"Generated response length: {len(response)} characters")
        
        return new_state
        
    except Exception as e:
        logger.error(f"Synthesis node error: {e}")
        
        # Create error state
        error_state = {**new_state}
        error_state["error_message"] = f"Response generation error: {str(e)}"
        error_state["final_response"] = "I apologize, but I encountered an error while generating your response. Please try again."
        
        return error_state
