from __future__ import annotations

import json
from pathlib import Path

from daily_ai_aggregator.models import SourceCategory
from daily_ai_aggregator.sources.newsapi import _parse_newsapi_article

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def _load_newsapi_fixture() -> dict:
    return json.loads((FIXTURES_DIR / "newsapi_response.json").read_text())


class TestParseNewsAPIArticle:
    def test_parses_valid_article(self) -> None:
        data = _load_newsapi_fixture()
        item = data["articles"][0]
        article = _parse_newsapi_article(item)
        assert article is not None
        assert article.title == "AI Startup Raises $100M for Autonomous Coding"
        assert article.url == "https://techcrunch.com/2026/03/25/ai-startup-coding/"
        assert "NewsAPI" in article.source
        assert "TechCrunch" in article.source
        assert article.source_category == SourceCategory.NEWS
        assert article.is_paywalled is False
        assert article.image_url == "https://techcrunch.com/img/ai-coding.jpg"

    def test_skips_removed_article(self) -> None:
        data = _load_newsapi_fixture()
        item = data["articles"][1]
        article = _parse_newsapi_article(item)
        assert article is None

    def test_published_at_parsing(self) -> None:
        data = _load_newsapi_fixture()
        item = data["articles"][0]
        article = _parse_newsapi_article(item)
        assert article is not None
        assert article.published_at is not None
        assert article.published_at.year == 2026

    def test_summary_from_description(self) -> None:
        data = _load_newsapi_fixture()
        item = data["articles"][0]
        article = _parse_newsapi_article(item)
        assert article is not None
        assert "autonomous coding" in article.summary.lower()
