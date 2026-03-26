# ADR-0004: RSS-First Aggregation Strategy

## Status
Accepted

## Context
Most AI news sources offer RSS/Atom feeds. Some sources (Hacker News, Reddit) have REST APIs. Others (NewsAPI) require paid API keys.

## Decision
RSS as the primary ingestion format. Custom adapters for API-only sources. API-key sources are optional.

## Consequences
- **Positive**: RSS is universal, free, requires no API keys.
- **Positive**: `feedparser` library handles format variations and malformed feeds.
- **Positive**: Adding a new RSS source is a single line in the feed registry.
- **Negative**: RSS feeds may have delayed updates compared to direct API access.
