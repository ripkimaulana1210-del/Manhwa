"""
api/routers/lora.py

LoRA management: list, install (upload), enable/disable, adjust weight.
"""
from __future__ import annotations

from fastapi import APIRouter, UploadFile, File, Form

from services.lora_service import list_loras, install_lora_file, set_lora
from utils.files import save_upload

router = APIRouter(prefix="/api", tags=["lora"])


@router.get("/lora")
async def get_loras():
    return list_loras()


@router.post("/lora/install")
async def install_lora(file: UploadFile = File(...)):
    data = await file.read()
    path = save_upload(data, file.filename, subdir="loras")
    return install_lora_file(path, path.stem)


@router.post("/lora/set")
async def set_lora_state(name: str = Form(...), enabled: bool = Form(True),
                         weight: float = Form(0.8)):
    return set_lora(name, enabled, weight)
