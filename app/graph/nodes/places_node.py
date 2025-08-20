from typing import Dict, Any
from app.services.places import places_service
from app.core.logging import logger

async def places_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """Search for nearby places using Google Places API"""
    # Create a new state object instead of modifying the original
    new_state = {**state}
    
    try:
        # Extract location, keyword, and radius from query
        location, keyword, radius = places_service.extract_location_and_keyword(state["user_query"])
        
        logger.info(f"Extracted - Location: {location}, Keyword: {keyword}, Radius: {radius}")
        
        results = []
        
        if location and keyword:
            # Geocode the location
            coordinates = await places_service.geocode_address(location)
            
            if coordinates:
                lat, lng = coordinates
                # Search for places
                results = await places_service.nearby_search(lat, lng, keyword, radius)
            else:
                logger.warning(f"Could not geocode location: {location}")
        
        # If no specific location/keyword or geocoding failed, try text search
        if not results and keyword:
            results = await places_service.text_search(f"{keyword} {location or ''}")
        
        # Update state with results
        new_state["places_results"] = results
        
        # Initialize processing_steps if it doesn't exist
        if "processing_steps" not in new_state:
            new_state["processing_steps"] = []
        
        # Add the step
        processing_steps = new_state["processing_steps"].copy()
        processing_steps.append(f"places: found {len(results)} locations")
        new_state["processing_steps"] = processing_steps
        
        logger.info(f"Places found {len(results)} results for query: {state['user_query']}")
        
        return new_state
        
    except Exception as e:
        logger.error(f"Places node error: {e}")
        
        # Create error state
        error_state = {**new_state}
        error_state["error_message"] = f"Places search error: {str(e)}"
        
        return error_state
