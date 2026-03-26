from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class SourceCategory(StrEnum):
    NEWS = "news"
    BLOG = "blog"
    RESEARCH = "research"
    COMMUNITY = "community"


@dataclass(frozen=True, slots=True)
class Article:
    id: str
    title: str
    url: str
    source: str
    source_category: SourceCategory
    is_paywalled: bool
    published_at: datetime | None
    summary: str
    image_url: str | None = None
    score: int | None = None


def make_article_id(url: str) -> str:
    normalized = url.strip().lower()
    return hashlib.sha256(normalized.encode()).hexdigest()[:16]


class ArticleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    url: str
    source: str
    source_category: str
    is_paywalled: bool
    published_at: datetime | None
    summary: str
    image_url: str | None = None
    score: int | None = None


class ArticlesResponse(BaseModel):
    articles: list[ArticleResponse]
    total: int
    sources: list[str]
    last_updated: datetime | None
