from __future__ import annotations

from dataclasses import dataclass

from daily_ai_aggregator.models import SourceCategory


@dataclass(frozen=True, slots=True)
class FeedConfig:
    url: str
    name: str
    category: SourceCategory
    is_paywalled: bool = False


RSS_FEEDS: list[FeedConfig] = [
    # Free — News
    FeedConfig(
        url="https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
        name="The Verge AI",
        category=SourceCategory.NEWS,
    ),
    FeedConfig(
        url="https://feeds.arstechnica.com/arstechnica/technology-lab",
        name="Ars Technica",
        category=SourceCategory.NEWS,
    ),
    FeedConfig(
        url="https://venturebeat.com/category/ai/feed/",
        name="VentureBeat AI",
        category=SourceCategory.NEWS,
    ),
    # Free — Company Blogs
    FeedConfig(
        url="https://openai.com/blog/rss.xml",
        name="OpenAI Blog",
        category=SourceCategory.BLOG,
    ),
    FeedConfig(
        url="https://blog.google/technology/ai/rss/",
        name="Google AI Blog",
        category=SourceCategory.BLOG,
    ),
    FeedConfig(
        url="https://deepmind.google/blog/rss.xml",
        name="DeepMind Blog",
        category=SourceCategory.BLOG,
    ),
    FeedConfig(
        url="https://www.anthropic.com/feed.xml",
        name="Anthropic Blog",
        category=SourceCategory.BLOG,
    ),
    FeedConfig(
        url="https://huggingface.co/blog/feed.xml",
        name="Hugging Face Blog",
        category=SourceCategory.BLOG,
    ),
    FeedConfig(
        url="https://about.fb.com/news/category/ai/feed/",
        name="Meta AI Blog",
        category=SourceCategory.BLOG,
    ),
    # Free — Research
    FeedConfig(
        url="http://export.arxiv.org/rss/cs.AI",
        name="ArXiv cs.AI",
        category=SourceCategory.RESEARCH,
    ),
    FeedConfig(
        url="http://export.arxiv.org/rss/cs.LG",
        name="ArXiv cs.LG",
        category=SourceCategory.RESEARCH,
    ),
    FeedConfig(
        url="http://export.arxiv.org/rss/cs.CL",
        name="ArXiv cs.CL",
        category=SourceCategory.RESEARCH,
    ),
    # Paid — News (labeled)
    FeedConfig(
        url="https://www.technologyreview.com/feed/",
        name="MIT Tech Review",
        category=SourceCategory.NEWS,
        is_paywalled=True,
    ),
    FeedConfig(
        url="https://www.wired.com/feed/tag/ai/latest/rss",
        name="Wired AI",
        category=SourceCategory.NEWS,
        is_paywalled=True,
    ),
    FeedConfig(
        url="https://techcrunch.com/category/artificial-intelligence/feed/",
        name="TechCrunch AI",
        category=SourceCategory.NEWS,
        is_paywalled=True,
    ),
]
