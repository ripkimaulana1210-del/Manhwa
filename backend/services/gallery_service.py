"""
services/gallery_service.py

Persists generation results into the gallery JSON DB and returns entries.
Each entry stores prompt, negative prompt, model, seed, resolution, date,
and the output image path. Also writes thumbnails.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from pathlib import Path

from core.config import settings
from core.logging import get_logger
from utils.files import save_gallery_entry
from utils.image import base64_to_pil, save_image

logger = get_logger("gallery")


def add_entry(prompt: str, negative_prompt: str, model_id: str, seed: int,
              width: int, height: int, image_data_uri: str) -> dict:
    # Persist the PNG to disk (extract base64)
    if "," in image_data_uri:
        b64 = image_data_uri.split(",", 1)[1]
    else:
        b64 = image_data_uri
    import base64
    img = base64_to_pil(b64)
    path: Path = save_image(img, settings.outputs_dir, prefix="gen")

    # thumbnail
    thumb = img.copy()
    thumb.thumbnail((256, 256))
    thumb_path = save_image(thumb, settings.outputs_dir, prefix="thumb")

    entry = {
        "id": str(uuid.uuid4()),
        "prompt": prompt,
        "negative_prompt": negative_prompt,
        "model_id": model_id,
        "seed": seed,
        "width": width,
        "height": height,
        "created_at": datetime.now().isoformat(),
        "image_path": str(path),
        "thumb": str(thumb_path),
    }
    save_gallery_entry(entry)
    return entry


def list_entries() -> list[dict]:
    from utils.files import load_gallery
    return load_gallery()


def delete_entry(entry_id: str) -> bool:
    from utils.files import load_gallery, save_gallery_entry
    gallery = load_gallery()
    new = [e for e in gallery if e.get("id") != entry_id]
    if len(new) == len(gallery):
        return False
    settings.gallery_db.write_text(__import__("json").dumps(new, indent=2, default=str))
    return True
