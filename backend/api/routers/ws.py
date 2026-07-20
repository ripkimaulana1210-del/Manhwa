"""
api/routers/ws.py

WebSocket endpoint streaming realtime generation progress from the task queue.
Client connects to /api/ws/{task_id} and receives progress events.
"""
from __future__ import annotations

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from core.logging import get_logger
from core.queue import task_queue

logger = get_logger("ws")
router = APIRouter(tags=["ws"])


@router.websocket("/api/ws/{task_id}")
async def ws_progress(websocket: WebSocket, task_id: str):
    await websocket.accept()
    q = task_queue.subscribe(task_id)
    try:
        # Send current snapshot if already known
        task = task_queue.get(task_id)
        if task:
            await websocket.send_json({
                "id": task.id, "type": task.type, "status": task.status.value,
                "progress": task.progress, "message": task.message,
            })
        while True:
            payload = await q.get()
            await websocket.send_json(payload)
            if payload["status"] in ("completed", "failed", "canceled"):
                break
    except WebSocketDisconnect:
        pass
    finally:
        task_queue.unsubscribe(task_id, q)
