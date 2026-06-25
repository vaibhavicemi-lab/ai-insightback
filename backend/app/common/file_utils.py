import os
import uuid
from pathlib import Path
from fastapi import UploadFile
from app.config import get_settings


DATA_EXTENSIONS = {".csv", ".xlsx", ".xls"}
DOC_EXTENSIONS = {".pdf", ".docx"}


def safe_filename(name: str) -> str:
    stem = Path(name).stem.replace(" ", "_")[:80]
    ext = Path(name).suffix.lower()
    return f"{stem}_{uuid.uuid4().hex[:10]}{ext}"


def validate_extension(filename: str, allowed: set[str]) -> str:
    ext = Path(filename).suffix.lower()
    if ext not in allowed:
        raise ValueError(f"Unsupported file type: {ext}")
    return ext


async def save_upload(file: UploadFile, subdir: str, allowed: set[str]) -> tuple[str, str]:
    ext = validate_extension(file.filename or "", allowed)
    settings = get_settings()
    target_dir = Path(settings.upload_dir) / subdir
    target_dir.mkdir(parents=True, exist_ok=True)
    path = target_dir / safe_filename(file.filename or f"upload{ext}")
    size = 0
    with path.open("wb") as out:
        while chunk := await file.read(1024 * 1024):
            size += len(chunk)
            if size > settings.max_upload_mb * 1024 * 1024:
                path.unlink(missing_ok=True)
                raise ValueError(f"File exceeds {settings.max_upload_mb} MB limit")
            out.write(chunk)
    return str(path), ext.lstrip(".")
