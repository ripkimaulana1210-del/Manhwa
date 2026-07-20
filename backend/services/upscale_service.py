"""
services/upscale_service.py

Image upscaling using ESRGAN / 4x UltraSharp / AnimeSharp via the
RealESRGAN / opencv super-resolution models.
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from core.config import settings
from core.logging import get_logger
from utils.image import load_image

logger = get_logger("upscale")

_MODELS = {
    "esrgan": "RealESRGAN_x4plus",
    "ultrasharp": "RealESRGAN_x4plus",
    "animesharp": "RealESRGAN_x4plus_anime_6B",
}

_SR = {}


def _get_sr(model_id: str):
    if model_id in _SR:
        return _SR[model_id]
    from basicsr.archs.rrdbnet_arch import RRDBNet
    from realesrgan import RealESRGANer
    if model_id == "animesharp":
        arch = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=6,
                       num_grow_ch=32, scale=4)
        model_path = settings.models_dir / "RealESRGAN_x4plus_anime_6B.pth"
    else:
        arch = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23,
                       num_grow_ch=32, scale=4)
        model_path = settings.models_dir / "RealESRGAN_x4plus.pth"
    # If weights absent, fall back to LANCZOS upscale to stay dependency-light.
    if not model_path.exists():
        _SR[model_id] = None
        return None
    upsampler = RealESRGANer(
        scale=4, model_path=str(model_path), model=arch,
        tile=0, tile_pad=10, pre_pad=0, half=False)
    _SR[model_id] = upsampler
    return upsampler


def upscale(image_bytes: bytes, upscaler: str = "ultrasharp", factor: int = 2):
    """Return upscaled PIL image. Falls back to LANCZOS if weights missing."""
    import numpy as np
    import PIL.Image as Image
    img = load_image(image_bytes)
    sr = _get_sr(upscaler)
    if sr is None:
        logger.info("RealESRGAN weights not found; using LANCZOS x%d", factor)
        return img.resize((img.width * factor, img.height * factor), Image.LANCZOS)
    output, _ = sr.enhance(np.array(img), outscale=factor)
    return Image.fromarray(output)
