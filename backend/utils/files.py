"""
utils/files.py

Filesystem helpers for uploads/outputs and gallery persistence.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from core.config import settings
from core.logging import get_logger

logger = get_logger("files")


def save_upload(content: bytes, filename: str, subdir: str = "") -> Path:
    """Persist an uploaded file and return its path."""
    target = settings.uploads_dir / subdir
    target.mkdir(parents=True, exist_ok=True)
    # prevent path traversal
    safe = Path(filename).name
    path = target / safe
    path.write_bytes(content)
    return path


def list_outputs() -> list[Path]:
    if not settings.outputs_dir.exists():
        return []
    return sorted(settings.outputs_dir.glob("*.png"), reverse=True)


def load_gallery() -> list[dict]:
    if not settings.gallery_db.exists():
        return []
    try:
        return json.loads(settings.gallery_db.read_text())
    except Exception:
        return []


def save_gallery_entry(entry: dict) -> list[dict]:
    gallery = load_gallery()
    gallery.insert(0, entry)
    settings.gallery_db.write_text(json.dumps(gallery, indent=2, default=str))
    return gallery


def install_lora(src_path: Path, name: str) -> Path:
    settings.lora_dir.mkdir(parents=True, exist_ok=True)
    dest = settings.lora_dir / Path(name).name
    shutil.copy(src_path, dest)
    return dest
