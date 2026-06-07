from datetime import datetime

HEADERS = [
    "place_id", "name", "address", "phone", "website",
    "rating", "reviews", "hours", "maps_url", "scraped_at"
]

# Maps the SECTORS key to the correct sheet tab
TAB_MAP = {
    "Recruitment": "Recruitment",
    "Law":         "Law",
    "Restaurant":  "Restaurant",
    "Travel":      "Travel",
}

def get_tab_name(sector_key):
    for prefix, tab in TAB_MAP.items():
        if sector_key.startswith(prefix):
            return tab
    return sector_key

def get_existing_ids(ws):
    try:
        records = ws.get_all_records()
        return [r["place_id"] for r in records if r.get("place_id")]
    except Exception:
        return []

def append_rows(ws, rows):
    # Write header row if sheet is empty
    if ws.row_count == 0 or ws.cell(1, 1).value != "place_id":
        ws.insert_row(HEADERS, 1)
    for r in rows:
        ws.append_row([r.get(h, "") for h in HEADERS])

def log_errors(sheet, sector, row, errors):
    try:
        err_ws = sheet.worksheet("Errors")
    except Exception:
        err_ws = sheet.add_worksheet(title="Errors", rows=1000, cols=10)
        err_ws.insert_row(["timestamp", "sector", "name", "error"], 1)

    err_ws.append_row([
        datetime.utcnow().isoformat(),
        sector,
        row.get("name", ""),
        ", ".join(errors)
    ])