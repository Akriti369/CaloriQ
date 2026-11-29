"""
CaloriQ YOLO Dataset Preparation & Validation

Validates the YOLO dataset structure before training.

Expected structure:

datasets/
└── food_dataset/
    ├── data.yaml
    ├── images/
    │   ├── train/
    │   └── val/
    └── labels/
        ├── train/
        └── val/

The script checks:

- Required folders
- data.yaml
- Supported image formats
- Matching image/label files
- YOLO label format
- Class IDs
- Normalized bounding-box coordinates
- Empty/corrupt labels
- Dataset statistics
"""

from pathlib import Path
import sys

import yaml
from PIL import Image


# ==========================================================
# PROJECT PATHS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = (
    BASE_DIR
    / "datasets"
    / "food_dataset"
)

DATA_YAML = (
    DATASET_DIR
    / "data.yaml"
)

IMAGES_DIR = (
    DATASET_DIR
    / "images"
)

LABELS_DIR = (
    DATASET_DIR
    / "labels"
)


# ==========================================================
# CONFIGURATION
# ==========================================================

IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".webp"
}


EXPECTED_CLASSES = [
    "Roti",
    "Paratha",
    "Rice",
    "Biryani",
    "Dal",
    "Rajma",
    "Chole",
    "Sabzi",
    "Idli",
    "Dosa",
    "Poha",
    "Upma",
    "Samosa",
    "Pakora",
    "Sandwich",
    "Noodles",
    "Paneer",
    "Curd",
    "Egg",
    "Bread",
    "Potato",
    "Salad",
    "Apple",
    "Banana",
    "Orange",
]


# ==========================================================
# OUTPUT HELPERS
# ==========================================================

def print_header(title):
    """
    Print a formatted section heading.
    """

    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


def print_success(message):
    """
    Print a success message.
    """

    print(f"[OK] {message}")


def print_warning(message):
    """
    Print a warning message.
    """

    print(f"[WARNING] {message}")


def print_error(message):
    """
    Print an error message.
    """

    print(f"[ERROR] {message}")


# ==========================================================
# CHECK DATASET DIRECTORIES
# ==========================================================

def validate_directories():
    """
    Verify that the required YOLO directories exist.
    """

    print_header("CHECKING DATASET DIRECTORIES")

    required_directories = [
        DATASET_DIR,
        IMAGES_DIR,
        LABELS_DIR,
        IMAGES_DIR / "train",
        IMAGES_DIR / "val",
        LABELS_DIR / "train",
        LABELS_DIR / "val",
    ]

    errors = []

    for directory in required_directories:

        if directory.exists():

            print_success(
                f"Found: {directory.relative_to(BASE_DIR)}"
            )

        else:

            print_error(
                f"Missing: {directory.relative_to(BASE_DIR)}"
            )

            errors.append(directory)

    return errors


# ==========================================================
# LOAD DATA YAML
# ==========================================================

def load_data_yaml():
    """
    Load and validate data.yaml.
    """

    print_header("CHECKING DATA.YAML")

    if not DATA_YAML.exists():

        raise FileNotFoundError(
            f"data.yaml not found at:\n{DATA_YAML}"
        )

    try:

        with open(
            DATA_YAML,
            "r",
            encoding="utf-8"
        ) as file:

            config = yaml.safe_load(file)

    except yaml.YAMLError as exc:

        raise RuntimeError(
            f"Invalid YAML file:\n{exc}"
        ) from exc

    if not isinstance(config, dict):

        raise RuntimeError(
            "data.yaml must contain a YAML dictionary."
        )

    if "train" not in config:

        raise RuntimeError(
            "data.yaml is missing the 'train' field."
        )

    if "val" not in config:

        raise RuntimeError(
            "data.yaml is missing the 'val' field."
        )

    if "names" not in config:

        raise RuntimeError(
            "data.yaml is missing the 'names' field."
        )

    names = config["names"]

    if isinstance(names, dict):

        ordered_names = [
            str(names[key])
            for key in sorted(
                names,
                key=lambda value: int(value)
            )
        ]

    elif isinstance(names, list):

        ordered_names = [
            str(name)
            for name in names
        ]

    else:

        raise RuntimeError(
            "'names' in data.yaml must be a list or dictionary."
        )

    if not ordered_names:

        raise RuntimeError(
            "No classes were found in data.yaml."
        )

    print_success(
        f"Loaded {len(ordered_names)} classes."
    )

    print()

    for index, class_name in enumerate(
        ordered_names
    ):

        print(
            f"  {index:02d} -> {class_name}"
        )

    return config, ordered_names


# ==========================================================
# VALIDATE CLASS NAMES
# ==========================================================

def validate_classes(class_names):
    """
    Check that data.yaml contains the expected classes.
    """

    print_header("CHECKING FOOD CLASSES")

    expected = [
        name.lower()
        for name in EXPECTED_CLASSES
    ]

    actual = [
        name.lower()
        for name in class_names
    ]

    if len(actual) != 25:

        print_error(
            f"Expected 25 classes, found {len(actual)}."
        )

        return False

    if actual != expected:

        print_error(
            "Class order/names do not match the expected "
            "CaloriQ class list."
        )

        print(
            "\nExpected:"
        )

        for index, name in enumerate(
            EXPECTED_CLASSES
        ):

            print(
                f"  {index}: {name}"
            )

        print(
            "\nFound:"
        )

        for index, name in enumerate(
            class_names
        ):

            print(
                f"  {index}: {name}"
            )

        return False

    print_success(
        "All 25 food classes are correctly configured."
    )

    return True


# ==========================================================
# FIND IMAGES
# ==========================================================

def get_images(directory):
    """
    Return all supported image files in a directory.
    """

    if not directory.exists():
        return []

    return sorted(
        [
            path
            for path in directory.iterdir()
            if (
                path.is_file()
                and path.suffix.lower()
                in IMAGE_EXTENSIONS
            )
        ]
    )


# ==========================================================
# CHECK IMAGE FILES
# ==========================================================

def validate_images(
    image_directory
):
    """
    Check that images can be opened successfully.
    """

    images = get_images(
        image_directory
    )

    corrupt_images = []

    for image_path in images:

        try:

            with Image.open(
                image_path
            ) as image:

                image.verify()

        except Exception:

            corrupt_images.append(
                image_path
            )

    return images, corrupt_images


# ==========================================================
# CHECK IMAGE / LABEL MATCHING
# ==========================================================

def validate_image_label_pairs(
    images,
    label_directory
):
    """
    Verify every image has a corresponding label file.
    """

    missing_labels = []

    image_stems = {
        image.stem
        for image in images
    }

    label_stems = {
        label.stem
        for label in label_directory.glob(
            "*.txt"
        )
    }

    for image_stem in sorted(
        image_stems
    ):

        if image_stem not in label_stems:

            missing_labels.append(
                image_stem
            )

    orphan_labels = sorted(
        label_stems - image_stems
    )

    return (
        missing_labels,
        orphan_labels
    )


# ==========================================================
# VALIDATE YOLO LABEL
# ==========================================================

def validate_label_file(
    label_path,
    number_of_classes
):
    """
    Validate one YOLO annotation file.

    YOLO format:

    class_id center_x center_y width height

    All coordinates must be between 0 and 1.
    """

    errors = []

    try:

        with open(
            label_path,
            "r",
            encoding="utf-8"
        ) as file:

            lines = [
                line.strip()
                for line in file
                if line.strip()
            ]

    except OSError as exc:

        return [
            f"Unable to read label file: {exc}"
        ]

    if not lines:

        return [
            "Label file is empty."
        ]

    for line_number, line in enumerate(
        lines,
        start=1
    ):

        parts = line.split()

        if len(parts) != 5:

            errors.append(
                f"Line {line_number}: "
                "expected 5 values, "
                f"found {len(parts)}."
            )

            continue

        try:

            class_id = int(
                parts[0]
            )

            center_x = float(
                parts[1]
            )

            center_y = float(
                parts[2]
            )

            width = float(
                parts[3]
            )

            height = float(
                parts[4]
            )

        except ValueError:

            errors.append(
                f"Line {line_number}: "
                "all values must be numeric."
            )

            continue

        # --------------------------------------------------
        # Class ID
        # --------------------------------------------------

        if not (
            0 <= class_id < number_of_classes
        ):

            errors.append(
                f"Line {line_number}: "
                f"class ID {class_id} is outside "
                f"0-{number_of_classes - 1}."
            )

        # --------------------------------------------------
        # Coordinates
        # --------------------------------------------------

        coordinates = {
            "center_x": center_x,
            "center_y": center_y,
            "width": width,
            "height": height,
        }

        for name, value in coordinates.items():

            if not (
                0.0 <= value <= 1.0
            ):

                errors.append(
                    f"Line {line_number}: "
                    f"{name}={value} must be "
                    "between 0 and 1."
                )

        # --------------------------------------------------
        # Width / height
        # --------------------------------------------------

        if width <= 0:

            errors.append(
                f"Line {line_number}: "
                "width must be greater than 0."
            )

        if height <= 0:

            errors.append(
                f"Line {line_number}: "
                "height must be greater than 0."
            )

    return errors


# ==========================================================
# VALIDATE LABELS
# ==========================================================

def validate_labels(
    label_directory,
    number_of_classes
):
    """
    Validate every YOLO label file.
    """

    label_files = sorted(
        label_directory.glob(
            "*.txt"
        )
    )

    invalid_files = {}

    for label_file in label_files:

        errors = validate_label_file(
            label_file,
            number_of_classes
        )

        if errors:

            invalid_files[
                label_file.name
            ] = errors

    return (
        label_files,
        invalid_files
    )


# ==========================================================
# DATASET STATISTICS
# ==========================================================

def calculate_statistics(
    label_directories,
    number_of_classes
):
    """
    Calculate basic class distribution
    from YOLO annotations.
    """

    class_counts = {
        class_id: 0
        for class_id in range(
            number_of_classes
        )
    }

    for directory in label_directories:

        for label_file in directory.glob(
            "*.txt"
        ):

            try:

                with open(
                    label_file,
                    "r",
                    encoding="utf-8"
                ) as file:

                    for line in file:

                        parts = line.strip().split()

                        if len(parts) != 5:
                            continue

                        try:

                            class_id = int(
                                parts[0]
                            )

                        except ValueError:

                            continue

                        if class_id in class_counts:

                            class_counts[
                                class_id
                            ] += 1

            except OSError:

                continue

    return class_counts


# ==========================================================
# VALIDATE SPLIT
# ==========================================================

def validate_split(
    split_name,
    class_names
):
    """
    Validate one dataset split.
    """

    print_header(
        f"CHECKING {split_name.upper()} DATA"
    )

    image_directory = (
        IMAGES_DIR
        / split_name
    )

    label_directory = (
        LABELS_DIR
        / split_name
    )

    # ------------------------------------------------------
    # Images
    # ------------------------------------------------------

    (
        images,
        corrupt_images
    ) = validate_images(
        image_directory
    )

    print(
        f"Images found: {len(images)}"
    )

    if corrupt_images:

        print_error(
            f"Corrupt images: "
            f"{len(corrupt_images)}"
        )

        for image in corrupt_images[:10]:

            print(
                f"  - {image.name}"
            )

    else:

        print_success(
            "No corrupt images detected."
        )


    # ------------------------------------------------------
    # Image-label pairs
    # ------------------------------------------------------

    (
        missing_labels,
        orphan_labels
    ) = validate_image_label_pairs(

        images,

        label_directory
    )


    if missing_labels:

        print_error(
            f"Images without labels: "
            f"{len(missing_labels)}"
        )

        for name in missing_labels[:10]:

            print(
                f"  - {name}"
            )

    else:

        print_success(
            "Every image has a label file."
        )


    if orphan_labels:

        print_warning(
            f"Labels without matching images: "
            f"{len(orphan_labels)}"
        )

        for name in orphan_labels[:10]:

            print(
                f"  - {name}.txt"
            )

    else:

        print_success(
            "No orphan label files found."
        )


    # ------------------------------------------------------
    # Labels
    # ------------------------------------------------------

    (
        label_files,
        invalid_labels
    ) = validate_labels(

        label_directory,

        len(class_names)
    )


    print(
        f"Label files found: {len(label_files)}"
    )


    if invalid_labels:

        print_error(
            f"Invalid label files: "
            f"{len(invalid_labels)}"
        )

        for filename, errors in list(
            invalid_labels.items()
        )[:10]:

            print(
                f"\n  {filename}"
            )

            for error in errors:

                print(
                    f"    - {error}"
                )

    else:

        print_success(
            "All YOLO label files are valid."
        )


    # ------------------------------------------------------
    # Return status
    # ------------------------------------------------------

    has_errors = (
        bool(corrupt_images)
        or bool(missing_labels)
        or bool(invalid_labels)
    )

    return {
        "images": len(images),

        "labels": len(label_files),

        "corrupt_images": len(
            corrupt_images
        ),

        "missing_labels": len(
            missing_labels
        ),

        "orphan_labels": len(
            orphan_labels
        ),

        "invalid_labels": len(
            invalid_labels
        ),

        "has_errors": has_errors
    }


# ==========================================================
# PRINT CLASS DISTRIBUTION
# ==========================================================

def print_class_distribution(
    class_counts,
    class_names
):
    """
    Print annotation counts for each class.
    """

    print_header(
        "CLASS DISTRIBUTION"
    )

    total_annotations = sum(
        class_counts.values()
    )

    print(
        f"Total annotations: "
        f"{total_annotations}"
    )

    print()

    for class_id, class_name in enumerate(
        class_names
    ):

        count = class_counts.get(
            class_id,
            0
        )

        print(
            f"{class_id:02d}  "
            f"{class_name:<15} "
            f"{count:>6}"
        )

        if count == 0:

            print_warning(
                f"No annotations found for "
                f"class '{class_name}'."
            )


# ==========================================================
# MAIN
# ==========================================================

def main():

    print(
        "\n"
        + "=" * 60
    )

    print(
        "CALORIQ YOLO DATASET VALIDATION"
    )

    print(
        "=" * 60
    )


    # ------------------------------------------------------
    # Directories
    # ------------------------------------------------------

    directory_errors = (
        validate_directories()
    )

    if directory_errors:

        print(
            "\nDataset structure is incomplete."
        )

        sys.exit(1)


    # ------------------------------------------------------
    # YAML
    # ------------------------------------------------------

    try:

        (
            config,
            class_names
        ) = load_data_yaml()

    except (
        FileNotFoundError,
        RuntimeError
    ) as exc:

        print_error(
            str(exc)
        )

        sys.exit(1)


    # ------------------------------------------------------
    # Classes
    # ------------------------------------------------------

    classes_valid = (
        validate_classes(
            class_names
        )
    )

    if not classes_valid:

        sys.exit(1)


    # ------------------------------------------------------
    # Train
    # ------------------------------------------------------

    train_result = validate_split(
        "train",
        class_names
    )


    # ------------------------------------------------------
    # Validation
    # ------------------------------------------------------

    val_result = validate_split(
        "val",
        class_names
    )


    # ------------------------------------------------------
    # Statistics
    # ------------------------------------------------------

    class_counts = (
        calculate_statistics(

            [
                LABELS_DIR / "train",
                LABELS_DIR / "val"
            ],

            len(class_names)
        )
    )


    print_class_distribution(
        class_counts,
        class_names
    )


    # ------------------------------------------------------
    # Final summary
    # ------------------------------------------------------

    print_header(
        "FINAL DATASET SUMMARY"
    )

    print(
        f"Training images: "
        f"{train_result['images']}"
    )

    print(
        f"Validation images: "
        f"{val_result['images']}"
    )

    print(
        f"Training labels: "
        f"{train_result['labels']}"
    )

    print(
        f"Validation labels: "
        f"{val_result['labels']}"
    )


    total_images = (
        train_result["images"]
        + val_result["images"]
    )


    total_errors = (
        train_result["corrupt_images"]
        + train_result["missing_labels"]
        + train_result["invalid_labels"]

        + val_result["corrupt_images"]
        + val_result["missing_labels"]
        + val_result["invalid_labels"]
    )


    print(
        f"Total images: "
        f"{total_images}"
    )

    print(
        f"Total detected errors: "
        f"{total_errors}"
    )


    # ------------------------------------------------------
    # Final decision
    # ------------------------------------------------------

    if (
        train_result["has_errors"]
        or val_result["has_errors"]
    ):

        print(
            "\n[FAILED] "
            "Fix the dataset errors before training."
        )

        sys.exit(1)


    print(
        "\n[SUCCESS] "
        "Dataset validation passed."
    )

    print(
        "The dataset is ready for YOLO training."
    )


# ==========================================================
# ENTRY POINT
# ==========================================================

if __name__ == "__main__":
    main()