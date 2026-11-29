from pathlib import Path
from uuid import uuid4
from werkzeug.utils import secure_filename

from backend.config import ALLOWED_EXTENSIONS, UPLOAD_FOLDER


def allowed_file(filename: str) -> bool:
    if not filename or "." not in filename:
        return False
    return filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def get_file_extension(filename: str) -> str:
    if not filename or "." not in filename:
        raise ValueError("File does not have a valid extension.")
    return filename.rsplit(".", 1)[1].lower()


def generate_unique_filename(filename: str) -> str:
    safe_name = secure_filename(filename)
    if not safe_name:
        raise ValueError("Invalid filename.")
    ext = get_file_extension(safe_name)
    stem = safe_name.rsplit(".", 1)[0]
    return f"{uuid4().hex}_{stem}.{ext}"


def get_upload_path(filename: str) -> Path:
    return UPLOAD_FOLDER / filename


def get_file_size(file_path: Path) -> int:
    return file_path.stat().st_size


def delete_file(file_path: Path) -> bool:
    path = Path(file_path)
    if not path.exists() or not path.is_file():
        return False
    path.unlink()
    return True


def cleanup_uploads(max_files: int = 1000) -> int:
    files = [f for f in UPLOAD_FOLDER.iterdir() if f.is_file()]
    if len(files) <= max_files:
        return 0

    files.sort(key=lambda f: f.stat().st_mtime)
    deleted = 0
    for f in files[:-max_files]:
        try:
            f.unlink()
            deleted += 1
        except OSError:
            continue
    return deleted
