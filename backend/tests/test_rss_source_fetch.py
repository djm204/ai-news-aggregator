from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock

import httpx
import pytest

from daily_ai_aggregator.feeds import FeedConfig
from daily_ai_aggregator.models import SourceCategory
from daily_ai_aggregator.sources.rss import RSSSource

FIXTURES_DIR = Path(__file__).parent / "fixtures"

_DUMMY_REQUEST = httpx.Request("GET", "https://example.com/feed")


class TestRSSSourceFetch:
    @pytest.fixture
    def source(self) -> RSSSource:
        config = FeedConfig(
            url="https://example.com/feed",
            name="Test Feed",
            category=SourceCategory.NEWS,
            is_paywalled=True,
        )
        return RSSSource(config)

    def test_properties(self, source: RSSSource) -> None:
        assert source.name == "Test Feed"
        assert source.category == SourceCategory.NEWS
        assert source.is_paywalled is True

    async def test_fetch_parses_response(self, source: RSSSource) -> None:
        xml = (FIXTURES_DIR / "sample_rss.xml").read_text()
        mock_response = httpx.Response(200, text=xml, request=_DUMMY_REQUEST)
        client = AsyncMock(spec=httpx.AsyncClient)
        client.get.return_value = mock_response

        articles = await source.fetch(client)
        assert len(articles) == 2
        assert articles[0].source == "Test Feed"

    async def test_fetch_raises_on_error(self, source: RSSSource) -> None:
        mock_response = httpx.Response(500, request=_DUMMY_REQUEST)
        client = AsyncMock(spec=httpx.AsyncClient)
        client.get.return_value = mock_response

        with pytest.raises(httpx.HTTPStatusError):
            await source.fetch(client)
