import pandas as pd
from pathlib import Path
import re


# ==========================================================
# PATHS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

ASSETS_DIR = BASE_DIR / "ifct" / "assets"

OUTPUT_FILE = BASE_DIR / "ifct_master.csv"


# ==========================================================
# CALORIQ REQUIRED COLUMNS
# ==========================================================

REQUIRED_COLUMNS = [
    "code",
    "name",
    "protcnt",
    "fatce",
    "fibtg",
    "choavldf",
    "enerc",
]


# ==========================================================
# CLEAN NUMERIC VALUES
# ==========================================================

def clean_numeric(value):
    """
    Convert values such as:

        13.27
        13.27±0.34

    into:

        13.27
    """

    if pd.isna(value):
        return None

    value = str(value).strip()

    match = re.match(
        r"^\s*(-?\d+(?:\.\d+)?)",
        value
    )

    if match:
        return float(match.group(1))

    return None


# ==========================================================
# MAIN
# ==========================================================

print("=" * 70)
print("CALORIQ — IFCT DATABASE BUILDER")
print("=" * 70)


# ----------------------------------------------------------
# Find CSV files
# ----------------------------------------------------------

csv_files = sorted(
    ASSETS_DIR.glob("*.csv")
)

print(
    f"\nIFCT CSV files found: {len(csv_files)}"
)

if not csv_files:

    raise FileNotFoundError(
        f"No CSV files found in: {ASSETS_DIR}"
    )


# ==========================================================
# LOAD FILES
# ==========================================================

dataframes = []

for file in csv_files:

    print(
        f"Reading: {file.name}"
    )

    df = pd.read_csv(
        file
    )

    # ------------------------------------------------------
    # Keep only useful columns that actually exist
    # ------------------------------------------------------

    available_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column in df.columns
    ]

    if "code" not in available_columns:
        print(
            f"  Skipping {file.name}: no code column."
        )
        continue

    df = df[
        available_columns
    ].copy()

    dataframes.append(
        df
    )


# ==========================================================
# COMBINE DATA
# ==========================================================

print("\nCombining IFCT food records...")


# Instead of merging every CSV by all columns,
# simply stack food records vertically.

master = pd.concat(
    dataframes,
    ignore_index=True
)


# ==========================================================
# REMOVE DUPLICATE FOOD RECORDS
# ==========================================================

master = master.drop_duplicates(
    subset=["code"],
    keep="first"
)


# ==========================================================
# CHECK REQUIRED COLUMNS
# ==========================================================

missing_columns = [
    column
    for column in REQUIRED_COLUMNS
    if column not in master.columns
]

if missing_columns:

    raise RuntimeError(
        "Required IFCT columns are missing: "
        + ", ".join(missing_columns)
    )


# ==========================================================
# KEEP CALORIQ COLUMNS
# ==========================================================

nutrition = master[
    REQUIRED_COLUMNS
].copy()


# ==========================================================
# CLEAN NUTRITION VALUES
# ==========================================================

numeric_columns = [
    "protcnt",
    "fatce",
    "fibtg",
    "choavldf",
    "enerc",
]


for column in numeric_columns:

    nutrition[column] = (
        nutrition[column]
        .apply(clean_numeric)
    )


# ==========================================================
# CONVERT ENERGY
# ==========================================================

# IFCT energy is stored in kJ.
# Convert kJ → kcal.

nutrition["calories_kcal"] = (
    nutrition["enerc"] / 4.184
)


# ==========================================================
# RENAME COLUMNS
# ==========================================================

nutrition.rename(
    columns={
        "protcnt": "protein_g",
        "fatce": "fat_g",
        "fibtg": "fiber_g",
        "choavldf": "carbs_g",
    },
    inplace=True
)


# ==========================================================
# ROUND VALUES
# ==========================================================

numeric_output_columns = [
    "protein_g",
    "fat_g",
    "fiber_g",
    "carbs_g",
    "enerc",
    "calories_kcal",
]


for column in numeric_output_columns:

    nutrition[column] = (
        nutrition[column]
        .round(2)
    )


# ==========================================================
# SAVE DATABASE
# ==========================================================

nutrition.to_csv(
    OUTPUT_FILE,
    index=False
)


# ==========================================================
# SUMMARY
# ==========================================================

print("\n" + "=" * 70)
print("DATABASE CREATED SUCCESSFULLY")
print("=" * 70)

print(
    f"\nFood records: {len(nutrition)}"
)

print(
    f"Columns: {len(nutrition.columns)}"
)

print(
    f"Saved to:\n{OUTPUT_FILE}"
)

print("\nColumns:")

for column in nutrition.columns:

    print(
        f"  - {column}"
    )


print("\nFirst 10 foods:")

print(
    nutrition.head(10).to_string(
        index=False
    )
)

print("\nDone.")