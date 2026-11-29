"""
CaloriQ — YOLO Food Prediction Engine

Loads the trained YOLO food detection model
and predicts single or multi-item food classes with bounding boxes
from an uploaded image.
"""

from pathlib import Path
from ultralytics import YOLO

from backend.config import CONF_THRESHOLD, IOU_THRESHOLD, YOLO_IMAGE_SIZE

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def resolve_model_path() -> Path:
    candidates = [
        PROJECT_ROOT / "runs" / "caloriq_22cls_run" / "weights" / "best.pt",
        PROJECT_ROOT / "models" / "best.pt",
        PROJECT_ROOT / "runs" / "caloriq_27cls_run" / "weights" / "best.pt",
        PROJECT_ROOT / "runs" / "caloriq_42cls_finetuned" / "weights" / "best.pt",
        PROJECT_ROOT / "runs" / "caloriq_42cls_gpu" / "weights" / "best.pt",
        PROJECT_ROOT / "runs" / "caloriq_21class_cpu" / "weights" / "best.pt",
        PROJECT_ROOT / "runs" / "caloriq_21class" / "weights" / "best.pt",
    ]
    for path in candidates:
        if path.exists():
            return path

    found_best = sorted(
        PROJECT_ROOT.rglob("best.pt"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if found_best:
        return found_best[0]

    raise FileNotFoundError(
        "Trained model 'best.pt' nahi mila. Check karein ki models/ ya runs/ mein best.pt maujood hai."
    )


def _normalize_food_name(raw_name: object) -> str:
    return "_".join(str(raw_name).strip().lower().split())


def _box_containment_ratio(inner_box: list[float], outer_box: list[float]) -> float:
    ix1 = max(inner_box[0], outer_box[0])
    iy1 = max(inner_box[1], outer_box[1])
    ix2 = min(inner_box[2], outer_box[2])
    iy2 = min(inner_box[3], outer_box[3])

    inter_w = max(0.0, ix2 - ix1)
    inter_h = max(0.0, iy2 - iy1)
    inter_area = inter_w * inter_h

    inner_area = max(0.0, inner_box[2] - inner_box[0]) * max(0.0, inner_box[3] - inner_box[1])
    if inner_area <= 0:
        return 0.0
    return inter_area / inner_area


def _suppress_nested_same_class(detections: list[dict], containment_thresh: float = 0.70) -> list[dict]:
    kept = []
    for det in detections:
        is_nested = False
        for existing in kept:
            if det["food"] == existing["food"]:
                if _box_containment_ratio(det["bbox"], existing["bbox"]) >= containment_thresh:
                    is_nested = True
                    break
        if not is_nested:
            kept.append(det)
    return kept


class FoodPredictor:
    def __init__(
        self,
        conf_threshold: float = CONF_THRESHOLD,
        iou_threshold: float = IOU_THRESHOLD,
        imgsz: int = YOLO_IMAGE_SIZE,
    ):
        self.model = None
        self.model_path = None
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.imgsz = imgsz

    def load_model(self):
        if self.model is not None:
            return self.model

        self.model_path = resolve_model_path()
        print(f"[CaloriQ] Loading YOLO model from: {self.model_path}")
        self.model = YOLO(str(self.model_path))
        num_classes = len(getattr(self.model, "names", {}) or {})
        print(f"[CaloriQ] Model loaded with {num_classes} classes.")
        return self.model

    def predict_plate(self, image_path, annotated_output_path=None):
        model = self.load_model()

        results = model.predict(
            source=str(image_path),
            imgsz=self.imgsz,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            agnostic_nms=True,
            max_det=15,
            verbose=False,
        )

        if not results:
            return {
                "prediction": "Unknown",
                "confidence": 0.0,
                "top_predictions": [],
                "detections": [],
            }

        result = results[0]

        if result.boxes is None or len(result.boxes) == 0:
            return {
                "prediction": "Unknown",
                "confidence": 0.0,
                "top_predictions": [],
                "detections": [],
            }

        raw_detections = []
        names_map = getattr(result, "names", None) or getattr(model, "names", {})

        for i in range(len(result.boxes)):
            cls_id = int(result.boxes.cls[i].item())
            confidence = float(result.boxes.conf[i].item())
            bbox = [round(float(coord), 1) for coord in result.boxes.xyxy[i].tolist()]

            if isinstance(names_map, dict):
                raw_label = names_map.get(cls_id, f"class_{cls_id}")
            elif isinstance(names_map, (list, tuple)) and 0 <= cls_id < len(names_map):
                raw_label = names_map[cls_id]
            else:
                raw_label = f"class_{cls_id}"

            food_name = _normalize_food_name(raw_label)

            raw_detections.append(
                {
                    "food": food_name,
                    "confidence": round(confidence, 4),
                    "bbox": bbox,
                }
            )

        raw_detections.sort(key=lambda x: x["confidence"], reverse=True)
        detections = _suppress_nested_same_class(raw_detections)

        if annotated_output_path is not None:
            try:
                import cv2

                img = cv2.imread(str(image_path))
                if img is not None:
                    palette = [
                        (180, 30, 190),
                        (34, 139, 34),
                        (220, 90, 20),
                        (20, 140, 220),
                        (160, 40, 90),
                    ]
                    for idx, det in enumerate(detections):
                        x1, y1, x2, y2 = [int(round(v)) for v in det["bbox"]]
                        color = palette[idx % len(palette)]
                        label_text = f"{det['food']} {det['confidence']:.2f}"
                        cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
                        (tw, th), _ = cv2.getTextSize(
                            label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2
                        )
                        top_y = max(y1, th + 8)
                        cv2.rectangle(
                            img, (x1, top_y - th - 8), (x1 + tw + 8, top_y), color, -1
                        )
                        cv2.putText(
                            img,
                            label_text,
                            (x1 + 4, top_y - 4),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.55,
                            (255, 255, 255),
                            2,
                        )
                    out_path = Path(annotated_output_path)
                    out_path.parent.mkdir(parents=True, exist_ok=True)
                    cv2.imwrite(str(out_path), img)
            except Exception:
                pass

        unique_predictions = []
        seen_foods = set()

        for item in detections:
            food_name = item["food"]
            if food_name in seen_foods:
                continue
            seen_foods.add(food_name)
            unique_predictions.append(item)

        if not unique_predictions:
            return {
                "prediction": "Unknown",
                "confidence": 0.0,
                "top_predictions": [],
                "detections": [],
            }

        if len(unique_predictions) == 1:
            primary_label = unique_predictions[0]["food"]
        else:
            top_names = [u["food"].replace("_", " ").title() for u in unique_predictions[:3]]
            primary_label = f"Meal ({', '.join(top_names)})"

        return {
            "prediction": primary_label,
            "confidence": unique_predictions[0]["confidence"],
            "top_predictions": unique_predictions[:3],
            "detections": detections,
        }

    def predict(self, image_path):
        full = self.predict_plate(image_path=image_path, annotated_output_path=None)
        return {
            "prediction": full["prediction"],
            "confidence": full["confidence"],
            "top_predictions": full["top_predictions"],
        }


predictor = FoodPredictor(
    conf_threshold=CONF_THRESHOLD,
    iou_threshold=IOU_THRESHOLD,
    imgsz=YOLO_IMAGE_SIZE,
)