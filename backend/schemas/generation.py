"""
schemas/generation.py

Pydantic request/response models for generation endpoints.
"""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class ControlNetUnit(BaseModel):
    preprocessor: str                       # openpose | canny | depth ...
    enabled: bool = True
    weight: float = 1.0
    # optional explicit conditioning image (base64 or upload path)
    image: Optional[str] = None


class IPAdapterUnit(BaseModel):
    preset: str                             # faceid | faceplus | style
    enabled: bool = True
    weight: float = 0.8
    image: Optional[str] = None             # reference image (base64 or path)


class LoRAUnit(BaseModel):
    name: str
    enabled: bool = True
    weight: float = 0.8


class GenerationRequest(BaseModel):
    prompt: str
    negative_prompt: str = ""
    model_id: str = "flux-dev"
    denoise_strength: float = 0.65
    cfg_scale: float = 7.0
    steps: int = 30
    seed: int = -1
    width: int = 1024
    height: int = 1024
    sampler: str = "dpmpp_2m"
    batch_size: int = 1
    controlnets: list[ControlNetUnit] = Field(default_factory=list)
    ip_adapters: list[IPAdapterUnit] = Field(default_factory=list)
    loras: list[LoRAUnit] = Field(default_factory=list)
    # image-to-image input (base64 or upload path)
    init_image: Optional[str] = None
    face_restore: bool = False
    character_consistency: bool = False
    style_consistency: bool = False


class GenerationResult(BaseModel):
    task_id: str
    images: list[str]                       # base64 PNG data URIs
    seed: int
    model_id: str
    width: int
    height: int
    elapsed_sec: float


class TaskStatusResponse(BaseModel):
    id: str
    type: str
    status: str
    progress: float
    message: str
    error: Optional[str] = None
