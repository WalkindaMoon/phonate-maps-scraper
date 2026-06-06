import os
import requests
from datetime import datetime

SECTORS = {
    "Recruitment": "recruitment agency London UK",
    "Law":         "law firm solicitors London UK",
    "Restaurant":  "Indian restaurant London UK",
    "Travel":      "travel agency London UK",
}

SERPAPI_ENDPOINT = "https://serpapi.com/search"

def scrape_sector(query, num_results=20):
    params = {
        "engine":  "google_maps",
        "q":       query,
        "type":    "search",
        "api_key": os.environ["SERPAPI_KEY"],
        "num":     num_results,
    }
    response = requests.get(SERPAPI_ENDPOINT, params=params, timeout=30)
    response.raise_for_status()
    data   = response.json()
    places = data.get("local_results", [])

    rows = []
    for p in places:
        rows.append({
            "place_id":   p.get("place_id", ""),
            "name":       p.get("title", ""),
            "address":    p.get("address", ""),
            "phone":      p.get("phone", ""),
            "website":    p.get("website", ""),
            "rating":     str(p.get("rating", "")),
            "reviews":    str(p.get("reviews", "")),
            "hours":      str(p.get("hours", "")),
            "maps_url":   p.get("link", ""),
            "scraped_at": datetime.utcnow().isoformat(),
        })
    return rows
