"""
services/ip_adapter_service.py

Wraps IP-Adapter (FaceID / FacePlus / Style) for SDXL-family pipelines.
Loads the IP-Adapter model and encodes a reference image into the prompt
embedding space, scaling by weight.
"""
from __future__ import annotations

from typing import Optional

from core.config import settings
from core.logging import get_logger
from utils.image import load_image

logger = get_logger("ip_adapter")

_IPA = {}


def _get_ip_adapter(pipeline, preset: str):
    key = (id(pipeline), preset)
    if key in _IPA:
        return _IPA[key]
    from ip_adapter import IPAdapterPlus, IPAdapterFaceID, IPAdapter
    repo_map = {
        "faceid": "h94/IP-Adapter-FaceID",
        "faceplus": "h94/IP-Adapter-FaceID-Plus",
        "style": "h94/IP-Adapter",
    }
    repo = repo_map.get(preset, "h94/IP-Adapter")
    if preset == "faceid":
        adapter = IPAdapterFaceID(pipeline, settings.ipadapter_dir, repo, device=pipeline.device)
    elif preset == "faceplus":
        adapter = IPAdapterPlus(pipeline, settings.ipadapter_dir, repo, device=pipeline.device)
    else:
        adapter = IPAdapter(pipeline, settings.ipadapter_dir, repo, device=pipeline.device)
    _IPA[key] = adapter
    return adapter


def apply_ip_adapter(pipeline, preset: str, image_bytes: bytes, weight: float,
                     neg_image_bytes: Optional[bytes] = None):
    """Return (image_embeds / kwargs) to feed into generation."""
    adapter = _get_ip_adapter(pipeline, preset)
    ref = load_image(image_bytes)
    if preset in ("faceid", "faceplus"):
        embeds = adapter.get_image_embeds(ref)
        return {"faceid_embeds": embeds, "weight": weight}
    else:
        embeds = adapter.get_image_embeds(ref)
        return {"image_embeds": embeds, "weight": weight}
