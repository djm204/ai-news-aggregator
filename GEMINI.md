# GEMINI.md - Development Guide

This project uses AI-assisted development with Gemini CLI. Rules in `.cursor/rules/` provide guidance.

## Installed Templates

- **Shared** (always included): Core principles, code quality, security, git workflow, communication, gemini cli
- **ux-designer**: Principal-level UX design with user research, interaction design, design systems, accessibility, and emotional design
- **python-expert**: Python — async, type system, patterns, web/APIs, performance, and testing
- **web-frontend**: Frontend web applications (SPAs, SSR, static sites, PWAs)
- **qa-engineering**: Quality assurance programs for confident, rapid software delivery

## Rule Files

All rules are in `.cursor/rules/`. The AI assistant reads these automatically.

#### Shared Rules

| Rule | Purpose |
|------|---------|
| `core-principles.mdc` | Honesty, simplicity, testing requirements |
| `code-quality.mdc` | SOLID, DRY, clean code patterns |
| `security-fundamentals.mdc` | Zero trust, input validation, secrets |
| `git-workflow.mdc` | Commits, branches, PRs, safety |
| `communication.mdc` | Direct, objective, professional |
| `gemini-cli.mdc` | Guidelines for Gemini CLI |

#### Ux-designer Rules

| Rule | Purpose |
|------|---------|
| `ux-designer-accessibility.mdc` | accessibility guidelines |
| `ux-designer-emotional-design.mdc` | emotional design guidelines |
| `ux-designer-handoff.mdc` | handoff guidelines |
| `ux-designer-information-architecture.mdc` | information architecture guidelines |
| `ux-designer-interaction-design.mdc` | interaction design guidelines |
| `ux-designer-overview.mdc` | overview guidelines |
| `ux-designer-research.mdc` | research guidelines |
| `ux-designer-visual-design.mdc` | visual design guidelines |

#### Python-expert Rules

| Rule | Purpose |
|------|---------|
| `python-expert-async-python.mdc` | async python guidelines |
| `python-expert-overview.mdc` | overview guidelines |
| `python-expert-patterns-and-idioms.mdc` | patterns and idioms guidelines |
| `python-expert-performance.mdc` | performance guidelines |
| `python-expert-testing.mdc` | testing guidelines |
| `python-expert-tooling.mdc` | tooling guidelines |
| `python-expert-type-system.mdc` | type system guidelines |
| `python-expert-web-and-apis.mdc` | web and apis guidelines |

#### Web-frontend Rules

| Rule | Purpose |
|------|---------|
| `web-frontend-accessibility.mdc` | accessibility guidelines |
| `web-frontend-component-patterns.mdc` | component patterns guidelines |
| `web-frontend-overview.mdc` | overview guidelines |
| `web-frontend-performance.mdc` | performance guidelines |
| `web-frontend-state-management.mdc` | state management guidelines |
| `web-frontend-styling.mdc` | styling guidelines |
| `web-frontend-testing.mdc` | testing guidelines |

#### Qa-engineering Rules

| Rule | Purpose |
|------|---------|
| `qa-engineering-automation.mdc` | automation guidelines |
| `qa-engineering-metrics.mdc` | metrics guidelines |
| `qa-engineering-overview.mdc` | overview guidelines |
| `qa-engineering-quality-gates.mdc` | quality gates guidelines |
| `qa-engineering-test-design.mdc` | test design guidelines |
| `qa-engineering-test-strategy.mdc` | test strategy guidelines |

## Customization

- Create new `.mdc` files in `.cursor/rules/` for project-specific rules
- Edit existing files directly; changes take effect immediately
- Re-run to update: `npx @djm204/agent-skills ux-designer python-expert web-frontend qa-engineering`
