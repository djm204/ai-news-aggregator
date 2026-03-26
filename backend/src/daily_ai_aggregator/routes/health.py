from __future__ import annotations

from typing import Any

from fastapi import APIRouter

router = APIRouter()


@router.get("/api/health")
async def health() -> dict[str, Any]:
    return {"status": "ok"}
