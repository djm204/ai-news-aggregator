from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated, Any

import httpx
from fastapi import APIRouter, Depends, Query

from daily_ai_aggregator.models import ArticleResponse, ArticlesResponse
from daily_ai_aggregator.services.aggregator import Aggregator

router = APIRouter()


def get_aggregator() -> Aggregator:
    raise RuntimeError("Aggregator dependency not configured — use app.dependency_overrides")


def get_http_client() -> httpx.AsyncClient:
    raise RuntimeError("HTTP client dependency not configured — use app.dependency_overrides")


@router.get("/api/articles")
async def list_articles(
    aggregator: Annotated[Aggregator, Depends(get_aggregator)],
    source: str | None = None,
    category: str | None = None,
    q: str | None = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> ArticlesResponse:
    articles, total = aggregator.get_articles(
        source=source, category=category, query=q, limit=limit, offset=offset
    )
    all_sources = [s["name"] for s in aggregator.get_sources()]
    last_updated = aggregator._cache.last_updated
    return ArticlesResponse(
        articles=[ArticleResponse.model_validate(a, from_attributes=True) for a in articles],
        total=total,
        sources=[str(s) for s in all_sources],
        last_updated=datetime.fromtimestamp(last_updated, tz=UTC) if last_updated else None,
    )


@router.post("/api/refresh")
async def refresh_articles(
    aggregator: Annotated[Aggregator, Depends(get_aggregator)],
    client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
) -> dict[str, Any]:
    await aggregator.refresh(client)
    return {"status": "ok", "articles": len(aggregator._cache.get_all())}


@router.get("/api/sources")
async def list_sources(
    aggregator: Annotated[Aggregator, Depends(get_aggregator)],
) -> list[dict[str, str | bool]]:
    return aggregator.get_sources()
