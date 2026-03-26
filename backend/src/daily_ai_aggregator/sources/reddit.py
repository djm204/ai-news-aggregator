from __future__ import annotations

import logging
from datetime import UTC, datetime

import httpx

from daily_ai_aggregator.models import Article, SourceCategory, make_article_id

logger = logging.getLogger(__name__)

SUBREDDITS = ["MachineLearning", "LocalLLaMA"]
REDDIT_HOT_URL = "https://www.reddit.com/r/{subreddit}/hot.json?limit=25"
USER_AGENT = "DailyAIAggregator/0.1 (news aggregator; +https://github.com/daily-ai-aggregator)"


class RedditSource:
    def __init__(self, subreddit: str = "MachineLearning") -> None:
        self._subreddit = subreddit

    @property
    def name(self) -> str:
        return f"r/{self._subreddit}"

    @property
    def category(self) -> SourceCategory:
        return SourceCategory.COMMUNITY

    @property
    def is_paywalled(self) -> bool:
        return False

    async def fetch(self, client: httpx.AsyncClient) -> list[Article]:
        url = REDDIT_HOT_URL.format(subreddit=self._subreddit)
        response = await client.get(
            url,
            headers={"User-Agent": USER_AGENT},
        )
        response.raise_for_status()
        data = response.json()

        articles: list[Article] = []
        for child in data.get("data", {}).get("children", []):
            post = child.get("data", {})
            article = _parse_reddit_post(post, self._subreddit)
            if article is not None:
                articles.append(article)

        return articles


def _parse_reddit_post(post: dict, subreddit: str) -> Article | None:
    title = post.get("title", "")
    if not title:
        return None

    # Skip stickied mod posts
    if post.get("stickied"):
        return None

    # Prefer the external link; fall back to reddit comments
    url = post.get("url", "")
    permalink = f"https://www.reddit.com{post.get('permalink', '')}"
    if not url or url.startswith(f"https://www.reddit.com/r/{subreddit}"):
        url = permalink

    created_utc = post.get("created_utc")
    published_at = datetime.fromtimestamp(created_utc, tz=UTC) if created_utc else None

    selftext = post.get("selftext", "")[:300] if post.get("selftext") else ""

    score = post.get("score", 0)
    num_comments = post.get("num_comments", 0)
    summary = selftext or f"Score: {score} | {num_comments} comments on r/{subreddit}"

    # Clean up summary
    import re

    summary = re.sub(r"\s+", " ", summary).strip()[:300]

    return Article(
        id=make_article_id(url),
        title=title.strip(),
        url=url,
        source=f"r/{subreddit}",
        source_category=SourceCategory.COMMUNITY,
        is_paywalled=False,
        published_at=published_at,
        summary=summary,
        score=score if score else None,
    )
