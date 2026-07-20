"""
services/generation_service.py

The core image-to-image / text-to-image generation engine. Orchestrates:
- model loading (ModelManager)
- ControlNet preprocessing + conditioning
- IP-Adapter reference injection
- LoRA loading + weighting
- optional face restore
- seed handling + batch generation
- realtime progress reporting

This works for the "diffusers" engine. ComfyUI/Auto1111 delegation lives in
external_engine.py.
"""
from __future__ import annotations

import time
from typing import Callable, Optional

import numpy as np
import PIL.Image as Image

from core.config import settings
from core.logging import get_logger
from schemas.generation import GenerationRequest
from services.model_manager import model_manager
from utils.image import load_image, resize_image, pil_to_base64

logger = get_logger("generation")

ProgressFn = Callable[[float, str], None]


def _seed_to_int(seed: int) -> int:
    if seed is None or seed < 0:
        return int(np.random.randint(0, 2 ** 31 - 1))
    return int(seed)


def _callback_factory(progress_fn: ProgressFn, total_steps: int, base: float, span: float):
    """Wrap diffusers step callback into a 0..1 progress report.

    `progress_fn` is an async coroutine; diffusers invokes this callback
    synchronously, so we schedule it on the running event loop.
    """
    import asyncio

    def cb(step: int, _timestep, _latents):
        frac = base + (step / max(1, total_steps)) * span
        try:
            loop = asyncio.get_event_loop()
            asyncio.ensure_future(progress_fn(min(1.0, frac), f"Generating step {step}/{total_steps}"))
        except RuntimeError:
            pass
    return cb


async def generate(req: GenerationRequest, progress: ProgressFn) -> dict:
    """
    Run a generation. Returns dict with `images` (list of PIL),
    `seed`, and `elapsed_sec`.
    """
    t0 = time.time()
    mdef = model_manager.get_model_def(req.model_id)

    init_image = None
    if req.init_image:
        init_image = load_image(_resolve_image_input(req.init_image))
        init_image = resize_image(init_image, req.width, req.height)

    task_kind = "image2image" if init_image is not None else "txt2img"
    pipe = model_manager.load_pipeline(req.model_id, task_kind)
    device = model_manager.device

    generator = _make_generator(req.seed, device)
    seed = _seed_to_int(req.seed)

    # LoRA (SDXL family)
    try:
        from services.lora_service import apply_loras
        apply_loras(pipe, [l.model_dump() for l in req.loras])
    except Exception as e:
        logger.warning("LoRA apply skipped: %s", e)

    # ControlNet conditioning
    control_images = []
    if init_image is not None and mdef.supports_controlnet:
        from services.controlnet_service import build_controlnet_units
        units = build_controlnet_units(
            mdef.type,
            [u.model_dump() for u in req.controlnets],
            _img_to_bytes(init_image),
        )
        control_images = [u["image"] for u in units]

    # IP-Adapter
    ip_kwargs = {}
    if init_image is not None and mdef.supports_ipadapter and req.ip_adapters:
        from services.ip_adapter_service import apply_ip_adapter
        for ip in req.ip_adapters:
            if not ip.enabled or not ip.image:
                continue
            ref = _resolve_image_input(ip.image)
            r = apply_ip_adapter(pipe, ip.preset, ref, ip.weight)
            ip_kwargs.update(r)

    await progress(0.05, "Pipeline ready")

    # Assemble call kwargs
    common = dict(
        prompt=req.prompt,
        negative_prompt=req.negative_prompt or None,
        num_inference_steps=req.steps,
        guidance_scale=req.cfg_scale,
        num_images_per_prompt=max(1, req.batch_size),
        generator=generator,
        callback_on_step_end=_callback_factory(progress, req.steps, 0.05, 0.85)
        if callable(progress) else None,
        output_type="pil",
    )

    if mdef.type == "flux":
        common.pop("negative_prompt", None)
        common.pop("guidance_scale", None)
        # Flux uses a single `height/width` and a guidance value
        common["height"] = req.height
        common["width"] = req.width
        common["guidance_scale"] = 3.5
        if init_image is not None:
            common["image"] = init_image
            common["strength"] = req.denoise_strength
        result = pipe(**common)
    else:
        if control_images:
            from diffusers import StableDiffusionXLControlNetPipeline, ControlNetModel
            # For simplicity we attach the first controlnet; multi-controlnet
            # composition can be extended here.
            cn = ControlNetModel.from_pretrained(
                "diffusers/controlnet-canny-sdxl-1.0", torch_dtype=pipe.dtype,
                cache_dir=str(settings.hf_home)).to(device)
            pipe.__class__ = StableDiffusionXLControlNetPipeline
            pipe.controlnet = cn
            common["controlnet_conditioning_scale"] = req.controlnets[0].weight
            common["image"] = control_images[0]
        if init_image is not None:
            common["image"] = init_image
            common["strength"] = req.denoise_strength
        if ip_kwargs:
            common.update(ip_kwargs)
        result = pipe(**common)

    images = result.images if hasattr(result, "images") else [result.image]

    # Optional face restore (codeface / GFPGAN when available)
    if req.face_restore:
        images = [_restore_faces(im) for im in images]

    # Convert PIL images to base64 data URIs (frontend + gallery expect strings)
    data_uris = [pil_to_base64(im) for im in images]

    elapsed = time.time() - t0
    await progress(1.0, "Done")
    return {"images": data_uris, "seed": seed, "elapsed_sec": elapsed}


def _make_generator(seed: int, device: str):
    import torch
    return torch.Generator(device=device).manual_seed(_seed_to_int(seed))


def _resolve_image_input(val: str) -> bytes:
    """Accept base64 data URI or a filesystem path; return bytes."""
    if val.startswith("data:") or _looks_like_base64(val):
        from utils.image import base64_to_pil
        return _img_to_bytes(base64_to_pil(val))
    from pathlib import Path
    p = Path(val)
    if p.exists():
        return p.read_bytes()
    raise ValueError("Image input not recognized (base64 or path expected)")


def _img_to_bytes(img: Image.Image) -> bytes:
    from utils.image import pil_to_bytes
    return pil_to_bytes(img)


def _looks_like_base64(val: str) -> bool:
    import re
    return bool(re.fullmatch(r"[A-Za-z0-9+/=]+", val[:64]))


def _restore_faces(img: Image.Image) -> Image.Image:
    try:
        from gfpgan import GFPGANer
        import cv2, numpy as np
        import tempfile, os
        restorer = GFPGANer(model_path=None, upscale=1, device=model_manager.device)
        img_np = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        _, _, restored = restorer.enhance(img_np, has_aligned=False, only_center_face=False)
        return Image.fromarray(cv2.cvtColor(restored, cv2.COLOR_BGR2RGB))
    except Exception as e:
        logger.warning("Face restore unavailable: %s", e)
        return img
