import os
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
# from dotenv import load_dotenv
import uvicorn
import urllib.parse # <-- ADD THIS for URL encoding

# --- 1. Security & Initialization ---

# Load .env file
# load_dotenv() 

GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY") 
if not GOOGLE_MAPS_API_KEY:
    raise RuntimeError("GOOGLE_MAPS_API_KEY environment variable not set in .env file.")

app = FastAPI()

# Data structure for the incoming request from the LLM/Open WebUI
class MapSearchRequest(BaseModel):
    action: str # Should be "search_maps"
    query: str
    location_bias: str = "" # Optional

# --- 2. The Core API Endpoint ---

@app.post("/api/map_search")
async def map_search(request: MapSearchRequest):
    if request.action != "search_maps":
        raise HTTPException(status_code=400, detail="Invalid action requested.")
        
    # 2.1. Google Places API Search (Find Place) 
    places_url = "https://maps.googleapis.com/maps/api/place/findplacefromtext/json"
    
    places_params = {
        "input": request.query,
        "inputtype": "textquery",
        "fields": "place_id,name", # Only requesting necessary fields for cost efficiency
        "key": GOOGLE_MAPS_API_KEY,
    }
    
    try:
        places_response = requests.get(places_url, params=places_params).json()

        # DEBUG: Print status for troubleshooting Places API key
        print(f"DEBUG: Places API Status: {places_response.get('status')}")
        
        if places_response.get("status") != "OK" or not places_response.get("candidates"):
            # This is where your code returned "Location not found" previously,
            # indicating a potential API key issue for the Places API.
            return {"map_html": "Location not found via Google Maps. Check your Places API key status.", "link": "#", "place_name": "Location"}

        place_id = places_response["candidates"][0]["place_id"]
        place_name = places_response["candidates"][0]["name"]
        
        # 2.2. CORRECTED: Generate Embedded Map HTML (Maps Embed API)
        embed_url = (
            "https://www.google.com/maps/embed/v1/place" 
            f"?key={GOOGLE_MAPS_API_KEY}"              
            f"&q=place_id:{place_id}"                  
            "&zoom=15"                                
        )
        
        # The HTML iframe for embedding in Open WebUI
        map_html = (
            f'<iframe width="600" height="450" style="border:0;" loading="lazy" '
            f'allowfullscreen src="{embed_url}"></iframe>'
        )

        # 2.3. CORRECTED: Generate Direct Link (Maps URL)
        direct_link = (
            f"https://www.google.com/maps/search/?api=1"
            f"&query={urllib.parse.quote_plus(place_name)}" 
            f"&query_place_id={place_id}"
        )

        return {
            "map_html": map_html,
            "link": direct_link,
            "place_name": place_name,
            "message": f"Found: {place_name}"
        }

    except requests.exceptions.RequestException as e:
        print(f"Google Maps API Request Error: {e}")
        raise HTTPException(status_code=500, detail="Error communicating with Google Maps API.")

if __name__ == "__main__":
    # Runs the server locally on port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)