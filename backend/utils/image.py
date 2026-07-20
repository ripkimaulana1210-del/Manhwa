"""
utils/image.py

Image helpers: loading, saving, resizing, base64 conversion, mask operations
for inpainting/outpainting, and ControlNet auxiliary preprocessing.
"""
from __future__ import annotations

import base64
import io
from pathlib import Path

import numpy as np
import PIL.Image as Image

from core.logging import get_logger

logger = get_logger("image")

MAX_DIM = 2048


def load_image(src) -> Image.Image:
    """Load a PIL image from path, bytes, or file-like."""
    if isinstance(src, Image.Image):
        return src.convert("RGB")
    if isinstance(src, (str, Path)):
        return Image.open(src).convert("RGB")
    if isinstance(src, bytes):
        return Image.open(io.BytesIO(src)).convert("RGB")
    return Image.open(src).convert("RGB")


def pil_to_bytes(img: Image.Image, fmt: str = "PNG") -> bytes:
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


def pil_to_base64(img: Image.Image, fmt: str = "PNG") -> str:
    return base64.b64encode(pil_to_bytes(img, fmt)).decode("utf-8")


def base64_to_pil(data: str) -> Image.Image:
    """Accept raw base64 or a data URI."""
    if "," in data:
        data = data.split(",", 1)[1]
    return load_image(base64.b64decode(data))


def resize_image(img: Image.Image, width: int, height: int,
                 keep_aspect: bool = False) -> Image.Image:
    width = max(64, min(MAX_DIM, int(width)))
    height = max(64, min(MAX_DIM, int(height)))
    if keep_aspect:
        img.thumbnail((width, height), Image.LANCZOS)
        canvas = Image.new("RGB", (width, height), (0, 0, 0))
        canvas.paste(img, ((width - img.width) // 2, (height - img.height) // 2))
        return canvas
    return img.resize((width, height), Image.LANCZOS)


def make_transparent_mask(size) -> Image.Image:
    return Image.new("L", size, 0)


def composite_mask(base: Image.Image, mask: Image.Image) -> Image.Image:
    """Ensure mask matches base size (grayscale, white = area to change)."""
    return mask.convert("L").resize(base.size, Image.NEAREST)


def expand_canvas(img: Image.Image, left: int = 0, right: int = 0,
                  top: int = 0, bottom: int = 0, fill=(0, 0, 0)) -> tuple[Image.Image, Image.Image]:
    """
    Outpainting: expand the canvas in given directions and return
    (expanded_image, mask) where white mask marks newly added regions.
    """
    w, h = img.size
    nw, nh = w + left + right, h + top + bottom
    canvas = Image.new("RGB", (nw, nh), fill)
    canvas.paste(img, (left, top))
    mask = Image.new("L", (nw, nh), 0)
    # Mark the original region as known (black), added region as to-generate (white)
    mask.paste(Image.new("L", (w, h), 255), (left, top))
    # Invert so white = area to fill
    mask = Image.eval(mask, lambda p: 255 - p)
    return canvas, mask


def save_image(img: Image.Image, directory: Path, prefix: str = "img") -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    from datetime import datetime
    ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    path = directory / f"{prefix}_{ts}.png"
    img.save(path)
    return path
