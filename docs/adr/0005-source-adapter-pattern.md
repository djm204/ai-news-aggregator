# ADR-0005: Source Adapter Pattern (Protocol-Based)

## Status
Accepted

## Context
Need to support heterogeneous source types (RSS, REST APIs) with a uniform interface for the aggregator service.

## Decision
Define a `SourceAdapter` Protocol with `name`, `category`, `is_paywalled`, and `async fetch()`. Each source type implements this protocol.

## Consequences
- **Positive**: Adding a new source means implementing one class. No changes to aggregator or routes.
- **Positive**: Each adapter is independently testable with canned fixtures.
- **Positive**: Follows Interface Segregation and Dependency Inversion principles.
- **Negative**: Slight indirection cost — but worth it for extensibility.
