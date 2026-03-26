# ADR-0006: Curated Reputable Sources Only

## Status
Accepted

## Context
The internet is full of AI-generated clickbait and low-quality SEO content. An aggregator that includes everything would drown signal in noise.

## Decision
Hand-curate all sources. Only include established, reputable outlets with editorial standards. Label paywalled sources clearly. Prioritize free content in sort order.

## Criteria for inclusion
- Established editorial team or known author credibility
- Original reporting or research (not rehashed press releases)
- No history of AI-generated filler content
- Active publishing cadence

## Source categories
- **Free news**: The Verge AI, Ars Technica, VentureBeat AI
- **Free company blogs**: OpenAI, Google AI, DeepMind, Anthropic, Hugging Face, Meta AI
- **Free research**: ArXiv cs.AI, cs.LG, cs.CL
- **Free community**: Hacker News (AI-filtered), Reddit (r/MachineLearning, r/LocalLLaMA)
- **Paid (labeled)**: MIT Technology Review, Wired AI, TechCrunch AI, The Information AI

## Consequences
- **Positive**: High signal-to-noise ratio.
- **Positive**: Users trust the feed because every source is vetted.
- **Negative**: New sources require a code change to add (deliberate friction).
