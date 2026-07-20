"""
services/outpaint_service.py

Outpainting: expand the image in left/right/top/bottom directions by
compositing onto a larger canvas and inpainting the new region (white mask).
"""
from __future__ import annotations

import time

import numpy as np
import PIL.Image as Image

from core.config import settings
from core.logging import get_logger
from schemas.common import OutpaintRequest
from services.model_manager import model_manager
from utils.image import base64_to_pil, expand_canvas

logger = get_logger("outpaint")


def outpaint(req: OutpaintRequest) -> dict:
    t0 = time.time()
    image = base64_to_pil(req.image)
    canvas, mask = expand_canvas(
        image, left=req.left, right=req.right, top=req.top, bottom=req.bottom)

    mdef = model_manager.get_model_def(req.model_id)
    pipe = model_manager.load_pipeline(req.model_id)
    import torch
    generator = torch.Generator(device=model_manager.device).manual_seed(
        req.seed if req.seed >= 0 else int(np.random.randint(0, 2 ** 31)))

    out = pipe(
        prompt=req.prompt,
        negative_prompt=req.negative_prompt or None,
        image=canvas,
        mask_image=mask,
        strength=req.denoise_strength,
        num_inference_steps=30,
        guidance_scale=req.cfg_scale,
        generator=generator,
        output_type="pil",
    )
    images = out.images if hasattr(out, "images") else [out.image]
    return {"images": [_to_b64(im) for im in images], "seed": req.seed,
            "elapsed_sec": time.time() - t0}


def _to_b64(img: Image.Image) -> str:
    import base64, io
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
