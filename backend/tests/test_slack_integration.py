from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import AsyncMock

import httpx
import pytest

from daily_ai_aggregator.models import Article, SourceCategory, make_article_id
from daily_ai_aggregator.notifications.slack import SlackNotifier


def _article(title: str = "Test", url: str = "https://example.com") -> Article:
    return Article(
        id=make_article_id(url),
        title=title,
        url=url,
        source="Test Source",
        source_category=SourceCategory.NEWS,
        is_paywalled=False,
        published_at=datetime(2026, 3, 25, tzinfo=UTC),
        summary="Test summary",
    )


class TestSlackNotifier:
    @pytest.fixture
    def notifier(self) -> SlackNotifier:
        return SlackNotifier(
            webhook_url="https://hooks.slack.com/services/TEST",
            channel="#test-channel",
        )

    async def test_notify_sends_to_webhook(self, notifier: SlackNotifier) -> None:
        client = AsyncMock(spec=httpx.AsyncClient)
        client.post.return_value = httpx.Response(200, text="ok", request=httpx.Request("POST", "https://hooks.slack.com/services/TEST"))

        result = await notifier.notify([_article()], client)
        assert result is True
        client.post.assert_called_once()
        call_kwargs = client.post.call_args
        assert call_kwargs[0][0] == "https://hooks.slack.com/services/TEST"
        payload = call_kwargs[1]["json"]
        assert "blocks" in payload
        assert payload["channel"] == "#test-channel"

    async def test_notify_empty_articles_returns_true(self, notifier: SlackNotifier) -> None:
        client = AsyncMock(spec=httpx.AsyncClient)
        result = await notifier.notify([], client)
        assert result is True
        client.post.assert_not_called()

    async def test_notify_returns_false_on_error(self, notifier: SlackNotifier) -> None:
        client = AsyncMock(spec=httpx.AsyncClient)
        client.post.side_effect = httpx.HTTPError("connection failed")

        result = await notifier.notify([_article()], client)
        assert result is False

    async def test_send_message(self, notifier: SlackNotifier) -> None:
        client = AsyncMock(spec=httpx.AsyncClient)
        client.post.return_value = httpx.Response(200, text="ok", request=httpx.Request("POST", "https://hooks.slack.com/services/TEST"))

        result = await notifier.send_message("Hello from aggregator", client)
        assert result is True
        call_kwargs = client.post.call_args
        assert call_kwargs[1]["json"]["text"] == "Hello from aggregator"

    async def test_send_message_returns_false_on_error(self, notifier: SlackNotifier) -> None:
        client = AsyncMock(spec=httpx.AsyncClient)
        client.post.side_effect = httpx.HTTPError("connection failed")

        result = await notifier.send_message("test", client)
        assert result is False
