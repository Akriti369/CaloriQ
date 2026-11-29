"""
CaloriQ — Nutrition Database & Meal Calculator (CSV-Backed)
Reads food nutrition directly from caloriq_nutrition.csv without a hardcoded dictionary,
provides meal pairing recommendations, and computes the health indicator.
"""

from pathlib import Path
import pandas as pd

_HERE = Path(__file__).resolve().parent
_CANDIDATE_CSVS = [
    _HERE / "caloriq_nutrition.csv",
    _HERE.parent / "caloriq_nutrition.csv",
    Path.cwd() / "caloriq_nutrition.csv",
]
DEFAULT_CSV_PATH = next((p for p in _CANDIDATE_CSVS if p.exists()), _CANDIDATE_CSVS[1])

_PAIRING_HINTS = {
    "roti": [
        "Pair with dal, paneer, or sabzi and a side of salad for a balanced meal.",
        "Keep ghee or butter brushing moderate.",
    ],
    "biryani": [
        "Pair with raita or cucumber salad to balance the meal.",
        "Control portion size and avoid heavy fried toppings.",
    ],
    "poha": [
        "Pair with peanuts, sprouts, or lemon and veggies for extra protein.",
        "Keep portion moderate for a steady morning meal.",
    ],
    "gulab_jamun": [
        "Keep portion small and pair with a light, low-calorie meal earlier or later.",
        "Best enjoyed occasionally in controlled portions.",
    ],
    "jalebi": [
        "Best taken in small portions occasionally.",
        "Balance the rest of the day with lighter, high-fiber/protein foods.",
    ],
    "rasgulla": [
        "Keep portion small and limit extra syrup.",
        "Enjoy occasionally as part of a balanced diet.",
    ],
    "gajar_halwa": [
        "Keep serving size small due to ghee and sweet richness.",
        "Balance with lighter meals across the day.",
    ],
    "rabri": [
        "Keep portion small as it is calorie-dense.",
        "Enjoy occasionally rather than as a daily staple.",
    ],
    "ras_malai": [
        "Keep portion moderate and balance with lighter meals.",
        "Enjoy occasionally as a dessert.",
    ],
    "butter_chicken": [
        "Pair with 1–2 rotis or steamed rice and fresh salad.",
        "Watch gravy/butter portion size if managing calories.",
    ],
    "palak_paneer": [
        "Pairs well with roti or jeera rice and salad.",
        "Good source of protein and greens when oil is kept moderate.",
    ],
}


def _normalize_food_name(name: str) -> str:
    return "_".join(str(name).strip().lower().split())


def load_nutrition_df(csv_path: str | Path = DEFAULT_CSV_PATH) -> pd.DataFrame:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Nutrition CSV not found: {path}")

    df = pd.read_csv(path)
    if "food_name" not in df.columns:
        raise KeyError(f"'food_name' column missing. Found columns: {list(df.columns)}")

    df = df.copy()
    df["_key"] = df["food_name"].apply(_normalize_food_name)
    df = df.drop_duplicates(subset=["_key"], keep="first").set_index("_key")
    return df


def _recommendations_for(food_key: str, health_score: str, found: bool) -> list[str]:
    if not found or food_key in {"", "unknown", "none"}:
        return ["No food item detected; try a clearer image with good lighting."]

    if food_key in _PAIRING_HINTS:
        return list(_PAIRING_HINTS[food_key])

    if "paneer" in food_key or "chicken" in food_key or "maach" in food_key:
        return [
            "Pair with roti or rice and a fresh salad for a complete plate.",
            "Keep oil/gravy portion moderate.",
        ]
    if "aloo" in food_key or "bhindi" in food_key or "karela" in food_key or "saag" in food_key:
        return [
            "Pair with dal, curd, roti, or salad for better balance.",
            "Keep cooking oil moderate.",
        ]
    if "halwa" in food_key or "kheer" in food_key or "malpua" in food_key or "churma" in food_key:
        return [
            "Keep portion small and balance with lighter meals.",
            "Best enjoyed occasionally.",
        ]
    if "kachori" in food_key or "bhatura" in food_key or "tikki" in food_key or "baati" in food_key:
        return [
            "Pair with curd, chana/dal, or salad and watch portion size.",
            "Balance the rest of the day with lighter meals.",
        ]

    if health_score == "Healthy":
        return ["Pair with complementary veggies, dal, or whole grains for a balanced meal."]
    if health_score == "Limit":
        return ["Keep portion size controlled and balance with lighter meals."]
    return ["Pair with salad, dal, or curd and keep portion size moderate."]


def _infer_health_score(calories: float, protein: float, fat: float, found: bool) -> str:
    if not found or (calories == 0 and protein == 0 and fat == 0):
        return "Unknown"
    if fat >= 12 or calories >= 250:
        return "Limit"
    if protein >= 6 and fat < 10:
        return "Healthy"
    return "Moderate"


def add_health_indicator(nutrition: dict) -> dict:
    result = dict(nutrition)
    score = str(result.get("health_score", "Unknown")).strip().lower()
    calories = float(result.get("calories", 0.0))
    fat = float(result.get("fat", 0.0))
    serving_text = result.get("serving_label", "100 g")

    if score == "healthy":
        result["indicator_color"] = "green"
        result["indicator_label"] = "Better choice"
        result["indicator_reason"] = "Balanced protein and fat profile for an everyday meal."
    elif score == "moderate":
        result["indicator_color"] = "blue"
        result["indicator_label"] = "Moderate"
        result["indicator_reason"] = "Fits well into a balanced meal when portion size is controlled."
    elif score == "limit":
        result["indicator_color"] = "red"
        result["indicator_label"] = "High / Limit"
        if fat >= 12:
            result["indicator_reason"] = f"High fat content ({fat} g per {serving_text})."
        else:
            result["indicator_reason"] = f"Calorie-dense item ({calories} kcal per {serving_text})."
    else:
        result["indicator_color"] = "gray"
        result["indicator_label"] = "Unknown"
        result["indicator_reason"] = "Nutrition indicator unavailable for this item."

    return result


def get_nutrition(
    food_name: str,
    use_serving: bool = False,
    csv_path: str | Path = DEFAULT_CSV_PATH,
    nutrition_df: pd.DataFrame | None = None,
) -> dict:
    key = _normalize_food_name(food_name) if food_name else "unknown"
    df = nutrition_df if nutrition_df is not None else load_nutrition_df(csv_path)

    if key not in df.index:
        base = {
            "food_name": key,
            "calories": 0.0,
            "protein": 0.0,
            "carbs": 0.0,
            "fat": 0.0,
            "fiber": 0.0,
            "sugar": 0.0,
            "serving_grams": 100.0,
            "serving_label": "100 g",
            "health_score": "Unknown",
            "recommendations": _recommendations_for(key, "Unknown", found=False),
        }
        return add_health_indicator(base)

    row = df.loc[key]
    base_serving = (
        float(row["serving_g"])
        if "serving_g" in df.columns and pd.notna(row["serving_g"])
        else 100.0
    )
    if base_serving <= 0:
        base_serving = 100.0

    scale = (base_serving / 100.0) if use_serving else 1.0
    grams_shown = base_serving if use_serving else 100.0
    serving_label = f"{int(grams_shown) if float(grams_shown).is_integer() else grams_shown} g"

    def _num(col: str) -> float:
        if col not in df.columns or pd.isna(row[col]):
            return 0.0
        return round(float(row[col]) * scale, 2)

    cal_col = next(
        (c for c in ("calories", "calories_kcal", "kcal") if c in df.columns),
        "calories",
    )
    calories = _num(cal_col)
    protein = _num("protein_g")
    carbs = _num("carbs_g")
    fat = _num("fat_g")
    fiber = _num("fiber_g")
    sugar = _num("sugar_g")
    health_score = _infer_health_score(calories, protein, fat, found=True)

    item = {
        "food_name": key,
        "calories": calories,
        "protein": protein,
        "carbs": carbs,
        "fat": fat,
        "fiber": fiber,
        "sugar": sugar,
        "serving_grams": grams_shown,
        "serving_label": serving_label,
        "health_score": health_score,
        "recommendations": _recommendations_for(key, health_score, found=True),
    }
    return add_health_indicator(item)


def calculate_meal_nutrition(
    detections: list[dict],
    csv_path: str | Path = DEFAULT_CSV_PATH,
    use_serving: bool = False,
) -> dict:
    df = load_nutrition_df(csv_path)
    totals = {
        "calories": 0.0,
        "protein": 0.0,
        "carbs": 0.0,
        "fat": 0.0,
        "fiber": 0.0,
        "sugar": 0.0,
        "item_count": len(detections),
        "items": [],
    }

    for det in detections:
        food = det["food"]
        nut = get_nutrition(food, use_serving=use_serving, nutrition_df=df)

        for macro in ("calories", "protein", "carbs", "fat", "fiber", "sugar"):
            totals[macro] += float(nut.get(macro, 0.0))

        totals["items"].append({
            "food": food,
            "confidence": det.get("confidence", 0.0),
            "bbox": det.get("bbox", []),
            "health_score": nut["health_score"],
            "serving_label": nut["serving_label"],
            "calories": nut["calories"],
            "protein": nut["protein"],
            "carbs": nut["carbs"],
            "fat": nut["fat"],
        })

    for macro in ("calories", "protein", "carbs", "fat", "fiber", "sugar"):
        totals[macro] = round(totals[macro], 2)

    return totals