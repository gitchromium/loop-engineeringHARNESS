---
name: harness-discover
description: Research protocol for Phase 1 discover — search, fetch, trust-tag, quarantine unverified raw content.
---

# Harness Discover Skill

## Research stack (in order)

1. `global_scraper.search_unified(query, depth="fast")` — SearXNG
2. `global_scraper.navigate_web(url, strategy="free_first")` — Playwright/Browserless
3. Hermes skills: `arxiv`, `blogwatcher` when applicable
4. `playwright_vps` — only if discover log marks `hard_page: true`
5. Paid extract (Firecrawl/Tavily rich) — only after budget check in loop-budget.md

## Source classifier rules

| Condition | Trust tag | Storage |
|-----------|-----------|---------|
| Domain in allowlist (github.com/cobusgreyling, docs.python.org, official project docs) | `verified` | Cite directly; may promote to memory/semantic/ after approval |
| Known repo file in HARNESS or loop-engineering vendor | `verified` | Cite path |
| User-provided path under project (not unverified/) | `verified` | Cite path |
| Arbitrary web page, scraped HTML, third-party repo | `unverified` | Raw → `unverified/research-cache/{run-id}/`; PLAN gets summary only |
| Executable/script from web, unknown binary | `blocked` | Log in episodic; do not fetch body to main tree |

## Allowlist domains (extend in LOOP.md)

- github.com
- raw.githubusercontent.com
- cobusgreyling.github.io
- cursor.com
- anthropic.com

## Episodic JSONL schema

Each fetch appends one line to `memory/episodic/{run-id}.jsonl`:

```json
{
  "ts": "ISO8601",
  "phase": "discover",
  "event": "source_fetch",
  "source_url": "https://...",
  "trust": "verified|unverified|blocked",
  "sha256": "hex digest of raw body or empty",
  "summary_path": "runs/{run-id}/01-discover/summary-NNN.md",
  "hard_page": false
}
```

## Unverified layout

```
unverified/research-cache/{run-id}/
  raw/
    {sha256}.html
  meta/
    {sha256}.json   # url, fetched_at, trust, content_type
```

## Outputs

- `runs/{run-id}/01-discover/research-log.md` — chronological log
- `runs/{run-id}/01-discover/sources-index.md` — table of sources with trust tags
- `runs/{run-id}/01-discover/research-brief.md` — synthesis for planner

## Hermes invocation

CLI may run: `hermes chat --non-interactive` with a research prompt file when `HERMES_BIN` is available. Log invocation in episodic JSONL as `"event": "hermes_invoke"`.
