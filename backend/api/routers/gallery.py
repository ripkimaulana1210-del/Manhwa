"""
api/routers/gallery.py

Gallery endpoints: list history and delete entries.
"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from services.gallery_service import list_entries, delete_entry

router = APIRouter(prefix="/api", tags=["gallery"])


@router.get("/gallery")
async def get_gallery():
    return list_entries()


@router.delete("/gallery/{entry_id}")
async def delete_gallery_entry(entry_id: str):
    if not delete_entry(entry_id):
        raise HTTPException(status_code=404, detail="entry not found")
    return {"ok": True}
