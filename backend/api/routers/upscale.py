"""
api/routers/upscale.py

Upscaling endpoint (ESRGAN / UltraSharp / AnimeSharp).
"""
from __future__ import annotations

import base64
import io

from fastapi import APIRouter, UploadFile, File, Form
from PIL import Image

from schemas.common import UpscalerInfo
from core.config import settings
from services.upscale_service import upscale
from utils.image import pil_to_base64

router = APIRouter(prefix="/api", tags=["upscale"])


@router.get("/upscale/models", response_model=list[UpscalerInfo])
async def list_upscalers():
    return [UpscalerInfo(id=u.id, name=u.name, scale=u.scale) for u in settings.upscalers]


@router.post("/upscale")
async def upscale_image(upscaler: str = Form("ultrasharp"),
                        factor: int = Form(2),
                        image: UploadFile = File(...)):
    data = await image.read()
    out = upscale(data, upscaler, factor)
    return {"upscaler": upscaler, "factor": factor,
            "image": pil_to_base64(out), "width": out.width, "height": out.height}
