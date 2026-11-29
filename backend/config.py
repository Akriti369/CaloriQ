from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get("SECRET_KEY", "caloriq-dev-secret-key")

UPLOAD_FOLDER = BASE_DIR / "uploads"
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "bmp", "webp"}
MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB

YOLO_MODEL_PATH = BASE_DIR / "models" / "best.pt"
YOLO_IMAGE_SIZE = 640
CONF_THRESHOLD = 0.48
IOU_THRESHOLD = 0.45
TOP_K_PREDICTIONS = 3

DATABASE_PATH = BASE_DIR / "foodscanner.db"

DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "5000"))
MAX_HISTORY = 1000

for folder in (
    UPLOAD_FOLDER,
    BASE_DIR / "models",
    BASE_DIR / "datasets",
    BASE_DIR / "static",
    BASE_DIR / "templates",
):
    folder.mkdir(parents=True, exist_ok=True)
