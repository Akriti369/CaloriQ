from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)

from backend.config import UPLOAD_FOLDER
from backend.history import (
    clear_scan_history,
    delete_scan,
    get_scan_by_id,
    get_scan_history,
    save_scan,
)
from backend.nutrition import (
    add_health_indicator,
    calculate_meal_nutrition,
    get_nutrition,
)
from backend.predictor import predictor
from backend.utils import (
    allowed_file,
    delete_file,
    generate_unique_filename,
    get_upload_path,
)

main = Blueprint("main", __name__)


def _build_meal_health_summary(meal_items: list[dict], primary_food: str) -> dict:
  if not meal_items:
    return get_nutrition(primary_food)

  unique_foods = []
  seen = set()
  for item in meal_items:
    food = item.get("food", "")
    if food and food not in seen:
      seen.add(food)
      unique_foods.append(food)

  if len(unique_foods) == 1:
    base = get_nutrition(unique_foods[0])
    base["meal_items"] = meal_items
    return base

  scores = [
      str(get_nutrition(f).get("health_score", "")).strip().lower()
      for f in unique_foods
  ]
  recommendations = []
  rec_seen = set()
  for f in unique_foods:
    for rec in get_nutrition(f).get("recommendations", []):
      if rec not in rec_seen:
        rec_seen.add(rec)
        recommendations.append(rec)

  if "limit" in scores:
    overall_score = "Limit"
    reason = "Meal includes high-calorie, high-sugar, or high-fat items—keep portions controlled."
  elif all(s == "healthy" for s in scores if s):
    overall_score = "Healthy"
    reason = "Detected items combine well for a balanced, nutrient-dense plate."
  else:
    overall_score = "Moderate"
    reason = "Mixed meal with varied macros—balance portion sizes across items."

  indicated = add_health_indicator({"health_score": overall_score})
  return {
      "health_score": overall_score,
      "indicator_color": indicated["indicator_color"],
      "indicator_label": indicated["indicator_label"],
      "indicator_reason": reason,
      "recommendations": recommendations[:4],
      "meal_items": meal_items,
  }


@main.route("/", methods=["GET"])
def index():
  return render_template("index.html")


@main.route("/scan", methods=["POST"])
def scan():
  if "food_image" not in request.files:
    flash("Please select a food image.", "error")
    return redirect(url_for("main.index"))

  uploaded_file = request.files["food_image"]
  if uploaded_file.filename == "":
    flash("Please select an image before scanning.", "error")
    return redirect(url_for("main.index"))

  if not allowed_file(uploaded_file.filename):
    flash(
        "Invalid image format. Allowed formats: JPG, JPEG, PNG, BMP and WEBP.",
        "error",
    )
    return redirect(url_for("main.index"))

  try:
    filename = generate_unique_filename(uploaded_file.filename)
  except ValueError:
    flash("Invalid filename.", "error")
    return redirect(url_for("main.index"))

  file_path = get_upload_path(filename)
  annotated_name = f"boxed_{filename}"
  annotated_path = get_upload_path(annotated_name)

  try:
    uploaded_file.save(file_path)
  except OSError:
    flash("Unable to save the uploaded image.", "error")
    return redirect(url_for("main.index"))

  try:
    prediction_result = predictor.predict_plate(
        file_path, annotated_output_path=annotated_path
    )
  except FileNotFoundError as exc:
    delete_file(file_path)
    delete_file(annotated_path)
    flash(str(exc), "error")
    return redirect(url_for("main.index"))
  except Exception:
    delete_file(file_path)
    delete_file(annotated_path)
    flash(
        "An unexpected error occurred while analyzing the image.",
        "error",
    )
    return redirect(url_for("main.index"))

  predicted_food = prediction_result.get("prediction", "Unknown")
  confidence = prediction_result.get("confidence", 0.0)
  top_predictions = prediction_result.get("top_predictions", [])
  detections = prediction_result.get("detections", [])

  if detections:
    meal_summary = calculate_meal_nutrition(detections)
    health_info = _build_meal_health_summary(
        meal_summary["items"], predicted_food
    )
    nutrition = {
        "calories": meal_summary["calories"],
        "protein": meal_summary["protein"],
        "fat": meal_summary["fat"],
        "carbs": meal_summary["carbs"],
        "fiber": meal_summary["fiber"],
        "sugar": meal_summary["sugar"],
        "health_score": health_info.get("health_score", "Moderate"),
        "indicator_color": health_info.get("indicator_color", "blue"),
        "indicator_label": health_info.get("indicator_label", "Moderate"),
        "indicator_reason": health_info.get("indicator_reason", ""),
        "recommendations": health_info.get("recommendations", []),
        "meal_items": meal_summary["items"],
    }
  else:
    nutrition = get_nutrition(predicted_food)
    nutrition["meal_items"] = []

  display_image = annotated_name if annotated_path.exists() else filename

  try:
    save_scan(
        image_name=display_image,
        prediction=predicted_food,
        confidence=confidence,
        nutrition=nutrition,
    )
  except Exception:
    pass

  return render_template(
      "result.html",
      image_name=display_image,
      prediction=predicted_food,
      confidence=confidence,
      top_predictions=top_predictions,
      detections=detections,
      nutrition=nutrition,
  )


@main.route("/history", methods=["GET"])
def history():
  scans = get_scan_history()
  return render_template("history.html", scans=scans)


@main.route("/history/<int:scan_id>", methods=["GET"])
def history_detail(scan_id):
  scan_record = get_scan_by_id(scan_id)
  if scan_record is None:
    flash("Scan not found.", "error")
    return redirect(url_for("main.history"))

  meal_items = scan_record.get("meal_items", [])
  health_info = _build_meal_health_summary(
      meal_items, scan_record["prediction"]
  )

  nutrition = {
      "calories": scan_record["calories"],
      "protein": scan_record["protein"],
      "fat": scan_record["fat"],
      "carbs": scan_record["carbs"],
      "fiber": scan_record["fiber"],
      "sugar": scan_record["sugar"],
      "health_score": scan_record["health_score"],
      "indicator_color": health_info.get("indicator_color", "gray"),
      "indicator_label": health_info.get("indicator_label", "Unknown"),
      "indicator_reason": health_info.get("indicator_reason", ""),
      "recommendations": health_info.get("recommendations", []),
      "meal_items": meal_items,
  }

  return render_template(
      "result.html",
      history_record=scan_record,
      image_name=scan_record["image_name"],
      prediction=scan_record["prediction"],
      confidence=scan_record["confidence"],
      top_predictions=[{
          "food": scan_record["prediction"],
          "confidence": scan_record["confidence"],
      }],
      detections=meal_items,
      nutrition=nutrition,
  )


@main.route("/history/delete/<int:scan_id>", methods=["POST"])
def remove_history_item(scan_id):
  scan_record = get_scan_by_id(scan_id)
  if scan_record is None:
    flash("Scan not found.", "error")
    return redirect(url_for("main.history"))

  delete_scan(scan_id)
  delete_file(get_upload_path(scan_record["image_name"]))
  flash("Scan deleted successfully.", "success")
  return redirect(url_for("main.history"))


@main.route("/history/clear", methods=["POST"])
def clear_history():
  scans = get_scan_history()
  clear_scan_history()
  for scan in scans:
    delete_file(get_upload_path(scan["image_name"]))
  flash("Scan history cleared successfully.", "success")
  return redirect(url_for("main.history"))


@main.route("/uploads/<path:filename>", methods=["GET"])
def uploaded_file(filename):
  return send_from_directory(UPLOAD_FOLDER, filename)


@main.route("/about", methods=["GET"])
def about():
  return render_template("about.html")