"""
core/queue.py

A simple in-memory task queue with realtime progress events delivered over
WebSockets. Tasks are submitted with a payload and a generator/callable that
reports progress via a callback. Consumers (WebSocket clients) subscribe to
task progress by task id.
"""
from __future__ import annotations

import asyncio
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Awaitable, Callable, Optional

from core.logging import get_logger

logger = get_logger("queue")


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELED = "canceled"


@dataclass
class Task:
    id: str
    type: str
    status: TaskStatus = TaskStatus.PENDING
    progress: float = 0.0          # 0..1
    message: str = ""
    result: Any = None
    error: Optional[str] = None
    meta: dict[str, Any] = field(default_factory=dict)


ProgressCallback = Callable[[float, str], Awaitable[None]]


class TaskQueue:
    """Single-worker async queue (extensible to multi-worker)."""

    def __init__(self, max_concurrency: int = 1) -> None:
        self._tasks: dict[str, Task] = {}
        self._subscribers: dict[str, set[asyncio.Queue]] = {}
        self._sem = asyncio.Semaphore(max_concurrency)
        self._loop = asyncio.get_event_loop()

    def submit(self, type_: str, coro_factory: Callable[[ProgressCallback], Awaitable[Any]],
               meta: dict | None = None) -> Task:
        """Register a task and schedule it. coro_factory receives a progress callback."""
        task = Task(id=str(uuid.uuid4()), type=type_, meta=meta or {})
        self._tasks[task.id] = task

        async def _run() -> None:
            async with self._sem:
                task.status = TaskStatus.RUNNING
                await self._broadcast(task)

                async def report(progress: float, message: str = "") -> None:
                    task.progress = max(0.0, min(1.0, progress))
                    task.message = message
                    await self._broadcast(task)

                try:
                    task.result = await coro_factory(report)
                    task.status = TaskStatus.COMPLETED
                    task.progress = 1.0
                except asyncio.CancelledError:
                    task.status = TaskStatus.CANCELED
                except Exception as e:  # noqa: BLE001
                    logger.exception("Task %s failed", task.id)
                    task.status = TaskStatus.FAILED
                    task.error = str(e)
                await self._broadcast(task)

        asyncio.create_task(_run())
        return task

    def get(self, task_id: str) -> Optional[Task]:
        return self._tasks.get(task_id)

    def list(self) -> list[Task]:
        return list(self._tasks.values())

    def subscribe(self, task_id: str) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue()
        self._subscribers.setdefault(task_id, set()).add(q)
        return q

    def unsubscribe(self, task_id: str, q: asyncio.Queue) -> None:
        subs = self._subscribers.get(task_id)
        if subs and q in subs:
            subs.discard(q)
            if not subs:
                self._subscribers.pop(task_id, None)

    async def _broadcast(self, task: Task) -> None:
        subs = self._subscribers.get(task.id)
        if not subs:
            return
        payload = {
            "id": task.id,
            "type": task.type,
            "status": task.status.value,
            "progress": task.progress,
            "message": task.message,
            "error": task.error,
        }
        for q in list(subs):
            await q.put(payload)


# Singleton queue
task_queue: TaskQueue = TaskQueue()
