"""
Helper script to package clean_dataset_22cls into a single zip file
for easy 1-click upload to Google Colab.
"""

import shutil
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
DATASET_DIR = PROJECT_ROOT / "clean_dataset_22cls"
ZIP_OUTPUT = PROJECT_ROOT / "clean_dataset_22cls"

print(f"Creating zip from {DATASET_DIR}...")
shutil.make_archive(str(ZIP_OUTPUT), "zip", str(DATASET_DIR))
print(f"[OK] Created {ZIP_OUTPUT}.zip successfully!")
