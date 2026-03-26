from __future__ import annotations

import logging
from datetime import UTC, datetime

import httpx

from daily_ai_aggregator.models import Article, SourceCategory, make_article_id

logger = logging.getLogger(__name__)

NEWSAPI_URL = "https://newsapi.org/v2/everything"


class NewsAPISource:
    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    @property
    def name(self) -> str:
        return "NewsAPI"

    @property
    def category(self) -> SourceCategory:
        return SourceCategory.NEWS

    @property
    def is_paywalled(self) -> bool:
        return False

    async def fetch(self, client: httpx.AsyncClient) -> list[Article]:
        response = await client.get(
            NEWSAPI_URL,
            params={
                "q": "artificial intelligence OR machine learning OR LLM",
                "sortBy": "publishedAt",
                "language": "en",
                "pageSize": 20,
                "apiKey": self._api_key,
            },
        )
        response.raise_for_status()
        data = response.json()

        if data.get("status") != "ok":
            logger.warning("NewsAPI returned status: %s", data.get("status"))
            return []

        articles: list[Article] = []
        for item in data.get("articles", []):
            article = _parse_newsapi_article(item)
            if article is not None:
                articles.append(article)

        return articles


def _parse_newsapi_article(item: dict) -> Article | None:
    title = item.get("title", "")
    url = item.get("url", "")
    if not title or not url or title == "[Removed]":
        return None

    published_at_str = item.get("publishedAt")
    published_at = None
    if published_at_str:
        try:
            published_at = datetime.fromisoformat(published_at_str.replace("Z", "+00:00"))
        except ValueError:
            pass

    source_name = item.get("source", {}).get("name", "Unknown")
    description = item.get("description", "") or ""

    import re

    clean_desc = re.sub(r"<[^>]+>", "", description)
    clean_desc = re.sub(r"\s+", " ", clean_desc).strip()[:300]

    return Article(
        id=make_article_id(url),
        title=title.strip(),
        url=url,
        source=f"NewsAPI ({source_name})",
        source_category=SourceCategory.NEWS,
        is_paywalled=False,
        published_at=published_at,
        summary=clean_desc,
        image_url=item.get("urlToImage"),
    )
