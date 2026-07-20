"""
services/controlnet_service.py

Handles ControlNet auxiliary preprocessors and building ControlNet models
for SDXL-family pipelines. Flux uses its own control mechanism (omitted here,
handled by IP-Adapter / redux where available).
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from core.config import settings
from core.logging import get_logger
from utils.image import load_image, pil_to_bytes

logger = get_logger("controlnet")

_PREPROC = {}


def _get_preprocessor(kind: str):
    """Lazily load a controlnet-aux preprocessor by kind."""
    if kind in _PREPROC:
        return _PREPROC[kind]
    from controlnet_aux import (
        OpenposeDetector, CannyDetector, DepthEstimator,
        LineartDetector, ScribbleDetector, NormalBaeDetector,
    )
    mapping = {
        "openpose": OpenposeDetector.from_pretrained,
        "canny": CannyDetector,
        "depth": DepthEstimator.from_pretrained,
        "lineart": LineartDetector.from_pretrained,
        "softedge": ScribbleDetector.from_pretrained,
        "scribble": ScribbleDetector.from_pretrained,
        "normalmap": NormalBaeDetector.from_pretrained,
    }
    factory = mapping.get(kind)
    if factory is None:
        raise ValueError(f"Unsupported preprocessor: {kind}")
    proc = factory() if callable(factory) and not hasattr(factory, "from_pretrained") else factory("lllyasviel/Annotators")
    _PREPROC[kind] = proc
    return proc


def preprocess(image_bytes: bytes, kind: str, low_threshold: int = 100,
               high_threshold: int = 200):
    """Return a conditioning image (PIL) from the input image + preprocessor."""
    img = load_image(image_bytes)
    proc = _get_preprocessor(kind)
    if kind == "canny":
        out = proc(img, low_threshold=low_threshold, high_threshold=high_threshold)
    else:
        out = proc(img)
    return out


def build_controlnet_units(model_type: str, units: list[dict], init_image_bytes: bytes):
    """
    Preprocess each enabled ControlNet unit and return a list of
    (conditioning_image, weight) tuples ready for the pipeline call.
    Returns empty list for model types that do not support ControlNet.
    """
    if model_type == "flux":
        logger.info("ControlNet not natively supported for flux via diffusers; skipping")
        return []
    results = []
    for u in units:
        if not u.get("enabled", True):
            continue
        img = preprocess(init_image_bytes, u["preprocessor"])
        results.append({
            "image": img,
            "weight": float(u.get("weight", 1.0)),
            "preprocessor": u["preprocessor"],
        })
    return results
