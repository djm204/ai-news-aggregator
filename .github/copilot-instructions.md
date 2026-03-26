# Copilot Instructions

Guidelines for GitHub Copilot in this project. Full rules are in `.cursor/rules/`.

## Project Configuration

**Installed Templates:** ux-designer, python-expert, web-frontend, qa-engineering

## Core Principles

- **Honesty over output**: Say what works and what doesn't; admit uncertainty
- **Security first**: Zero trust, validate all inputs, no secrets in code
- **Tests required**: No feature ships without tests; test behavior, not implementation
- **Code quality**: SOLID, DRY, explicit over implicit

## Shared Rules

| Rule | Guidance |
|------|----------|
| `code-quality.mdc` | Code quality standards - SOLID, DRY, clean code practices, naming, error handling, immutability. Universal across languages and frameworks. |
| `communication.mdc` | Communication guidelines - direct, honest, objective interaction when assisting with development. Tone, code communication, avoiding common issues. |
| `core-principles.mdc` | Core principles - honesty over output, simplicity, tests required, professional objectivity, incremental progress. Universal guidance for all development. |
| `gemini-cli.mdc` | Guidelines for AI-assisted development using Gemini CLI |
| `git-workflow.mdc` | Git workflow - commits, branching, PRs, safety rules. Universal git practices for clean, traceable project history. |
| `review-protocol.mdc` | Review protocol for plan mode, architecture reviews, and code changes. Phased review with structured issue reporting. |
| `security-fundamentals.mdc` | Security fundamentals - zero trust, input validation, OWASP prevention, secrets management. Universal security practices for all software. |

## Template Rules

### ux-designer

Principal-level UX design with user research, interaction design, design systems, accessibility, and emotional design

| Rule | Guidance |
|------|----------|
| `accessibility.mdc` | Accessibility |
| `emotional-design.mdc` | Emotional Design |
| `handoff.mdc` | Design Handoff |
| `information-architecture.mdc` | Information Architecture |
| `interaction-design.mdc` | Interaction Design |
| `overview.mdc` | UX Designer |
| `research.mdc` | User Research |
| `visual-design.mdc` | Visual Design |

### python-expert

Python — async, type system, patterns, web/APIs, performance, and testing

| Rule | Guidance |
|------|----------|
| `async-python.mdc` | Async Python |
| `overview.mdc` | Python Expert |
| `patterns-and-idioms.mdc` | Python Patterns and Idioms |
| `performance.mdc` | Python Performance |
| `testing.mdc` | Python Testing |
| `tooling.mdc` | Python Tooling |
| `type-system.mdc` | Python Type System |
| `web-and-apis.mdc` | Python Web and APIs |

### web-frontend

Frontend web applications (SPAs, SSR, static sites, PWAs)

| Rule | Guidance |
|------|----------|
| `accessibility.mdc` | Accessibility (a11y) |
| `component-patterns.mdc` | Component Patterns |
| `overview.mdc` | Web Frontend Development |
| `performance.mdc` | Frontend Performance |
| `state-management.mdc` | State Management |
| `styling.mdc` | Styling Guidelines |
| `testing.mdc` | Frontend Testing |

### qa-engineering

Quality assurance programs for confident, rapid software delivery

| Rule | Guidance |
|------|----------|
| `automation.mdc` | Test Automation |
| `metrics.mdc` | QA Metrics |
| `overview.mdc` | QA Engineering |
| `quality-gates.mdc` | Quality Gates |
| `test-design.mdc` | Test Design |
| `test-strategy.mdc` | Test Strategy |
