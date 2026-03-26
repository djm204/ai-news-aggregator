from __future__ import annotations

import asyncio
import logging
import re

import httpx

from daily_ai_aggregator.models import Article, SourceCategory, make_article_id

logger = logging.getLogger(__name__)

HN_TOP_STORIES_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{item_id}.json"

AI_KEYWORDS = re.compile(
    r"\b("
    r"ai|artificial.intelligence|machine.learning|deep.learning|neural.net|"
    r"llm|large.language.model|gpt|chatgpt|openai|anthropic|claude|"
    r"gemini|deepmind|midjourney|stable.diffusion|diffusion.model|"
    r"transformer|attention.mechanism|reinforcement.learning|"
    r"computer.vision|nlp|natural.language|generative|"
    r"hugging.?face|meta.ai|llama|mistral|"
    r"rag|retrieval.augmented|fine.?tun|embeddings?"
    r")\b",
    re.IGNORECASE,
)

MAX_STORIES_TO_CHECK = 60
MAX_AI_STORIES = 20


class HackerNewsSource:
    @property
    def name(self) -> str:
        return "Hacker News"

    @property
    def category(self) -> SourceCategory:
        return SourceCategory.COMMUNITY

    @property
    def is_paywalled(self) -> bool:
        return False

    async def fetch(self, client: httpx.AsyncClient) -> list[Article]:
        response = await client.get(HN_TOP_STORIES_URL)
        response.raise_for_status()
        story_ids: list[int] = response.json()[:MAX_STORIES_TO_CHECK]

        semaphore = asyncio.Semaphore(10)
        items: list[dict | None] = []

        async def fetch_item(item_id: int) -> dict | None:
            async with semaphore:
                try:
                    url = HN_ITEM_URL.format(item_id=item_id)
                    resp = await client.get(url)
                    resp.raise_for_status()
                    return resp.json()
                except Exception:
                    logger.debug("Failed to fetch HN item %d", item_id)
                    return None

        async with asyncio.TaskGroup() as tg:
            tasks = [tg.create_task(fetch_item(sid)) for sid in story_ids]

        items = [t.result() for t in tasks]

        articles: list[Article] = []
        for item in items:
            if item is None:
                continue
            article = _parse_hn_item(item)
            if article is not None:
                articles.append(article)
                if len(articles) >= MAX_AI_STORIES:
                    break

        return articles


def _parse_hn_item(item: dict) -> Article | None:
    title = item.get("title", "")
    url = item.get("url", "")

    if not title or not AI_KEYWORDS.search(title):
        return None

    # For "Ask HN" or "Show HN" posts without URL, link to HN comments
    if not url:
        url = f"https://news.ycombinator.com/item?id={item.get('id', '')}"

    from datetime import UTC, datetime

    timestamp = item.get("time")
    published_at = datetime.fromtimestamp(timestamp, tz=UTC) if timestamp else None

    return Article(
        id=make_article_id(url),
        title=title,
        url=url,
        source="Hacker News",
        source_category=SourceCategory.COMMUNITY,
        is_paywalled=False,
        published_at=published_at,
        summary=f"Score: {item.get('score', 0)} | {item.get('descendants', 0)} comments on Hacker News",
        score=item.get("score"),
    )
