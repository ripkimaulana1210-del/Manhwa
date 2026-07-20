"""
services/model_manager.py

Loads and caches diffusion pipelines for the configured base models.
Lazily instantiates a pipeline on first use and keeps it resident in memory
(unless CPU offload is enabled).
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from core.config import ModelDef, settings
from core.device import detect_device, resolve_dtype
from core.logging import get_logger

logger = get_logger("model_manager")


class ModelManager:
    def __init__(self) -> None:
        self._pipelines: dict[str, Any] = {}
        self._device = detect_device(settings.device)
        self._dtype = resolve_dtype(settings.use_fp16, self._device)
        # LoRA / adapter stacks applied per-model
        self._loras: dict[str, list] = {}

    @property
    def device(self) -> str:
        return self._device

    def get_model_def(self, model_id: str) -> ModelDef:
        for m in settings.models:
            if m.id == model_id:
                return m
        if settings.models:
            return settings.models[0]
        raise ValueError(f"Unknown model id: {model_id}")

    def _import_diffusers(self):
        import torch
        import diffusers
        from diffusers import (DiffusionPipeline, FluxPipeline,
                               StableDiffusionXLPipeline)
        return torch, diffusers, DiffusionPipeline, FluxPipeline, StableDiffusionXLPipeline

    def load_pipeline(self, model_id: str, task: str = "txt2img"):
        """Load (and cache) a pipeline for the given model id and task.

        `task` is "image2image" or "txt2img". Flux requires a dedicated
        Img2Img pipeline for image-to-image, while SDXL pipelines support both
        via the `image` kwarg.
        """
        cache_key = (model_id, task)
        if cache_key in self._pipelines:
            return self._pipelines[cache_key]

        mdef = self.get_model_def(model_id)
        logger.info("Loading model %s (%s) [%s] from %s", mdef.name, mdef.type, task, mdef.repo)
        (torch, diffusers, DiffusionPipeline, FluxPipeline,
         StableDiffusionXLPipeline) = self._import_diffusers()

        dtype = torch.float16 if self._dtype == "fp16" else torch.float32
        use_auth = bool(settings.hf_token)
        common = dict(
            torch_dtype=dtype,
            use_auth_token=use_auth if use_auth else None,
            cache_dir=str(settings.hf_home),
        )

        if mdef.type == "flux":
            if task == "image2image":
                pipe = diffusers.FluxImg2ImgPipeline.from_pretrained(mdef.repo, **common)
            else:
                pipe = FluxPipeline.from_pretrained(mdef.repo, **common)
        else:
            # SDXL-family pipelines (sdxl, illustrious, pony, noobai) support
            # both txt2img and img2img via the `image` kwarg.
            pipe = StableDiffusionXLPipeline.from_pretrained(mdef.repo, **common)

        self._apply_optimizations(pipe)
        pipe = pipe.to(self._device)
        self._pipelines[cache_key] = pipe
        logger.info("Model %s loaded on %s (%s)", mdef.name, self._device, self._dtype)
        return pipe

    def _apply_optimizations(self, pipe) -> None:
        import torch
        if settings.enable_attention_slicing:
            try:
                pipe.enable_attention_slicing()
            except Exception:
                pass
        if settings.use_xformers and self._device == "cuda":
            try:
                pipe.enable_xformers_memory_efficient_attention()
            except Exception:
                logger.warning("xformers unavailable; skipping")
        if settings.enable_model_cpu_offload:
            pipe.enable_model_cpu_offload()
        elif settings.enable_sequential_cpu_offload:
            pipe.enable_sequential_cpu_offload()
        # compile is optional; skipped to keep startup fast

    def unload(self, model_id: str) -> None:
        if model_id in self._pipelines:
            del self._pipelines[model_id]
            import gc, torch
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

    def list_loaded(self) -> list[str]:
        return list(self._pipelines.keys())


model_manager = ModelManager()
