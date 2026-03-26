from __future__ import annotations

from daily_ai_aggregator.feeds import FeedConfig
from daily_ai_aggregator.models import SourceCategory
from daily_ai_aggregator.sources.rss import parse_feed


class TestParseFeed:
    def test_parses_articles(self, sample_rss_xml: str) -> None:
        config = FeedConfig(
            url="https://example.com/feed",
            name="Test Feed",
            category=SourceCategory.NEWS,
        )
        articles = parse_feed(sample_rss_xml, config)
        assert len(articles) == 2  # Third entry has no title/link

    def test_article_fields(self, sample_rss_xml: str) -> None:
        config = FeedConfig(
            url="https://example.com/feed",
            name="Test Feed",
            category=SourceCategory.NEWS,
        )
        articles = parse_feed(sample_rss_xml, config)
        article = articles[0]
        assert article.title == "OpenAI Releases GPT-5"
        assert article.url == "https://example.com/gpt5"
        assert article.source == "Test Feed"
        assert article.source_category == SourceCategory.NEWS
        assert article.published_at is not None
        assert article.summary == "OpenAI has released GPT-5 with major improvements in reasoning."

    def test_strips_html_from_summary(self, sample_rss_xml: str) -> None:
        config = FeedConfig(
            url="https://example.com/feed",
            name="Test Feed",
            category=SourceCategory.NEWS,
        )
        articles = parse_feed(sample_rss_xml, config)
        article = articles[1]
        assert "<" not in article.summary
        assert "protein folding" in article.summary

    def test_paywalled_flag_propagated(self, sample_rss_xml: str) -> None:
        config = FeedConfig(
            url="https://example.com/feed",
            name="Paid Source",
            category=SourceCategory.NEWS,
            is_paywalled=True,
        )
        articles = parse_feed(sample_rss_xml, config)
        assert all(a.is_paywalled for a in articles)

    def test_skips_entries_without_title(self, sample_rss_xml: str) -> None:
        config = FeedConfig(
            url="https://example.com/feed",
            name="Test",
            category=SourceCategory.NEWS,
        )
        articles = parse_feed(sample_rss_xml, config)
        # The third entry with empty title/link should be skipped
        assert len(articles) == 2

    def test_empty_feed(self) -> None:
        xml = '<?xml version="1.0"?><rss><channel></channel></rss>'
        config = FeedConfig(
            url="https://example.com/feed",
            name="Empty",
            category=SourceCategory.NEWS,
        )
        articles = parse_feed(xml, config)
        assert articles == []

    def test_article_id_is_deterministic(self, sample_rss_xml: str) -> None:
        config = FeedConfig(
            url="https://example.com/feed",
            name="Test",
            category=SourceCategory.NEWS,
        )
        articles1 = parse_feed(sample_rss_xml, config)
        articles2 = parse_feed(sample_rss_xml, config)
        assert articles1[0].id == articles2[0].id
