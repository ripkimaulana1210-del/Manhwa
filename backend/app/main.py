"""
app/main.py

FastAPI application entrypoint. Configures CORS, mounts all routers, and
exposes static outputs/uploads for preview/serving.
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from core.config import settings
from core.logging import get_logger

from api.routers import (generation, models, controlnet, ip_adapter, lora,
                         upscale, inpaint, gallery, settings as settings_router, ws)

logger = get_logger("main")

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Local AI Image-to-Image manhwa/anime generator",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
for module in (generation, models, controlnet, ip_adapter, lora, upscale,
               inpaint, gallery, settings_router, ws):
    if hasattr(module, "router"):
        app.include_router(module.router)

# Static file serving for generated + uploaded assets
app.mount("/outputs", StaticFiles(directory=str(settings.outputs_dir)), name="outputs")
app.mount("/uploads", StaticFiles(directory=str(settings.uploads_dir)), name="uploads")


@app.get("/")
async def root():
    return {"name": settings.app_name, "version": settings.app_version,
            "engine": settings.engine_backend, "docs": "/docs"}


@app.get("/health")
async def health():
    return {"status": "ok"}
