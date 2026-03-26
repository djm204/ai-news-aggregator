from __future__ import annotations

from typing import Protocol

import httpx

from daily_ai_aggregator.models import Article, SourceCategory


class SourceAdapter(Protocol):
    @property
    def name(self) -> str: ...

    @property
    def category(self) -> SourceCategory: ...

    @property
    def is_paywalled(self) -> bool: ...

    async def fetch(self, client: httpx.AsyncClient) -> list[Article]: ...
