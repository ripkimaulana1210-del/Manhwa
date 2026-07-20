"""
schemas/common.py

Shared request/response models for models, controlnet, lora, upscale,
inpaint, settings.
"""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class ModelInfo(BaseModel):
    id: str
    name: str
    type: str
    repo: str
    default: bool = False
    supports_controlnet: bool = True
    supports_ipadapter: bool = True


class ControlNetInfo(BaseModel):
    id: str
    name: str
    type: str


class IPAdapterInfo(BaseModel):
    id: str
    name: str
    type: str


class UpscalerInfo(BaseModel):
    id: str
    name: str
    scale: int


class LoRAInfo(BaseModel):
    name: str
    size_mb: float = 0.0
    enabled: bool = False
    weight: float = 0.8


class UpscaleRequest(BaseModel):
    image: str                                   # base64 or path
    upscaler: str = "ultrasharp"
    factor: int = 2


class InpaintRequest(BaseModel):
    image: str                                   # base64
    mask: str                                    # base64 (white = inpaint)
    prompt: str
    negative_prompt: str = ""
    model_id: str = "flux-dev"
    denoise_strength: float = 0.75
    cfg_scale: float = 7.0
    steps: int = 30
    seed: int = -1
    loras: list[dict] = Field(default_factory=list)


class OutpaintRequest(BaseModel):
    image: str
    left: int = 0
    right: int = 0
    top: int = 0
    bottom: int = 0
    prompt: str
    negative_prompt: str = ""
    model_id: str = "flux-dev"
    denoise_strength: float = 0.7
    seed: int = -1


class SettingsResponse(BaseModel):
    theme: str
    language: str
    engine_backend: str
    device: str
    low_vram_mode: bool
    auto_detect_gpu: bool
    fp16: bool
    xformers: bool


class GalleryEntry(BaseModel):
    id: str
    prompt: str
    negative_prompt: str
    model_id: str
    seed: int
    width: int
    height: int
    created_at: str
    image_path: str
    thumb: Optional[str] = None
