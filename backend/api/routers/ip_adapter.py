"""
api/routers/ip_adapter.py

IP-Adapter endpoints: list presets and preview the encoded reference.
"""
from __future__ import annotations

from fastapi import APIRouter
from schemas.common import IPAdapterInfo

from core.config import settings

router = APIRouter(prefix="/api", tags=["ip-adapter"])


@router.get("/ip-adapter", response_model=list[IPAdapterInfo])
async def list_ip_adapters():
    return [IPAdapterInfo(id=p.id, name=p.name, type=p.type) for p in settings.ip_adapter]
