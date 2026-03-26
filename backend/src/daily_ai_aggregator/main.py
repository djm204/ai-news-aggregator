from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from daily_ai_aggregator.config import Settings
from daily_ai_aggregator.feeds import RSS_FEEDS
from daily_ai_aggregator.routes import articles, health
from daily_ai_aggregator.services.aggregator import Aggregator
from daily_ai_aggregator.services.cache import ArticleCache
from daily_ai_aggregator.sources.rss import RSSSource


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings: Settings = app.state.settings
    logging.basicConfig(level=settings.log_level)

    cache = ArticleCache(ttl_seconds=settings.cache_ttl_seconds)

    sources = [RSSSource(feed) for feed in RSS_FEEDS]

    aggregator = Aggregator(
        sources=sources,
        cache=cache,
        timeout_seconds=settings.fetch_timeout_seconds,
        max_concurrent=settings.max_concurrent_fetches,
    )

    # Wire up dependency
    articles.get_aggregator = lambda: aggregator  # type: ignore[assignment]
    app.state.aggregator = aggregator
    app.state.cache = cache

    async with httpx.AsyncClient(
        follow_redirects=True,
        timeout=httpx.Timeout(settings.fetch_timeout_seconds),
        headers={"User-Agent": "DailyAIAggregator/0.1 (news aggregator)"},
    ) as client:
        app.state.http_client = client
        # Initial fetch
        await aggregator.refresh(client)
        yield


def create_app(settings: Settings | None = None) -> FastAPI:
    if settings is None:
        settings = Settings()

    app = FastAPI(
        title="Daily AI Aggregator",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.state.settings = settings

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["GET"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(articles.router)

    if settings.static_files_dir:
        app.mount("/", StaticFiles(directory=settings.static_files_dir, html=True), name="static")

    return app


app = create_app()
