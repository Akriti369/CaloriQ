import json
from backend.database import db


def _parse_meal_items(raw_items_json):
    if not raw_items_json:
        return []
    if isinstance(raw_items_json, list):
        return raw_items_json
    try:
        parsed = json.loads(raw_items_json)
        return parsed if isinstance(parsed, list) else []
    except (TypeError, ValueError):
        return []


def save_scan(image_name, prediction, confidence, nutrition):
    if nutrition is None:
        nutrition = {}

    meal_items = nutrition.get("meal_items", [])
    if not isinstance(meal_items, list):
        meal_items = []

    try:
        items_json = json.dumps(meal_items)
    except (TypeError, ValueError):
        items_json = "[]"

    db.add_scan(
        image_name=image_name,
        prediction=prediction,
        confidence=confidence,
        calories=nutrition.get("calories", 0),
        protein=nutrition.get("protein", 0),
        fat=nutrition.get("fat", 0),
        carbs=nutrition.get("carbs", 0),
        fiber=nutrition.get("fiber", 0),
        sugar=nutrition.get("sugar", 0),
        health_score=nutrition.get("health_score", "Unknown"),
        items_json=items_json,
    )


def get_scan_history():
    rows = db.get_history()
    records = []
    for row in rows:
        record = dict(row)
        record["meal_items"] = _parse_meal_items(record.get("items_json"))
        records.append(record)
    return records


def get_scan_by_id(scan_id):
    row = db.get_scan(scan_id)
    if row is None:
        return None
    record = dict(row)
    record["meal_items"] = _parse_meal_items(record.get("items_json"))
    return record


def delete_scan(scan_id):
    db.delete_scan(scan_id)


def clear_scan_history():
    db.clear_history()


def get_total_scans():
    return db.total_scans()
