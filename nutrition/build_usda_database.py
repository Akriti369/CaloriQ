import pandas as pd
from pathlib import Path


# ==========================================================
# CALORIQ — USDA FOUNDATION FOOD DATABASE BUILDER
# ==========================================================

print("=" * 70)
print("CALORIQ — USDA FOUNDATION FOOD DATABASE BUILDER")
print("=" * 70)


# ==========================================================
# PATHS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

USDA_DIR = BASE_DIR / "usda" / "foundation"

FOOD_FILE = USDA_DIR / "food.csv"
FOOD_NUTRIENT_FILE = USDA_DIR / "food_nutrient.csv"

OUTPUT_FILE = USDA_DIR / "_master.csv"


# ==========================================================
# CHECK FILES
# ==========================================================

if not FOOD_FILE.exists():
    print("\nERROR: food.csv not found!")
    print("Expected:")
    print(FOOD_FILE)
    raise SystemExit

if not FOOD_NUTRIENT_FILE.exists():
    print("\nERROR: food_nutrient.csv not found!")
    print("Expected:")
    print(FOOD_NUTRIENT_FILE)
    raise SystemExit


# ==========================================================
# LOAD FOOD DATA
# ==========================================================

print("\nLoading food.csv...")

food = pd.read_csv(
    FOOD_FILE,
    low_memory=False
)

print("Food records:", len(food))


# ==========================================================
# LOAD NUTRIENT DATA
# ==========================================================

print("\nLoading food_nutrient.csv...")

food_nutrient = pd.read_csv(
    FOOD_NUTRIENT_FILE,
    low_memory=False
)

print("Nutrient records:", len(food_nutrient))


# ==========================================================
# SHOW DATA TYPES
# ==========================================================

print("\nFood data types found:")

if "data_type" in food.columns:
    print(
        food["data_type"]
        .value_counts()
        .to_string()
    )


# ==========================================================
# KEEP ONLY FOUNDATION FOODS
# ==========================================================

if "data_type" in food.columns:

    foundation_food = food[
        food["data_type"]
        .astype(str)
        .str.lower()
        .eq("foundation_food")
    ].copy()

else:

    print("\nWARNING: data_type column not found.")
    print("Using all food records.")
    foundation_food = food.copy()


print(
    "\nFoundation food records:",
    len(foundation_food)
)


# ==========================================================
# NUTRIENT IDs
# ==========================================================

# USDA nutrient IDs identified from the dataset.

NUTRIENT_IDS = {
    1008: "calories_kcal",
    1003: "protein_g",
    1004: "fat_g",
    1005: "carbs_g",
    1079: "fiber_g",
}


print("\nRequired nutrient IDs:")

for nutrient_id, nutrient_name in NUTRIENT_IDS.items():
    print(
        f"{nutrient_id} -> {nutrient_name}"
    )


# ==========================================================
# CHECK WHICH NUTRIENT IDs EXIST
# ==========================================================

available_ids = set(
    pd.to_numeric(
        food_nutrient["nutrient_id"],
        errors="coerce"
    )
    .dropna()
    .astype(int)
    .unique()
)

print("\nNutrient ID availability:")

for nutrient_id, nutrient_name in NUTRIENT_IDS.items():

    if nutrient_id in available_ids:
        print(
            f"✓ {nutrient_id:<5} {nutrient_name}"
        )
    else:
        print(
            f"✗ {nutrient_id:<5} {nutrient_name} NOT FOUND"
        )


# ==========================================================
# KEEP REQUIRED NUTRIENTS
# ==========================================================

nutrition = food_nutrient[
    pd.to_numeric(
        food_nutrient["nutrient_id"],
        errors="coerce"
    )
    .isin(NUTRIENT_IDS.keys())
].copy()


print(
    "\nRelevant nutrient records:",
    len(nutrition)
)


# ==========================================================
# CONVERT NUTRIENT IDs TO NAMES
# ==========================================================

nutrition["nutrient_name"] = (
    pd.to_numeric(
        nutrition["nutrient_id"],
        errors="coerce"
    )
    .astype("Int64")
    .map(NUTRIENT_IDS)
)


# ==========================================================
# MAKE AMOUNT NUMERIC
# ==========================================================

nutrition["amount"] = pd.to_numeric(
    nutrition["amount"],
    errors="coerce"
)


# Remove rows where amount is completely missing.

nutrition = nutrition[
    nutrition["amount"].notna()
].copy()


print(
    "Valid nutrient values:",
    len(nutrition)
)


# ==========================================================
# KEEP ONLY NEEDED COLUMNS
# ==========================================================

nutrition = nutrition[
    [
        "fdc_id",
        "nutrient_name",
        "amount"
    ]
]


# ==========================================================
# HANDLE MULTIPLE VALUES
# ==========================================================

# Some foods may have more than one record for the
# same nutrient. We take the first NON-MISSING value.

def first_valid(series):

    values = series.dropna()

    if len(values) == 0:
        return None

    return values.iloc[0]


nutrition = nutrition.pivot_table(
    index="fdc_id",
    columns="nutrient_name",
    values="amount",
    aggfunc=first_valid
).reset_index()


# ==========================================================
# MAKE SURE ALL EXPECTED COLUMNS EXIST
# ==========================================================

expected_columns = [
    "calories_kcal",
    "protein_g",
    "fat_g",
    "carbs_g",
    "fiber_g",
]

for column in expected_columns:

    if column not in nutrition.columns:

        nutrition[column] = pd.NA


# ==========================================================
# KEEP FOUNDATION FOOD INFORMATION
# ==========================================================

food_info = foundation_food[
    [
        "fdc_id",
        "description",
        "data_type"
    ]
].copy()


# ==========================================================
# MERGE FOOD + NUTRITION
# ==========================================================

master = food_info.merge(
    nutrition,
    on="fdc_id",
    how="left"
)


# ==========================================================
# REMOVE DUPLICATES
# ==========================================================

master = master.drop_duplicates(
    subset=["fdc_id"]
)


# ==========================================================
# REORDER COLUMNS
# ==========================================================

master = master[
    [
        "fdc_id",
        "description",
        "data_type",
        "calories_kcal",
        "protein_g",
        "carbs_g",
        "fat_g",
        "fiber_g",
    ]
]


# ==========================================================
# SORT
# ==========================================================

master = master.sort_values(
    by="description",
    na_position="last"
)


# ==========================================================
# SAVE
# ==========================================================

master.to_csv(
    OUTPUT_FILE,
    index=False
)


# ==========================================================
# SUMMARY
# ==========================================================

print("\n" + "=" * 70)
print("USDA DATABASE CREATED")
print("=" * 70)

print(
    "\nFood records:",
    len(master)
)

print(
    "Columns:",
    len(master.columns)
)

print(
    "\nSaved to:"
)

print(
    OUTPUT_FILE
)


print("\nColumns:")

for column in master.columns:
    print("-", column)


# ==========================================================
# NUTRITION COVERAGE
# ==========================================================

print("\nNutrition coverage:")

for column in expected_columns:

    available = master[column].notna().sum()

    print(
        f"{column:<18} {available}/{len(master)}"
    )


# ==========================================================
# SAMPLE RECORDS WITH NUTRITION
# ==========================================================

print("\nSample foods with nutrition data:")

sample = master[
    master[expected_columns]
    .notna()
    .any(axis=1)
].head(10)


print(
    sample.to_string(index=False)
)


print("\nDone.")