# ADR-0003: React + Vite Frontend

## Status
Accepted

## Context
Need a fast, mobile-first single-page application for displaying aggregated news.

## Decision
Use React 18 with TypeScript, built with Vite. CSS Custom Properties for theming (no CSS framework).

## Consequences
- **Positive**: Fast HMR in development, optimized production builds.
- **Positive**: TypeScript provides type safety matching backend Pydantic models.
- **Positive**: No CSS framework dependency keeps bundle minimal (<200KB JS gzipped target).
- **Negative**: Hand-written CSS requires more discipline than utility-first frameworks.
