"""
api/routers/settings.py

Settings + system info endpoints: theme, language, GPU detection,
memory optimization knobs.
"""
from __future__ import annotations

from fastapi import APIRouter

from core.config import settings
from schemas.common import SettingsResponse
from utils.system import system_info

router = APIRouter(prefix="/api", tags=["settings"])


@router.get("/settings", response_model=SettingsResponse)
async def get_settings():
    return SettingsResponse(
        theme=settings.ui.get("theme", "dark"),
        language=settings.ui.get("language", "en"),
        engine_backend=settings.engine_backend,
        device=settings.device,
        low_vram_mode=settings.system.get("low_vram_mode", False),
        auto_detect_gpu=settings.system.get("auto_detect_gpu", True),
        fp16=settings.use_fp16,
        xformers=settings.use_xformers,
    )


@router.get("/system/info")
async def get_system_info():
    return system_info()
