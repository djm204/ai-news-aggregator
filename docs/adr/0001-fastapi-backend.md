# ADR-0001: FastAPI Backend

## Status
Accepted

## Context
We need an async HTTP server that can concurrently fetch from 20+ external sources (RSS feeds, REST APIs) without blocking, while serving a REST API to the frontend.

## Decision
Use FastAPI with uvicorn as the backend framework.

## Consequences
- **Positive**: Async-native, built-in Pydantic validation, automatic OpenAPI docs, excellent performance.
- **Positive**: Dependency injection via `Depends()` aligns with project conventions.
- **Negative**: Python GIL limits CPU-bound parallelism (not a concern — our workload is I/O-bound).
