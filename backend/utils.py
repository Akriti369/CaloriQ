"""
Utility Functions
FoodScanner AI Food Nutrition Scanner
"""

from pathlib import Path
from uuid import uuid4

from werkzeug.utils import secure_filename

from backend.config import (
    ALLOWED_EXTENSIONS,
    UPLOAD_FOLDER,
)


# ==========================================================
# FILE VALIDATION
# ==========================================================

def allowed_file(filename: str) -> bool:
    """
    Check whether an uploaded file has an allowed extension.

    Args:
        filename: Original uploaded filename.

    Returns:
        bool: True if the extension is allowed, otherwise False.
    """

    if not filename:
        return False

    if "." not in filename:
        return False

    extension = filename.rsplit(".", 1)[1].lower()

    return extension in ALLOWED_EXTENSIONS


# ==========================================================
# FILE EXTENSION
# ==========================================================

def get_file_extension(filename: str) -> str:
    """
    Extract the lowercase extension from a filename.

    Args:
        filename: Original filename.

    Returns:
        str: File extension without the dot.

    Raises:
        ValueError: If filename has no extension.
    """

    if not filename or "." not in filename:
        raise ValueError("File does not have a valid extension.")

    return filename.rsplit(".", 1)[1].lower()


# ==========================================================
# UNIQUE FILENAME
# ==========================================================

def generate_unique_filename(filename: str) -> str:
    """
    Generate a secure and unique filename.

    Example:
        pizza.jpg

    becomes something like:
        7d8f3a21c4b94c6a8f1a_pizza.jpg

    Args:
        filename: Original uploaded filename.

    Returns:
        str: Unique safe filename.
    """

    safe_name = secure_filename(filename)

    if not safe_name:
        raise ValueError("Invalid filename.")

    extension = get_file_extension(safe_name)

    unique_id = uuid4().hex

    return f"{unique_id}_{safe_name.rsplit('.', 1)[0]}.{extension}"


# ==========================================================
# UPLOAD PATH
# ==========================================================

def get_upload_path(filename: str) -> Path:
    """
    Return the complete path for an uploaded file.

    Args:
        filename: Filename inside the uploads directory.

    Returns:
        pathlib.Path: Complete upload path.
    """

    return UPLOAD_FOLDER / filename


# ==========================================================
# FILE SIZE
# ==========================================================

def get_file_size(file_path: Path) -> int:
    """
    Get file size in bytes.

    Args:
        file_path: Path to the file.

    Returns:
        int: File size in bytes.
    """

    return file_path.stat().st_size


# ==========================================================
# DELETE FILE
# ==========================================================

def delete_file(file_path: Path) -> bool:
    """
    Safely delete a file if it exists.

    Args:
        file_path: Path to the file.

    Returns:
        bool: True if deleted, False if file didn't exist.
    """

    path = Path(file_path)

    if not path.exists():
        return False

    if not path.is_file():
        return False

    path.unlink()

    return True


# ==========================================================
# CLEAN OLD UPLOADS
# ==========================================================

def cleanup_uploads(max_files: int = 1000) -> int:
    """
    Remove oldest uploaded images when the upload directory
    exceeds the specified number of files.

    Args:
        max_files: Maximum number of files to retain.

    Returns:
        int: Number of deleted files.
    """

    files = [
        file
        for file in UPLOAD_FOLDER.iterdir()
        if file.is_file()
    ]

    if len(files) <= max_files:
        return 0

    files.sort(
        key=lambda file: file.stat().st_mtime
    )

    files_to_delete = files[:-max_files]

    deleted_count = 0

    for file in files_to_delete:
        try:
            file.unlink()
            deleted_count += 1
        except OSError:
            continue

    return deleted_count