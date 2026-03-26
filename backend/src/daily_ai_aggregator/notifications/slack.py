from __future__ import annotations

import logging

import httpx

from daily_ai_aggregator.models import Article

logger = logging.getLogger(__name__)


class SlackNotifier:
    """Send notifications to Slack via incoming webhook.

    Decoupled from the aggregation pipeline — call `notify` with any articles
    you want to send. The caller decides when and why to notify.
    """

    def __init__(self, webhook_url: str, channel: str | None = None) -> None:
        self._webhook_url = webhook_url
        self._channel = channel

    async def notify(
        self,
        articles: list[Article],
        client: httpx.AsyncClient,
        header: str = "New AI articles matching your keywords",
    ) -> bool:
        if not articles:
            return True

        blocks = _build_slack_blocks(articles, header)
        payload: dict = {"blocks": blocks}
        if self._channel:
            payload["channel"] = self._channel

        try:
            response = await client.post(self._webhook_url, json=payload)
            response.raise_for_status()
            logger.info("Slack notification sent for %d articles", len(articles))
            return True
        except Exception:
            logger.exception("Failed to send Slack notification")
            return False

    async def send_message(
        self,
        text: str,
        client: httpx.AsyncClient,
    ) -> bool:
        payload: dict = {"text": text}
        if self._channel:
            payload["channel"] = self._channel

        try:
            response = await client.post(self._webhook_url, json=payload)
            response.raise_for_status()
            return True
        except Exception:
            logger.exception("Failed to send Slack message")
            return False


def _build_slack_blocks(articles: list[Article], header: str) -> list[dict]:
    blocks: list[dict] = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": header, "emoji": True},
        },
        {"type": "divider"},
    ]

    for article in articles[:10]:  # Slack limits blocks
        paywall_indicator = " :lock:" if article.is_paywalled else ""
        score_text = f" | {article.score} pts" if article.score else ""
        source_line = f"*{article.source}*{paywall_indicator}{score_text}"

        blocks.append(
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"<{article.url}|{article.title}>\n{source_line}\n{article.summary[:150]}",
                },
            }
        )

    if len(articles) > 10:
        blocks.append(
            {
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": f"_...and {len(articles) - 10} more articles_",
                    }
                ],
            }
        )

    return blocks


class KeywordWatcher:
    """Watch for articles matching subscribed keywords and notify via Slack.

    Usage:
        watcher = KeywordWatcher(
            notifier=slack_notifier,
            keywords=["anthropic", "claude", "openai"]
        )
        new_matches = watcher.check(articles)
        if new_matches:
            await watcher.notify_matches(new_matches, client)
    """

    def __init__(
        self,
        notifier: SlackNotifier,
        keywords: list[str],
    ) -> None:
        self._notifier = notifier
        self._keywords = [kw.lower() for kw in keywords]
        self._seen_ids: set[str] = set()

    def check(self, articles: list[Article]) -> list[Article]:
        matches: list[Article] = []
        for article in articles:
            if article.id in self._seen_ids:
                continue
            text = f"{article.title} {article.summary}".lower()
            if any(kw in text for kw in self._keywords):
                matches.append(article)
                self._seen_ids.add(article.id)
        return matches

    async def notify_matches(
        self, articles: list[Article], client: httpx.AsyncClient
    ) -> bool:
        if not articles:
            return True
        keyword_list = ", ".join(self._keywords[:5])
        return await self._notifier.notify(
            articles,
            client,
            header=f"Keyword alert: {keyword_list}",
        )
