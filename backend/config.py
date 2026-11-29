"""
Project Configuration
FoodScanner AI Food Nutrition Scanner
"""

from pathlib import Path
import os

# ===========================
# BASE DIRECTORY
# ===========================

BASE_DIR = Path(__file__).resolve().parent.parent

# ===========================
# SECRET KEY
# ===========================

SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "change_this_to_a_secure_random_secret_key"
)

# ===========================
# UPLOAD SETTINGS
# ===========================

UPLOAD_FOLDER = BASE_DIR / "uploads"

ALLOWED_EXTENSIONS = {
    "jpg",
    "jpeg",
    "png",
    "bmp",
    "webp"
}

MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB

# ===========================
# YOLO MODEL SETTINGS
# ===========================

YOLO_MODEL_PATH = BASE_DIR / "models" / "best.pt"

YOLO_IMAGE_SIZE = 640

CONF_THRESHOLD = 0.48

IOU_THRESHOLD = 0.45

TOP_K_PREDICTIONS = 3

# ===========================
# DATABASE
# ===========================

DATABASE_PATH = BASE_DIR / "foodscanner.db"

# ===========================
# APP SETTINGS
# ===========================

DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"

HOST = os.environ.get("HOST", "127.0.0.1")

PORT = int(os.environ.get("PORT", "5000"))

# ===========================
# SCAN HISTORY
# ===========================

MAX_HISTORY = 1000

# ===========================
# CREATE REQUIRED DIRECTORIES
# ===========================

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

(BASE_DIR / "models").mkdir(exist_ok=True)

(BASE_DIR / "datasets").mkdir(exist_ok=True)

(BASE_DIR / "static").mkdir(exist_ok=True)

(BASE_DIR / "templates").mkdir(exist_ok=True)