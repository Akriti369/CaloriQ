"""
CaloriQ — YOLO Model Evaluation
Evaluates the active YOLO food detection model and saves per-class metrics
to models/evaluation_results.json.
"""

import json
from pathlib import Path
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_PATH = BASE_DIR / "models" / "evaluation_results.json"


def resolve_data_yaml(num_classes: int) -> Path:
    candidates = [
        BASE_DIR / f"clean_dataset_{num_classes}cls" / "data.yaml",
        BASE_DIR / "clean_dataset_22cls" / "data.yaml",
        BASE_DIR / "clean_dataset_27cls" / "data.yaml",
        BASE_DIR / "clean_dataset" / "data.yaml",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError("No dataset data.yaml found for evaluation.")


def resolve_model_weights() -> Path:
    candidates = [
        BASE_DIR / "runs" / "caloriq_22cls_run" / "weights" / "best.pt",
        BASE_DIR / "models" / "best.pt",
        BASE_DIR / "runs" / "caloriq_27cls_run" / "weights" / "best.pt",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError("No trained best.pt weights found.")


def main():
    model_path = resolve_model_weights()
    model = YOLO(str(model_path))
    num_classes = len(model.names or {})
    data_yaml = resolve_data_yaml(num_classes)

    print(f"[CaloriQ] Evaluating {model_path} on {data_yaml} ({num_classes} classes)...")
    metrics = model.val(data=str(data_yaml), split="val", workers=0)

    per_class = []
    for i, cid in enumerate(metrics.box.ap_class_index):
        p, r, ap50, ap = metrics.box.class_result(i)
        per_class.append({
            "class_id": int(cid),
            "name": model.names[int(cid)],
            "precision": round(float(p), 4),
            "recall": round(float(r), 4),
            "mAP50": round(float(ap50), 4),
            "mAP50_95": round(float(ap), 4),
        })

    summary = {
        "model_path": str(model_path),
        "data_yaml": str(data_yaml),
        "num_classes": num_classes,
        "precision": round(float(metrics.box.mp), 4),
        "recall": round(float(metrics.box.mr), 4),
        "mAP50": round(float(metrics.box.map50), 4),
        "mAP50_95": round(float(metrics.box.map), 4),
        "per_class": per_class,
    }

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"[OK] Saved evaluation results to {RESULTS_PATH}")


if __name__ == "__main__":
    main()
