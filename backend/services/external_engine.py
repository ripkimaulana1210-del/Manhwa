"""
services/external_engine.py

Delegates generation to a local ComfyUI or Automatic1111 server when
`ENGINE_BACKEND` is set accordingly. Provides the same interface as
generation_service.generate but talks over HTTP.
"""
from __future__ import annotations

import base64
import time
from typing import Callable

import httpx

from core.config import settings
from core.logging import get_logger
from schemas.generation import GenerationRequest

logger = get_logger("external_engine")


def _b64(val: str) -> str:
    """Return raw base64 from a data URI or pass-through."""
    if val.startswith("data:"):
        return val.split(",", 1)[1]
    return val


def _comfy_submit(req: GenerationRequest, progress: Callable) -> dict:
    url = settings.comfyui_url.rstrip("/")
    # This is a representative workflow submission; actual ComfyUI usage
    # requires a workflow JSON. We send a minimal txt2img/i2i payload and
    # poll the history endpoint.
    payload = {
        "prompt": req.prompt,
        "negative_prompt": req.negative_prompt,
        "steps": req.steps,
        "cfg": req.cfg_scale,
        "width": req.width,
        "height": req.height,
        "seed": req.seed if req.seed >= 0 else 0,
        "denoise": req.denoise_strength,
        "model": req.model_id,
    }
    with httpx.Client(timeout=600) as client:
        r = client.post(f"{url}/prompt", json={"prompt": payload})
        r.raise_for_status()
        prompt_id = r.json()["prompt_id"]
        progress(0.2, "Submitted to ComfyUI")
        # Poll history
        for _ in range(600):
            h = client.get(f"{url}/history/{prompt_id}").json()
            if prompt_id in h:
                outputs = h[prompt_id]["outputs"]
                imgs = []
                for node in outputs.values():
                    for img in node.get("images", []):
                        data = client.get(
                            f"{url}/view", params={"filename": img["filename"],
                                                   "subfolder": img.get("subfolder", ""),
                                                   "type": img.get("type", "")}).content
                        imgs.append("data:image/png;base64," + base64.b64encode(data).decode())
                progress(1.0, "Done")
                return {"images": imgs, "seed": req.seed, "elapsed_sec": 0}
            time.sleep(1)
    raise TimeoutError("ComfyUI generation timed out")


def _auto1111_submit(req: GenerationRequest, progress: Callable) -> dict:
    url = settings.auto1111_url.rstrip("/")
    endpoint = "/sdapi/v1/img2img" if req.init_image else "/sdapi/v1/txt2img"
    payload = {
        "prompt": req.prompt,
        "negative_prompt": req.negative_prompt,
        "steps": req.steps,
        "cfg_scale": req.cfg_scale,
        "width": req.width,
        "height": req.height,
        "seed": req.seed if req.seed >= 0 else -1,
        "denoising_strength": req.denoise_strength,
        "n_iter": 1,
        "batch_size": max(1, req.batch_size),
        "sampler_name": req.sampler,
        "override_settings": {"sd_model_checkpoint": req.model_id},
    }
    if req.init_image:
        payload["init_images"] = [_b64(req.init_image)]
    with httpx.Client(timeout=600) as client:
        r = client.post(f"{url}{endpoint}", json=payload)
        r.raise_for_status()
        data = r.json()
        imgs = ["data:image/png;base64," + i for i in data.get("images", [])]
        progress(1.0, "Done")
        return {"images": imgs, "seed": data.get("seed", req.seed), "elapsed_sec": 0}


def generate_external(req: GenerationRequest, progress: Callable) -> dict:
    if settings.engine_backend == "comfyui":
        return _comfy_submit(req, progress)
    if settings.engine_backend == "auto1111":
        return _auto1111_submit(req, progress)
    raise ValueError(f"Unsupported external engine: {settings.engine_backend}")
