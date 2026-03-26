from __future__ import annotations

from datetime import UTC, datetime

import pytest

from daily_ai_aggregator.models import Article, SourceCategory
from daily_ai_aggregator.services.cache import ArticleCache


def _make_article(title: str = "Test", url: str = "https://example.com") -> Article:
    return Article(
        id=f"id-{title}",
        title=title,
        url=url,
        source="Test Source",
        source_category=SourceCategory.NEWS,
        is_paywalled=False,
        published_at=datetime(2026, 3, 25, tzinfo=UTC),
        summary="Test summary",
    )


class TestArticleCache:
    @pytest.fixture
    def cache(self) -> ArticleCache:
        return ArticleCache(ttl_seconds=300.0)

    def test_empty_cache_is_stale(self, cache: ArticleCache) -> None:
        assert cache.is_stale()

    def test_get_all_empty(self, cache: ArticleCache) -> None:
        assert cache.get_all() == []

    async def test_update_and_get(self, cache: ArticleCache) -> None:
        articles = [_make_article("A"), _make_article("B")]
        await cache.update("source1", articles)
        result = cache.get_all()
        assert len(result) == 2

    async def test_update_replaces_source(self, cache: ArticleCache) -> None:
        await cache.update("source1", [_make_article("Old")])
        await cache.update("source1", [_make_article("New")])
        result = cache.get_all()
        assert len(result) == 1
        assert result[0].title == "New"

    async def test_multiple_sources(self, cache: ArticleCache) -> None:
        await cache.update("source1", [_make_article("A")])
        await cache.update("source2", [_make_article("B")])
        result = cache.get_all()
        assert len(result) == 2

    async def test_not_stale_after_update(self, cache: ArticleCache) -> None:
        await cache.update("source1", [_make_article()])
        assert not cache.is_stale()

    async def test_last_updated_set(self, cache: ArticleCache) -> None:
        assert cache.last_updated == 0.0
        await cache.update("source1", [_make_article()])
        assert cache.last_updated > 0.0

    def test_clear(self, cache: ArticleCache) -> None:
        cache.clear()
        assert cache.get_all() == []
        assert cache.last_updated == 0.0

    async def test_stale_after_ttl(self) -> None:
        cache = ArticleCache(ttl_seconds=0.0)  # Immediately stale
        await cache.update("source1", [_make_article()])
        assert cache.is_stale()
