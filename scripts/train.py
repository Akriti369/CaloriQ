"""
CaloriQ — YOLO11s 22-Class Food Detection Trainer
Trains on clean_dataset_22cls/ (weak/overlapping classes removed).
"""

from pathlib import Path
import torch
from ultralytics import YOLO
import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_YAML = PROJECT_ROOT / "clean_dataset_22cls" / "data.yaml"
RUNS_DIR = PROJECT_ROOT / "runs"


def main():
    if not DATA_YAML.exists():
        raise FileNotFoundError(f"data.yaml not found at: {DATA_YAML}")

    with open(DATA_YAML, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}

    nc = cfg.get("nc", 0)
    names = cfg.get("names", [])
    print(f"[CaloriQ] Loaded {nc}-Class Dataset: {names}")

    has_cuda = torch.cuda.is_available()
    device = 0 if has_cuda else "cpu"
    batch_size = 16 if has_cuda else 8
    epochs = 75 if has_cuda else 30

    model_name = "yolo11s.pt" if has_cuda else "yolo11n.pt"
    print(f"[INFO] Device: {device} (CUDA: {has_cuda}) | Model: {model_name} | Epochs: {epochs}")

    model = YOLO(model_name)
    model.train(
        data=str(DATA_YAML),
        epochs=epochs,
        imgsz=640,
        batch=batch_size,
        device=device,
        workers=0,
        patience=15,
        project=str(RUNS_DIR),
        name="caloriq_22cls_run",
        exist_ok=True,
        pretrained=True,
        optimizer="AdamW",
        lr0=0.001,
        lrf=0.01,
        cos_lr=True,
        cls=1.0,
        mosaic=1.0,
        mixup=0.15,
        degrees=10.0,
        translate=0.1,
        scale=0.5,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        close_mosaic=10,
        amp=has_cuda,
        verbose=True,
    )

    metrics = model.val(data=str(DATA_YAML), split="val")
    print(f"\n[DONE] mAP50: {metrics.box.map50:.4f} | mAP50-95: {metrics.box.map:.4f}")
    best_weights = RUNS_DIR / "caloriq_22cls_run" / "weights" / "best.pt"
    print(f"Best weights saved at: {best_weights}")


if __name__ == "__main__":
    main()
