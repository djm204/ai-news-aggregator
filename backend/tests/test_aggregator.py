from __future__ import annotations

from datetime import UTC, datetime

import httpx
import pytest

from daily_ai_aggregator.models import Article, SourceCategory
from daily_ai_aggregator.services.aggregator import Aggregator, _deduplicate, _sort_free_first
from daily_ai_aggregator.services.cache import ArticleCache


def _article(
    title: str = "Test",
    url: str = "https://example.com",
    source: str = "Source",
    is_paywalled: bool = False,
    published_at: datetime | None = None,
    score: int | None = None,
) -> Article:
    from daily_ai_aggregator.models import make_article_id

    return Article(
        id=make_article_id(url),
        title=title,
        url=url,
        source=source,
        source_category=SourceCategory.NEWS,
        is_paywalled=is_paywalled,
        published_at=published_at or datetime(2026, 3, 25, tzinfo=UTC),
        summary="Summary",
        score=score,
    )


class TestDeduplicate:
    def test_no_duplicates(self) -> None:
        articles = [_article(url="https://a.com"), _article(url="https://b.com")]
        result = _deduplicate(articles)
        assert len(result) == 2

    def test_removes_duplicates(self) -> None:
        articles = [
            _article(title="First", url="https://a.com"),
            _article(title="Duplicate", url="https://a.com"),
        ]
        result = _deduplicate(articles)
        assert len(result) == 1

    def test_keeps_higher_score(self) -> None:
        articles = [
            _article(url="https://a.com", score=10),
            _article(url="https://a.com", score=50),
        ]
        result = _deduplicate(articles)
        assert len(result) == 1
        assert result[0].score == 50


class TestSortFreeFirst:
    def test_free_before_paid(self) -> None:
        paid = _article(title="Paid", is_paywalled=True)
        free = _article(title="Free", is_paywalled=False)
        result = _sort_free_first([paid, free])
        assert result[0].title == "Free"
        assert result[1].title == "Paid"

    def test_newest_first_within_group(self) -> None:
        old = _article(
            title="Old",
            url="https://old.com",
            published_at=datetime(2026, 3, 20, tzinfo=UTC),
        )
        new = _article(
            title="New",
            url="https://new.com",
            published_at=datetime(2026, 3, 25, tzinfo=UTC),
        )
        result = _sort_free_first([old, new])
        assert result[0].title == "New"

    def test_free_newer_before_paid_older(self) -> None:
        paid_new = _article(
            title="Paid New",
            url="https://paid.com",
            is_paywalled=True,
            published_at=datetime(2026, 3, 25, tzinfo=UTC),
        )
        free_old = _article(
            title="Free Old",
            url="https://free.com",
            is_paywalled=False,
            published_at=datetime(2026, 3, 20, tzinfo=UTC),
        )
        result = _sort_free_first([paid_new, free_old])
        assert result[0].title == "Free Old"


class TestAggregatorGetArticles:
    @pytest.fixture
    async def aggregator(self) -> Aggregator:
        cache = ArticleCache(ttl_seconds=300.0)
        await cache.update("source1", [
            _article(title="Free A", url="https://a.com", is_paywalled=False),
            _article(title="Paid B", url="https://b.com", is_paywalled=True),
        ])
        await cache.update("source2", [
            _article(title="Free C", url="https://c.com", source="Other"),
        ])
        return Aggregator(sources=[], cache=cache)

    async def test_returns_all(self, aggregator: Aggregator) -> None:
        articles, total = aggregator.get_articles()
        assert total == 3

    async def test_filter_by_source(self, aggregator: Aggregator) -> None:
        articles, total = aggregator.get_articles(source="Other")
        assert total == 1
        assert articles[0].title == "Free C"

    async def test_filter_by_query(self, aggregator: Aggregator) -> None:
        articles, total = aggregator.get_articles(query="Paid")
        assert total == 1

    async def test_pagination(self, aggregator: Aggregator) -> None:
        articles, total = aggregator.get_articles(limit=1, offset=0)
        assert len(articles) == 1
        assert total == 3

    async def test_free_first_ordering(self, aggregator: Aggregator) -> None:
        articles, _ = aggregator.get_articles()
        # Find the paid article - it should be last
        paid_indices = [i for i, a in enumerate(articles) if a.is_paywalled]
        free_indices = [i for i, a in enumerate(articles) if not a.is_paywalled]
        assert max(free_indices) < min(paid_indices)
