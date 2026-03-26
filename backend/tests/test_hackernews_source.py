from __future__ import annotations

from daily_ai_aggregator.models import SourceCategory
from daily_ai_aggregator.sources.hackernews import _parse_hn_item


class TestParseHNItem:
    def test_parses_ai_story(self) -> None:
        item = {
            "id": 12345,
            "title": "OpenAI Releases GPT-5",
            "url": "https://example.com/gpt5",
            "score": 342,
            "time": 1774560000,
            "descendants": 128,
        }
        article = _parse_hn_item(item)
        assert article is not None
        assert article.title == "OpenAI Releases GPT-5"
        assert article.url == "https://example.com/gpt5"
        assert article.source == "Hacker News"
        assert article.source_category == SourceCategory.COMMUNITY
        assert article.score == 342
        assert article.is_paywalled is False

    def test_skips_non_ai_story(self) -> None:
        item = {
            "id": 99999,
            "title": "PostgreSQL 17 Released with New Features",
            "url": "https://example.com/pg17",
            "score": 500,
            "time": 1774560000,
            "descendants": 200,
        }
        article = _parse_hn_item(item)
        assert article is None

    def test_ask_hn_without_url(self) -> None:
        item = {
            "id": 11111,
            "title": "Ask HN: Best way to deploy LLM inference?",
            "url": "",
            "score": 50,
            "time": 1774560000,
            "descendants": 30,
        }
        article = _parse_hn_item(item)
        assert article is not None
        assert "news.ycombinator.com" in article.url

    def test_summary_includes_score_and_comments(self) -> None:
        item = {
            "id": 12345,
            "title": "Anthropic releases Claude 4",
            "url": "https://example.com/claude4",
            "score": 100,
            "time": 1774560000,
            "descendants": 50,
        }
        article = _parse_hn_item(item)
        assert article is not None
        assert "100" in article.summary
        assert "50" in article.summary

    def test_published_at_from_timestamp(self) -> None:
        item = {
            "id": 12345,
            "title": "Machine learning breakthrough",
            "url": "https://example.com/ml",
            "score": 10,
            "time": 1774560000,
            "descendants": 5,
        }
        article = _parse_hn_item(item)
        assert article is not None
        assert article.published_at is not None
