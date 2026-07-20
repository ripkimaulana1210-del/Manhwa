"""
api/routers/generation.py

REST endpoints for image-to-image and text-to-image generation, plus
realtime progress via the task queue (WebSocket in ws.py).
"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from core.queue import TaskStatus, task_queue
from schemas.generation import GenerationRequest, GenerationResult
from services import generation_service, external_engine
from services.gallery_service import add_entry
from core.config import settings

router = APIRouter(prefix="/api", tags=["generation"])


def _run_generation(req: GenerationRequest):
    async def factory(report):
        if settings.engine_backend == "diffusers":
            result = await generation_service.generate(req, report)
        else:
            result = external_engine.generate_external(req, report)
        # Persist first image to gallery
        if result["images"]:
            add_entry(req.prompt, req.negative_prompt, req.model_id,
                      result["seed"], req.width, req.height, result["images"][0])
        return result
    return factory


@router.post("/image2image", response_model=dict)
async def image2image(req: GenerationRequest):
    """Queue an image-to-image job and return its task id for progress polling."""
    if not req.init_image:
        raise HTTPException(status_code=400, detail="init_image is required for image2image")
    task = task_queue.submit("image2image", _run_generation(req), meta=req.model_dump())
    return {"task_id": task.id, "status": task.status.value}


@router.post("/txt2image", response_model=dict)
async def txt2image(req: GenerationRequest):
    """Queue a text-to-image job."""
    req.init_image = None
    task = task_queue.submit("txt2image", _run_generation(req), meta=req.model_dump())
    return {"task_id": task.id, "status": task.status.value}


@router.get("/task/{task_id}")
async def task_status(task_id: str):
    task = task_queue.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="task not found")
    payload = {
        "id": task.id, "type": task.type, "status": task.status.value,
        "progress": task.progress, "message": task.message, "error": task.error,
    }
    if task.status == TaskStatus.COMPLETED and task.result:
        payload["result"] = {
            "images": task.result["images"],
            "seed": task.result["seed"],
            "elapsed_sec": task.result["elapsed_sec"],
        }
    return payload
