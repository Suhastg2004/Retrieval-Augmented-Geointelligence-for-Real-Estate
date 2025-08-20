import httpx
import re
from typing import List, Dict, Any, Optional, Tuple
from app.core.config import settings
from app.core.logging import logger

class GooglePlacesService:
    """Service for Google Maps Places API integration"""
    
    def __init__(self):
        self.api_key = settings.GOOGLE_MAPS_API_KEY
        self.base_url = "https://maps.googleapis.com/maps/api/place"
        self.geocode_url = "https://maps.googleapis.com/maps/api/geocode/json"
    
    async def geocode_address(self, address: str) -> Optional[Tuple[float, float]]:
        """Convert address to lat/lng coordinates"""
        params = {
            "address": address,
            "key": self.api_key
        }
        
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(self.geocode_url, params=params)
                response.raise_for_status()
                data = response.json()
            
            if data.get("results"):
                location = data["results"][0]["geometry"]["location"]
                return location["lat"], location["lng"]
            
        except Exception as e:
            logger.error(f"Geocoding error for '{address}': {e}")
        
        return None
    
    async def nearby_search(self, lat: float, lng: float, keyword: str, 
                           radius: int = None) -> List[Dict[str, Any]]:
        """Search for places near a location"""
        if radius is None:
            radius = settings.DEFAULT_RADIUS_M
        
        params = {
            "location": f"{lat},{lng}",
            "radius": radius,
            "keyword": keyword,
            "key": self.api_key
        }
        
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.get(
                    f"{self.base_url}/nearbysearch/json", 
                    params=params
                )
                response.raise_for_status()
                data = response.json()
            
            results = []
            for place in data.get("results", [])[:settings.MAX_PLACES_RESULTS]:
                place_data = {
                    "name": place.get("name", "Unknown"),
                    "address": place.get("vicinity", "Address not available"),
                    "rating": place.get("rating"),
                    "place_id": place.get("place_id"),
                    "types": place.get("types", []),
                    "lat": place.get("geometry", {}).get("location", {}).get("lat"),
                    "lng": place.get("geometry", {}).get("location", {}).get("lng"),
                }
                results.append(place_data)
            
            logger.info(f"Found {len(results)} places for '{keyword}' near {lat},{lng}")
            return results
            
        except Exception as e:
            logger.error(f"Places search error: {e}")
            return []
    
    async def text_search(self, query: str, location_bias: str = None) -> List[Dict[str, Any]]:
        """Search places by text query"""
        params = {
            "query": query,
            "key": self.api_key
        }
        
        if location_bias:
            params["locationbias"] = location_bias
        
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.get(
                    f"{self.base_url}/textsearch/json",
                    params=params
                )
                response.raise_for_status()
                data = response.json()
            
            results = []
            for place in data.get("results", [])[:settings.MAX_PLACES_RESULTS]:
                place_data = {
                    "name": place.get("name", "Unknown"),
                    "address": place.get("formatted_address", "Address not available"),
                    "rating": place.get("rating"),
                    "place_id": place.get("place_id"),
                    "types": place.get("types", []),
                    "lat": place.get("geometry", {}).get("location", {}).get("lat"),
                    "lng": place.get("geometry", {}).get("location", {}).get("lng"),
                }
                results.append(place_data)
            
            logger.info(f"Text search found {len(results)} places for '{query}'")
            return results
            
        except Exception as e:
            logger.error(f"Text search error: {e}")
            return []
    
    def extract_location_and_keyword(self, query: str) -> Tuple[Optional[str], Optional[str], Optional[int]]:
        """Extract location, keyword, and radius from user query"""
        query_lower = query.lower()
        
        # Extract radius
        radius = None
        radius_match = re.search(r'within\s+(\d+)\s*km', query_lower)
        if radius_match:
            radius = int(radius_match.group(1)) * 1000  # Convert km to meters
        
        # Extract keyword (what to search for)
        keyword_patterns = [
            r'(?:find|show|search|locate)\s+([^n]*?)(?:\s+near|\s+within|\s+around|$)',
            r'([a-zA-Z\s]+)(?:\s+near|\s+within|\s+around)',
        ]
        
        keyword = None
        for pattern in keyword_patterns:
            match = re.search(pattern, query_lower)
            if match:
                potential_keyword = match.group(1).strip()
                # Filter out common words
                if potential_keyword not in ['me', 'some', 'good', 'best', 'top']:
                    keyword = potential_keyword
                    break
        
        # Extract location
        location = None
        location_patterns = [
            r'near\s+([^,]+?)(?:\s+within|\s+and|\s*$)',
            r'in\s+([^,]+?)(?:\s+within|\s+and|\s*$)',
            r'around\s+([^,]+?)(?:\s+within|\s+and|\s*$)',
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, query_lower)
            if match:
                location = match.group(1).strip()
                break
        
        return location, keyword, radius

# Global instance
places_service = GooglePlacesService()
