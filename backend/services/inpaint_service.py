"""
services/inpaint_service.py

Inpainting: fill selected masked areas only. Supports SDXL inpainting
pipelines and Flux fill where available, with brush/eraser masks supplied
from the frontend (white = area to regenerate).
"""
from __future__ import annotations

import time

import numpy as np
import PIL.Image as Image

from core.config import settings
from core.logging import get_logger
from schemas.common import InpaintRequest
from services.model_manager import model_manager
from utils.image import base64_to_pil, load_image, resize_image

logger = get_logger("inpaint")


def inpaint(req: InpaintRequest) -> dict:
    t0 = time.time()
    image = base64_to_pil(req.image)
    mask = base64_to_pil(req.mask).convert("L")
    image = resize_image(image, image.width, image.height)
    mask = mask.resize(image.size, Image.NEAREST)

    mdef = model_manager.get_model_def(req.model_id)
    pipe = model_manager.load_pipeline(req.model_id)

    import torch
    generator = torch.Generator(device=model_manager.device).manual_seed(
        req.seed if req.seed >= 0 else int(np.random.randint(0, 2 ** 31)))

    if mdef.type == "flux":
        # Flux fill / inpainting variant
        out = pipe(
            prompt=req.prompt,
            negative_prompt=req.negative_prompt or None,
            image=image,
            mask_image=mask,
            strength=req.denoise_strength,
            num_inference_steps=req.steps,
            guidance_scale=req.cfg_scale,
            generator=generator,
            output_type="pil",
        )
    else:
        # Prefer a dedicated inpaint pipeline if available; otherwise use the
        # standard pipeline which supports image+mask_image for SDXL inpaint
        # checkpoints.
        out = pipe(
            prompt=req.prompt,
            negative_prompt=req.negative_prompt or None,
            image=image,
            mask_image=mask,
            strength=req.denoise_strength,
            num_inference_steps=req.steps,
            guidance_scale=req.cfg_scale,
            generator=generator,
            output_type="pil",
        )

    images = out.images if hasattr(out, "images") else [out.image]
    return {"images": ["data:image/png;base64," + _to_b64(im) for im in images],
            "seed": req.seed, "elapsed_sec": time.time() - t0}


def _to_b64(img: Image.Image) -> str:
    import base64, io
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()
