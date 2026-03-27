# Daily AI Aggregator

A lightweight, mobile-first web app that aggregates AI news from curated, reputable sources into a single clean UI.

## Features

- **20+ curated sources**: RSS feeds, Hacker News, Reddit, NewsAPI
- **Free-first sorting**: Free content prioritized; paid sources clearly labeled with lock badge
- **Zero-friction click-through**: Every card links directly to the original article
- **Read/unread tracking**: Articles dim after reading, persisted in localStorage
- **Category filters**: News, Blogs, Research, Community
- **Search**: Debounced full-text search across titles and summaries
- **Dark mode**: Auto-detects system preference + manual toggle
- **Mobile-first**: Responsive grid (1→2→3 columns)
- **Slack notifications**: Keyword-based alerts via incoming webhook
- **Accessible**: WCAG 2.1 AA, semantic HTML, keyboard navigation, skip links

## Quick Start

### Backend

```bash
cd backend
uv venv && uv pip install -e ".[dev]"
uv run uvicorn daily_ai_aggregator.main:app --reload
```

Backend runs at http://localhost:8000

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at http://localhost:5173 (proxies `/api` to backend)

### Production

```bash
cd frontend && npm run build
cd ../backend
AGGREGATOR_STATIC_FILES_DIR=../frontend/dist uv run uvicorn daily_ai_aggregator.main:app
```

Single process serves both API and UI at http://localhost:8000

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `AGGREGATOR_LOG_LEVEL` | `INFO` | DEBUG, INFO, WARNING, ERROR |
| `AGGREGATOR_CACHE_TTL_SECONDS` | `300` | Cache refresh interval |
| `AGGREGATOR_NEWSAPI_KEY` | — | Optional: NewsAPI.org API key |
| `AGGREGATOR_SLACK_WEBHOOK_URL` | — | Slack incoming webhook URL |
| `AGGREGATOR_SLACK_CHANNEL` | — | Override Slack channel |
| `AGGREGATOR_SLACK_KEYWORDS` | `[]` | JSON array of keywords to watch |

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for diagrams and details.

## Testing

```bash
# Backend (58 tests)
cd backend && uv run pytest -v

# Frontend (21 tests)
cd frontend && npm test
```

## Sources

**Free — News**: The Verge AI, Ars Technica, VentureBeat AI
**Free — Blogs**: OpenAI, Google AI, DeepMind, Anthropic, Hugging Face, Meta AI
**Free — Research**: ArXiv cs.AI, cs.LG, cs.CL
**Free — Community**: Hacker News (AI-filtered), Reddit r/MachineLearning, r/LocalLLaMA
**Paid (labeled)**: MIT Tech Review, Wired AI, TechCrunch AI
