# Loop Budget — HARNESS Phase 1

| Limit | Value |
|-------|-------|
| max_research_fetches | 25 |
| max_hermes_invocations | 10 |
| max_council_checks | 5 |
| token_budget_estimate | 500000 |
| turn_cap_per_phase | 20 |

## Kill switch

Set `status: killed` in STATE.md or run `harness phase1 abandon --reason budget`.

## Cost notes

- Prefer SearXNG (`global_scraper` fast depth) before Tavily/Firecrawl
- Hard pages: escalate to `playwright_vps` only when discover logs `hard_page: true`
- Council runs are lightweight; spawn on demand only
