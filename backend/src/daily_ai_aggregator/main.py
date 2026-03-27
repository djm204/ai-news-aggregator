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
from daily_ai_aggregator.notifications.slack import KeywordWatcher, SlackNotifier
from daily_ai_aggregator.routes import articles, health
from daily_ai_aggregator.services.aggregator import Aggregator
from daily_ai_aggregator.services.cache import ArticleCache
from daily_ai_aggregator.sources.base import SourceAdapter
from daily_ai_aggregator.sources.hackernews import HackerNewsSource
from daily_ai_aggregator.sources.newsapi import NewsAPISource
from daily_ai_aggregator.sources.reddit import RedditSource
from daily_ai_aggregator.sources.rss import RSSSource

logger = logging.getLogger(__name__)


def _build_sources(settings: Settings) -> list[SourceAdapter]:
    sources: list[SourceAdapter] = []

    # RSS feeds (always enabled)
    for feed in RSS_FEEDS:
        sources.append(RSSSource(feed))

    # Hacker News (always enabled, free API)
    sources.append(HackerNewsSource())

    # Reddit (always enabled, public JSON endpoint)
    sources.append(RedditSource("MachineLearning"))
    sources.append(RedditSource("LocalLLaMA"))

    # NewsAPI (optional, requires API key)
    if settings.newsapi_key:
        sources.append(NewsAPISource(settings.newsapi_key))
        logger.info("NewsAPI source enabled")

    return sources


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings: Settings = app.state.settings
    logging.basicConfig(level=settings.log_level)

    cache = ArticleCache(ttl_seconds=settings.cache_ttl_seconds)
    sources = _build_sources(settings)

    aggregator = Aggregator(
        sources=sources,
        cache=cache,
        timeout_seconds=settings.fetch_timeout_seconds,
        max_concurrent=settings.max_concurrent_fetches,
    )

    # Wire up dependency via FastAPI's override mechanism
    app.dependency_overrides[articles.get_aggregator] = lambda: aggregator
    app.state.aggregator = aggregator
    app.state.cache = cache

    # Optional Slack notifications
    keyword_watcher = None
    if settings.slack_webhook_url and settings.slack_keywords:
        notifier = SlackNotifier(
            webhook_url=settings.slack_webhook_url,
            channel=settings.slack_channel,
        )
        keyword_watcher = KeywordWatcher(
            notifier=notifier,
            keywords=settings.slack_keywords,
        )
        logger.info(
            "Slack keyword watcher enabled for: %s",
            ", ".join(settings.slack_keywords),
        )

    async with httpx.AsyncClient(
        follow_redirects=True,
        timeout=httpx.Timeout(settings.fetch_timeout_seconds),
        headers={"User-Agent": "DailyAIAggregator/0.1 (news aggregator)"},
    ) as client:
        app.state.http_client = client
        app.dependency_overrides[articles.get_http_client] = lambda: client
        # Initial fetch
        await aggregator.refresh(client)

        # Check for keyword matches after initial fetch
        if keyword_watcher:
            all_articles = cache.get_all()
            matches = keyword_watcher.check(all_articles)
            if matches:
                await keyword_watcher.notify_matches(matches, client)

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
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(articles.router)

    if settings.static_files_dir:
        app.mount("/", StaticFiles(directory=settings.static_files_dir, html=True), name="static")

    return app


app = create_app()
