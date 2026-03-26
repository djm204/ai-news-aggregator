from __future__ import annotations

from datetime import UTC, datetime

from daily_ai_aggregator.models import Article, SourceCategory
from daily_ai_aggregator.notifications.slack import KeywordWatcher, SlackNotifier, _build_slack_blocks


def _article(
    title: str = "Test Article",
    url: str = "https://example.com",
    source: str = "Test Source",
    is_paywalled: bool = False,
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
        published_at=datetime(2026, 3, 25, tzinfo=UTC),
        summary="Test summary for the article",
        score=score,
    )


class TestBuildSlackBlocks:
    def test_builds_blocks_for_articles(self) -> None:
        articles = [_article(title="AI News")]
        blocks = _build_slack_blocks(articles, "Test Header")
        assert blocks[0]["type"] == "header"
        assert blocks[0]["text"]["text"] == "Test Header"
        assert any("AI News" in str(b) for b in blocks)

    def test_includes_paywall_indicator(self) -> None:
        articles = [_article(title="Paid News", is_paywalled=True)]
        blocks = _build_slack_blocks(articles, "Test")
        block_text = str(blocks)
        assert ":lock:" in block_text

    def test_limits_to_10_articles(self) -> None:
        articles = [_article(title=f"Article {i}", url=f"https://example.com/{i}") for i in range(15)]
        blocks = _build_slack_blocks(articles, "Test")
        section_blocks = [b for b in blocks if b["type"] == "section"]
        assert len(section_blocks) == 10
        # Should have a "more" context block
        context_blocks = [b for b in blocks if b["type"] == "context"]
        assert len(context_blocks) == 1
        assert "5 more" in str(context_blocks[0])

    def test_includes_score(self) -> None:
        articles = [_article(score=42)]
        blocks = _build_slack_blocks(articles, "Test")
        assert "42 pts" in str(blocks)


class TestKeywordWatcher:
    def test_matches_keyword_in_title(self) -> None:
        notifier = SlackNotifier(webhook_url="https://hooks.slack.com/test")
        watcher = KeywordWatcher(notifier=notifier, keywords=["openai"])
        articles = [
            _article(title="OpenAI announces new model"),
            _article(title="Unrelated news", url="https://other.com"),
        ]
        matches = watcher.check(articles)
        assert len(matches) == 1
        assert matches[0].title == "OpenAI announces new model"

    def test_matches_keyword_in_summary(self) -> None:
        notifier = SlackNotifier(webhook_url="https://hooks.slack.com/test")
        watcher = KeywordWatcher(notifier=notifier, keywords=["test summary"])
        articles = [_article(title="Some title")]
        matches = watcher.check(articles)
        assert len(matches) == 1

    def test_deduplicates_seen_articles(self) -> None:
        notifier = SlackNotifier(webhook_url="https://hooks.slack.com/test")
        watcher = KeywordWatcher(notifier=notifier, keywords=["openai"])
        articles = [_article(title="OpenAI news")]
        matches1 = watcher.check(articles)
        matches2 = watcher.check(articles)
        assert len(matches1) == 1
        assert len(matches2) == 0

    def test_case_insensitive(self) -> None:
        notifier = SlackNotifier(webhook_url="https://hooks.slack.com/test")
        watcher = KeywordWatcher(notifier=notifier, keywords=["ANTHROPIC"])
        articles = [_article(title="Anthropic releases Claude 4")]
        matches = watcher.check(articles)
        assert len(matches) == 1
