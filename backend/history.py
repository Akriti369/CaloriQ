"""
Scan History Manager
CaloriQ AI Food Nutrition Scanner
"""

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


# ==========================================================
# SAVE SCAN
# ==========================================================

def save_scan(
    image_name,
    prediction,
    confidence,
    nutrition
):
    """
    Save a completed food scan (including multi-item meal breakdown) to SQLite.

    Args:
        image_name: Uploaded/annotated image filename.
        prediction: Predicted food or meal label.
        confidence: Prediction confidence from 0 to 1.
        nutrition: Nutrition dictionary (may include 'meal_items').
    """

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


# ==========================================================
# GET SCAN HISTORY
# ==========================================================

def get_scan_history():
    """
    Return all saved scans with parsed 'meal_items' list attached.

    Newest scans are returned first.
    """

    rows = db.get_history()
    history_records = []
    for row in rows:
        record = dict(row)
        record["meal_items"] = _parse_meal_items(record.get("items_json"))
        history_records.append(record)
    return history_records


# ==========================================================
# GET SINGLE SCAN
# ==========================================================

def get_scan_by_id(
    scan_id
):
    """
    Return one scan by database ID with parsed 'meal_items' list.
    """

    row = db.get_scan(scan_id)
    if row is None:
        return None

    record = dict(row)
    record["meal_items"] = _parse_meal_items(record.get("items_json"))
    return record


# ==========================================================
# DELETE SCAN
# ==========================================================

def delete_scan(
    scan_id
):
    """
    Delete one scan from the database.
    """

    db.delete_scan(
        scan_id
    )


# ==========================================================
# CLEAR ALL HISTORY
# ==========================================================

def clear_scan_history():
    """
    Delete all saved scan records.
    """

    db.clear_history()


# ==========================================================
# TOTAL SCANS
# ==========================================================

def get_total_scans():
    """
    Return the total number of saved scans.
    """

    return db.total_scans()