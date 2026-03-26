# ADR-0002: In-Memory TTL Cache (No Database)

## Status
Accepted

## Context
Fetched articles need to be cached to avoid hammering external sources on every request. We need to decide between a database (SQLite, PostgreSQL), Redis, or in-memory caching.

## Decision
Use a simple dictionary-based in-memory cache with a configurable TTL (default 5 minutes).

## Consequences
- **Positive**: Zero infrastructure dependencies. No database migrations, no Redis server.
- **Positive**: Sub-millisecond cache reads.
- **Negative**: Data lost on process restart (acceptable — all data is re-fetchable from sources).
- **Negative**: Single-process only. Not suitable for multi-worker horizontal scaling.
- **Migration path**: Swap cache implementation for Redis or SQLite behind the same `ArticleCache` interface.
