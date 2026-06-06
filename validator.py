import re

def validate(row):
    errors = []
    if not row.get("name"):
        errors.append("missing name")
    if not row.get("address"):
        errors.append("missing address")
    phone = row.get("phone", "")
    if phone and not re.match(r"[\d\s\+\(\)\-]{7,}", phone):
        errors.append("invalid phone format")
    rating = row.get("rating", "")
    if rating:
        try:
            if not (0 <= float(rating) <= 5):
                errors.append("rating out of range")
        except ValueError:
            errors.append("rating not a number")
    return errors

def deduplicate(existing_ids, new_rows):
    seen = set(existing_ids)
    unique = []
    for r in new_rows:
        if r["place_id"] not in seen:
            seen.add(r["place_id"])
            unique.append(r)
    return unique