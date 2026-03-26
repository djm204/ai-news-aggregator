from __future__ import annotations

from datetime import UTC, datetime

from daily_ai_aggregator.models import (
    Article,
    ArticleResponse,
    SourceCategory,
    make_article_id,
)


class TestMakeArticleId:
    def test_deterministic(self) -> None:
        id1 = make_article_id("https://example.com/article")
        id2 = make_article_id("https://example.com/article")
        assert id1 == id2

    def test_case_insensitive(self) -> None:
        id1 = make_article_id("https://Example.com/Article")
        id2 = make_article_id("https://example.com/article")
        assert id1 == id2

    def test_strips_whitespace(self) -> None:
        id1 = make_article_id("  https://example.com/article  ")
        id2 = make_article_id("https://example.com/article")
        assert id1 == id2

    def test_different_urls_different_ids(self) -> None:
        id1 = make_article_id("https://example.com/a")
        id2 = make_article_id("https://example.com/b")
        assert id1 != id2

    def test_returns_16_char_hex(self) -> None:
        result = make_article_id("https://example.com")
        assert len(result) == 16
        assert all(c in "0123456789abcdef" for c in result)


class TestArticle:
    def test_create_frozen(self) -> None:
        article = Article(
            id="abc123",
            title="Test",
            url="https://example.com",
            source="Test Source",
            source_category=SourceCategory.NEWS,
            is_paywalled=False,
            published_at=datetime(2026, 3, 25, tzinfo=UTC),
            summary="A test article",
        )
        assert article.title == "Test"
        assert article.is_paywalled is False
        assert article.image_url is None
        assert article.score is None

    def test_paywalled_article(self) -> None:
        article = Article(
            id="abc123",
            title="Paid Article",
            url="https://example.com/paid",
            source="MIT Tech Review",
            source_category=SourceCategory.NEWS,
            is_paywalled=True,
            published_at=None,
            summary="Premium content",
        )
        assert article.is_paywalled is True


class TestArticleResponse:
    def test_from_article_dataclass(self) -> None:
        article = Article(
            id="abc123",
            title="Test",
            url="https://example.com",
            source="Test",
            source_category=SourceCategory.BLOG,
            is_paywalled=False,
            published_at=datetime(2026, 3, 25, tzinfo=UTC),
            summary="Summary",
        )
        response = ArticleResponse.model_validate(article, from_attributes=True)
        assert response.title == "Test"
        assert response.source_category == "blog"
        assert response.is_paywalled is False


class TestSourceCategory:
    def test_values(self) -> None:
        assert SourceCategory.NEWS == "news"
        assert SourceCategory.BLOG == "blog"
        assert SourceCategory.RESEARCH == "research"
        assert SourceCategory.COMMUNITY == "community"
