"""
api/routers/controlnet.py

ControlNet endpoints: list preprocessors and run a preprocessor on an image
to preview the conditioning map.
"""
from __future__ import annotations

from fastapi import APIRouter, UploadFile, File, Form, HTTPException

from core.config import settings
from schemas.common import ControlNetInfo
from services.controlnet_service import preprocess
from utils.image import pil_to_base64

router = APIRouter(prefix="/api", tags=["controlnet"])


@router.get("/controlnet", response_model=list[ControlNetInfo])
async def list_controlnet():
    return [ControlNetInfo(id=c.id, name=c.name, type=c.type) for c in settings.controlnet]


@router.post("/controlnet/preview")
async def controlnet_preview(preprocessor: str = Form(...),
                             image: UploadFile = File(...)):
    data = await image.read()
    try:
        cond = preprocess(data, preprocessor)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"preprocessor": preprocessor, "preview": pil_to_base64(cond)}
