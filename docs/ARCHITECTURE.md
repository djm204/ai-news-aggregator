# Architecture — Daily AI Aggregator

## System Overview

```mermaid
graph TD
    Browser["Browser (React SPA)"]
    API["FastAPI Backend"]
    Cache["In-Memory TTL Cache"]
    Agg["Aggregator Service"]
    RSS["RSS Adapter"]
    HN["Hacker News Adapter"]
    Reddit["Reddit Adapter"]
    NewsAPI["NewsAPI Adapter"]
    Feeds["RSS Feeds (14 sources)"]
    HNAPI["HN API"]
    RedditAPI["Reddit JSON API"]
    NewsAPIExt["NewsAPI.org"]

    Browser -->|"GET /api/articles"| API
    API --> Cache
    Cache -->|"stale?"| Agg
    Agg --> RSS
    Agg --> HN
    Agg --> Reddit
    Agg --> NewsAPI
    RSS -->|"feedparser"| Feeds
    HN -->|"httpx"| HNAPI
    Reddit -->|"httpx"| RedditAPI
    NewsAPI -->|"httpx"| NewsAPIExt
```

## Component Interactions

```mermaid
sequenceDiagram
    participant B as Browser
    participant F as FastAPI
    participant C as Cache
    participant A as Aggregator
    participant S as Source Adapters

    B->>F: GET /api/articles?category=news
    F->>C: get_all()
    alt Cache fresh
        C-->>F: cached articles
    else Cache stale
        F->>A: refresh()
        A->>S: fetch() (concurrent, bounded)
        S-->>A: list[Article]
        A->>A: deduplicate + sort (free-first)
        A->>C: update(articles)
        C-->>F: fresh articles
    end
    F->>F: filter by query params
    F-->>B: ArticlesResponse JSON
```

## Data Flow

```mermaid
flowchart LR
    subgraph Sources
        RSS[RSS/Atom Feeds]
        HN[Hacker News API]
        RD[Reddit JSON]
        NA[NewsAPI.org]
    end

    subgraph Backend
        Adapters[Source Adapters] -->|"list[Article]"| Aggregator
        Aggregator -->|"dedup + sort"| Cache[TTL Cache]
        Cache --> Routes[API Routes]
    end

    subgraph Frontend
        API[API Client] --> Hooks[useArticles]
        Hooks --> Components[Card / ArticleList]
    end

    Sources --> Adapters
    Routes -->|"JSON"| API
```

## Data Model (ERD)

```mermaid
erDiagram
    Article {
        string id PK "SHA-256 of URL"
        string title
        string url "Direct link to original"
        string source "e.g. OpenAI Blog"
        SourceCategory source_category "NEWS | BLOG | RESEARCH | COMMUNITY"
        boolean is_paywalled "True for paid sources"
        datetime published_at "UTC, nullable"
        string summary "First ~300 chars"
        string image_url "nullable"
        int score "HN points / Reddit upvotes, nullable"
    }

    FeedConfig {
        string url PK "Feed URL"
        string name "Display name"
        SourceCategory category
        boolean is_paywalled
    }

    SourceAdapter {
        string name "Adapter name"
        SourceCategory category
    }

    FeedConfig ||--o{ Article : "produces"
    SourceAdapter ||--o{ Article : "fetches"
```

## Layers

| Layer | Path | Responsibility |
|-------|------|---------------|
| Routes | `routes/` | HTTP request/response, query param validation, pagination |
| Services | `services/` | Business logic: aggregation, caching, deduplication |
| Sources | `sources/` | External API integration, data normalization to Article |
| Models | `models.py` | Shared data contracts (dataclasses + Pydantic) |
| Config | `config.py` | Environment-based settings via pydantic-settings |

## Key Design Decisions

- **Zero-friction click-through**: Cards link directly to original articles. No intermediate pages.
- **Free-first sorting**: Free articles sort above paid within the same time window.
- **Paywall labeling**: Paid sources always show a badge. The `is_paywalled` flag is set per-source in the feed registry.
- **Curated sources only**: Hand-picked reputable sources. No user-submitted or auto-discovered feeds.
- **Source Adapter Protocol**: Each source implements `async def fetch() -> list[Article]`. New sources require only a new adapter class.
- **In-memory cache**: No database. Data is always re-fetchable from sources. See ADR-0002.
