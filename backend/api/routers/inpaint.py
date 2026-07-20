"""
api/routers/inpaint.py

Inpainting and outpainting endpoints (brush/eraser mask, expand canvas).
"""
from __future__ import annotations

from fastapi import APIRouter
from schemas.common import InpaintRequest, OutpaintRequest

from services.inpaint_service import inpaint
from services.outpaint_service import outpaint

router = APIRouter(prefix="/api", tags=["inpaint"])


@router.post("/inpaint")
async def do_inpaint(req: InpaintRequest):
    return inpaint(req)


@router.post("/outpaint")
async def do_outpaint(req: OutpaintRequest):
    return outpaint(req)
