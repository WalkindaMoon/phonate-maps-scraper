import os
import requests
from datetime import datetime

SECTORS = {

    # ── Recruitment (8 cities) ──────────────────────────────────────────
    "Recruitment London":      "recruitment agency London UK",
    "Recruitment Manchester":  "recruitment agency Manchester UK",
    "Recruitment Birmingham":  "recruitment agency Birmingham UK",
    "Recruitment Leeds":       "recruitment agency Leeds UK",
    "Recruitment Edinburgh":   "recruitment agency Edinburgh UK",
    "Recruitment Bristol":     "recruitment agency Bristol UK",
    "Recruitment Glasgow":     "recruitment agency Glasgow UK",
    "Recruitment Liverpool":   "recruitment agency Liverpool UK",

    # ── Law Firms (7 cities) ────────────────────────────────────────────
    "Law London":              "law firm solicitors London UK",
    "Law Manchester":          "law firm solicitors Manchester UK",
    "Law Birmingham":          "law firm solicitors Birmingham UK",
    "Law Leeds":               "law firm solicitors Leeds UK",
    "Law Bristol":             "law firm solicitors Bristol UK",
    "Law Edinburgh":           "law firm solicitors Edinburgh UK",
    "Law Sheffield":           "law firm solicitors Sheffield UK",

    # ── Indian Restaurants (8 cities) ──────────────────────────────────
    "Restaurant London":       "Indian restaurant London UK",
    "Restaurant Birmingham":   "Indian restaurant Birmingham UK",
    "Restaurant Leicester":    "Indian restaurant Leicester UK",
    "Restaurant Manchester":   "Indian restaurant Manchester UK",
    "Restaurant Bradford":     "Indian restaurant Bradford UK",
    "Restaurant Leeds":        "Indian restaurant Leeds UK",
    "Restaurant Glasgow":      "Indian restaurant Glasgow UK",
    "Restaurant Nottingham":   "Indian restaurant Nottingham UK",

    # ── Travel Agencies (7 cities) ──────────────────────────────────────
    "Travel London":           "travel agency London UK",
    "Travel Manchester":       "travel agency Manchester UK",
    "Travel Birmingham":       "travel agency Birmingham UK",
    "Travel Glasgow":          "travel agency Glasgow UK",
    "Travel Leeds":            "travel agency Leeds UK",
    "Travel Bristol":          "travel agency Bristol UK",
    "Travel Liverpool":        "travel agency Liverpool UK",

}

SERPAPI_ENDPOINT = "https://serpapi.com/search"

def scrape_sector(query, num_results=60):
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
