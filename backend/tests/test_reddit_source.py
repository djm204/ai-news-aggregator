from __future__ import annotations

import json
from pathlib import Path

from daily_ai_aggregator.models import SourceCategory
from daily_ai_aggregator.sources.reddit import _parse_reddit_post

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def _load_reddit_fixture() -> dict:
    return json.loads((FIXTURES_DIR / "reddit_response.json").read_text())


class TestParseRedditPost:
    def test_parses_link_post(self) -> None:
        data = _load_reddit_fixture()
        post = data["data"]["children"][0]["data"]
        article = _parse_reddit_post(post, "MachineLearning")
        assert article is not None
        assert article.title == "New paper: Scaling Laws for LLM Training"
        assert article.url == "https://arxiv.org/abs/2026.12345"
        assert article.source == "r/MachineLearning"
        assert article.source_category == SourceCategory.COMMUNITY
        assert article.score == 256
        assert article.is_paywalled is False

    def test_skips_stickied_post(self) -> None:
        data = _load_reddit_fixture()
        post = data["data"]["children"][1]["data"]
        article = _parse_reddit_post(post, "MachineLearning")
        assert article is None

    def test_self_post_uses_permalink(self) -> None:
        data = _load_reddit_fixture()
        post = data["data"]["children"][2]["data"]
        article = _parse_reddit_post(post, "MachineLearning")
        assert article is not None
        assert "reddit.com" in article.url

    def test_self_post_uses_selftext_as_summary(self) -> None:
        data = _load_reddit_fixture()
        post = data["data"]["children"][2]["data"]
        article = _parse_reddit_post(post, "MachineLearning")
        assert article is not None
        assert "fine-tuning" in article.summary

    def test_published_at_from_created_utc(self) -> None:
        data = _load_reddit_fixture()
        post = data["data"]["children"][0]["data"]
        article = _parse_reddit_post(post, "MachineLearning")
        assert article is not None
        assert article.published_at is not None
