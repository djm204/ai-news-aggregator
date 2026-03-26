from __future__ import annotations

import asyncio
import logging

import httpx

from daily_ai_aggregator.models import Article
from daily_ai_aggregator.services.cache import ArticleCache
from daily_ai_aggregator.sources.base import SourceAdapter

logger = logging.getLogger(__name__)


class Aggregator:
    def __init__(
        self,
        sources: list[SourceAdapter],
        cache: ArticleCache,
        timeout_seconds: float = 15.0,
        max_concurrent: int = 10,
    ) -> None:
        self._sources = sources
        self._cache = cache
        self._timeout = timeout_seconds
        self._semaphore = asyncio.Semaphore(max_concurrent)

    async def refresh(self, client: httpx.AsyncClient) -> None:
        async with asyncio.TaskGroup() as tg:
            for source in self._sources:
                tg.create_task(self._fetch_source(source, client))

    async def _fetch_source(
        self, source: SourceAdapter, client: httpx.AsyncClient
    ) -> None:
        async with self._semaphore:
            try:
                async with asyncio.timeout(self._timeout):
                    articles = await source.fetch(client)
                    await self._cache.update(source.name, articles)
                    logger.info("Fetched %d articles from %s", len(articles), source.name)
            except TimeoutError:
                logger.warning("Timeout fetching from %s", source.name)
            except Exception:
                logger.exception("Error fetching from %s", source.name)

    def get_articles(
        self,
        source: str | None = None,
        category: str | None = None,
        query: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Article], int]:
        articles = self._cache.get_all()
        articles = _deduplicate(articles)

        if source:
            articles = [a for a in articles if a.source == source]
        if category:
            articles = [a for a in articles if a.source_category == category]
        if query:
            q = query.lower()
            articles = [
                a
                for a in articles
                if q in a.title.lower() or q in a.summary.lower()
            ]

        articles = _sort_free_first(articles)
        total = len(articles)
        return articles[offset : offset + limit], total

    def get_sources(self) -> list[dict[str, str | bool]]:
        return [
            {
                "name": s.name,
                "category": s.category,
                "is_paywalled": s.is_paywalled,
            }
            for s in self._sources
        ]


def _deduplicate(articles: list[Article]) -> list[Article]:
    seen: dict[str, Article] = {}
    for article in articles:
        existing = seen.get(article.id)
        if existing is None:
            seen[article.id] = article
        else:
            # Keep the one with higher score or more complete data
            if (article.score or 0) > (existing.score or 0):
                seen[article.id] = article
    return list(seen.values())


def _sort_free_first(articles: list[Article]) -> list[Article]:
    def sort_key(a: Article) -> tuple[int, float]:
        # Free first (0), paid second (1), then newest first (negate timestamp)
        paywall_rank = 1 if a.is_paywalled else 0
        pub_timestamp = a.published_at.timestamp() if a.published_at else 0.0
        return (paywall_rank, -pub_timestamp)

    return sorted(articles, key=sort_key)
