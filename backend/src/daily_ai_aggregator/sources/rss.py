from __future__ import annotations

import logging
from datetime import UTC, datetime
from time import mktime
from typing import Any

import feedparser
import httpx

from daily_ai_aggregator.feeds import FeedConfig
from daily_ai_aggregator.models import Article, SourceCategory, make_article_id

logger = logging.getLogger(__name__)


class RSSSource:
    def __init__(self, config: FeedConfig) -> None:
        self._config = config

    @property
    def name(self) -> str:
        return self._config.name

    @property
    def category(self) -> SourceCategory:
        return self._config.category

    @property
    def is_paywalled(self) -> bool:
        return self._config.is_paywalled

    async def fetch(self, client: httpx.AsyncClient) -> list[Article]:
        response = await client.get(self._config.url)
        response.raise_for_status()
        return parse_feed(response.text, self._config)


def parse_feed(xml_text: str, config: FeedConfig) -> list[Article]:
    feed = feedparser.parse(xml_text)
    articles: list[Article] = []
    for entry in feed.entries:
        article = _parse_entry(entry, config)
        if article is not None:
            articles.append(article)
    return articles


def _parse_entry(entry: Any, config: FeedConfig) -> Article | None:
    title = getattr(entry, "title", None)
    link = getattr(entry, "link", None)
    if not title or not link:
        return None

    published_at = _parse_date(entry)
    summary = _extract_summary(entry)
    image_url = _extract_image(entry)

    return Article(
        id=make_article_id(link),
        title=title.strip(),
        url=link.strip(),
        source=config.name,
        source_category=config.category,
        is_paywalled=config.is_paywalled,
        published_at=published_at,
        summary=summary,
        image_url=image_url,
    )


def _parse_date(entry: Any) -> datetime | None:
    for attr in ("published_parsed", "updated_parsed"):
        time_struct = getattr(entry, attr, None)
        if time_struct is not None:
            try:
                return datetime.fromtimestamp(mktime(time_struct), tz=UTC)
            except (ValueError, OverflowError, OSError):
                continue
    return None


def _extract_summary(entry: Any) -> str:
    summary = getattr(entry, "summary", "") or ""
    if not summary:
        content = getattr(entry, "content", None)
        if content and isinstance(content, list) and len(content) > 0:
            summary = content[0].get("value", "")
    # Strip HTML tags simply
    import re

    clean = re.sub(r"<[^>]+>", "", summary)
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean[:300]


def _extract_image(entry: Any) -> str | None:
    # Check media_content
    media = getattr(entry, "media_content", None)
    if media and isinstance(media, list) and len(media) > 0:
        url = media[0].get("url")
        if url:
            return str(url)
    # Check media_thumbnail
    thumb = getattr(entry, "media_thumbnail", None)
    if thumb and isinstance(thumb, list) and len(thumb) > 0:
        url = thumb[0].get("url")
        if url:
            return str(url)
    # Check enclosures
    enclosures = getattr(entry, "enclosures", None)
    if enclosures and isinstance(enclosures, list) and len(enclosures) > 0:
        enc = enclosures[0]
        enc_type = enc.get("type", "")
        if "image" in enc_type:
            url = enc.get("url") or enc.get("href")
            if url:
                return str(url)
    return None
