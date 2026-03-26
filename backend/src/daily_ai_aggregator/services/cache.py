from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field

from daily_ai_aggregator.models import Article


@dataclass
class CacheEntry:
    articles: list[Article]
    fetched_at: float


class ArticleCache:
    def __init__(self, ttl_seconds: float = 300.0) -> None:
        self._store: dict[str, CacheEntry] = {}
        self._ttl = ttl_seconds
        self._lock = asyncio.Lock()
        self._last_updated: float = 0.0

    @property
    def last_updated(self) -> float:
        return self._last_updated

    def is_stale(self) -> bool:
        if not self._store:
            return True
        now = time.monotonic()
        return any(now - entry.fetched_at > self._ttl for entry in self._store.values())

    def get_all(self) -> list[Article]:
        articles: list[Article] = []
        for entry in self._store.values():
            articles.extend(entry.articles)
        return articles

    async def update(self, source_name: str, articles: list[Article]) -> None:
        async with self._lock:
            self._store[source_name] = CacheEntry(
                articles=articles,
                fetched_at=time.monotonic(),
            )
            self._last_updated = time.time()

    def clear(self) -> None:
        self._store.clear()
        self._last_updated = 0.0
