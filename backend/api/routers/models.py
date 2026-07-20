"""
api/routers/models.py

Model registry endpoints: list available models and their capabilities.
"""
from __future__ import annotations

from core.config import settings
from fastapi import APIRouter
from schemas.common import ModelInfo

router = APIRouter(prefix="/api", tags=["models"])


@router.get("/models", response_model=list[ModelInfo])
async def list_models():
    return [
        ModelInfo(
            id=m.id, name=m.name, type=m.type, repo=m.repo, default=m.default,
            supports_controlnet=m.supports_controlnet,
            supports_ipadapter=m.supports_ipadapter,
        )
        for m in settings.models
    ]


@router.get("/models/active")
async def active_model():
    for m in settings.models:
        if m.default:
            return {"id": m.id, "name": m.name}
    return {"id": settings.models[0].id} if settings.models else {}
