import os
from datetime import datetime
from serpapi import GoogleSearch   # comes from google-search-results package

SECTORS = {
    "Recruitment": "recruitment agency London UK",
    "Law":         "law firm solicitors London UK",
    "Restaurant":  "Indian restaurant London UK",
    "Travel":      "travel agency London UK",
}

def scrape_sector(query, num_results=20):
    params = {
        "engine":  "google_maps",
        "q":       query,
        "type":    "search",
        "api_key": os.environ["SERPAPI_KEY"],
        "num":     num_results,
    }
    results = GoogleSearch(params).get_dict()
    places  = results.get("local_results", [])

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