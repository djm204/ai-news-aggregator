from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from daily_ai_aggregator.config import Settings
from daily_ai_aggregator.models import Article, SourceCategory, make_article_id
from daily_ai_aggregator.routes import articles
from daily_ai_aggregator.services.aggregator import Aggregator
from daily_ai_aggregator.services.cache import ArticleCache


def _make_article(
    title: str = "Test Article",
    url: str = "https://example.com",
    source: str = "Test Source",
    is_paywalled: bool = False,
    category: SourceCategory = SourceCategory.NEWS,
) -> Article:
    return Article(
        id=make_article_id(url),
        title=title,
        url=url,
        source=source,
        source_category=category,
        is_paywalled=is_paywalled,
        published_at=datetime(2026, 3, 25, tzinfo=UTC),
        summary="Test summary for the article.",
    )


@pytest.fixture
def app_with_data():
    """Create a FastAPI test app with pre-populated cache data."""
    from fastapi import FastAPI

    cache = ArticleCache(ttl_seconds=300.0)
    # Synchronously populate cache
    import asyncio

    asyncio.get_event_loop().run_until_complete(
        cache.update("source1", [
            _make_article("Free Article", "https://free.com", "Free Source"),
            _make_article("Paid Article", "https://paid.com", "Paid Source", is_paywalled=True),
        ])
    )
    asyncio.get_event_loop().run_until_complete(
        cache.update("source2", [
            _make_article("Research Paper", "https://arxiv.com", "ArXiv", category=SourceCategory.RESEARCH),
        ])
    )

    aggregator = Aggregator(sources=[], cache=cache)

    app = FastAPI()
    articles.get_aggregator = lambda: aggregator  # type: ignore[assignment]
    app.include_router(articles.router)

    from daily_ai_aggregator.routes import health

    app.include_router(health.router)

    return TestClient(app)


class TestHealthRoute:
    def test_health(self, app_with_data: TestClient) -> None:
        response = app_with_data.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"


class TestArticlesRoute:
    def test_returns_articles(self, app_with_data: TestClient) -> None:
        response = app_with_data.get("/api/articles")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert len(data["articles"]) == 3
        assert "sources" in data

    def test_free_first_ordering(self, app_with_data: TestClient) -> None:
        response = app_with_data.get("/api/articles")
        data = response.json()
        paid_indices = [i for i, a in enumerate(data["articles"]) if a["is_paywalled"]]
        free_indices = [i for i, a in enumerate(data["articles"]) if not a["is_paywalled"]]
        if paid_indices and free_indices:
            assert max(free_indices) < min(paid_indices)

    def test_filter_by_query(self, app_with_data: TestClient) -> None:
        response = app_with_data.get("/api/articles?q=Research")
        data = response.json()
        assert data["total"] == 1
        assert data["articles"][0]["title"] == "Research Paper"

    def test_filter_by_category(self, app_with_data: TestClient) -> None:
        response = app_with_data.get("/api/articles?category=research")
        data = response.json()
        assert data["total"] == 1

    def test_pagination(self, app_with_data: TestClient) -> None:
        response = app_with_data.get("/api/articles?limit=1&offset=0")
        data = response.json()
        assert len(data["articles"]) == 1
        assert data["total"] == 3

    def test_article_response_shape(self, app_with_data: TestClient) -> None:
        response = app_with_data.get("/api/articles?limit=1")
        data = response.json()
        article = data["articles"][0]
        assert "id" in article
        assert "title" in article
        assert "url" in article
        assert "source" in article
        assert "source_category" in article
        assert "is_paywalled" in article
        assert "published_at" in article
        assert "summary" in article


class TestSourcesRoute:
    def test_returns_sources(self, app_with_data: TestClient) -> None:
        response = app_with_data.get("/api/sources")
        assert response.status_code == 200
        # Empty list because aggregator has no source adapters in test
        data = response.json()
        assert isinstance(data, list)
