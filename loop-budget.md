# Loop Budget — HARNESS

Authority: numeric caps for `orchestrator/loop_spec.py` stages. See `docs/SOURCE-OF-TRUTH.md`.

## Phase 1 — discover, plan, verify_plan

| Limit | Value |
|-------|-------|
| max_research_fetches | 25 |
| max_hermes_invocations | 10 |
| max_council_checks | 5 |
| token_budget_estimate | 500000 |
| turn_cap_per_phase | 20 |

## Phase 2 — execute, verify_implement

| Limit | Value |
|-------|-------|
| max_pytest_reruns | 3 |
| max_draft_pr_attempts | 2 |
| max_council_checks | 5 |
| turn_cap_per_phase | 30 |

## Kill switch

Set `status: killed` in STATE.md or run:

- `harness phase1 abandon --reason budget`
- `harness phase2 abandon --reason budget` (when implemented)

## Cost notes

- Prefer SearXNG (`global_scraper` fast depth) before Tavily/Firecrawl
- Hard pages: escalate to `playwright_vps` only when discover logs `hard_page: true`
- Council runs are lightweight; spawn on demand only
- Phase 2 verifier council must not share session with implementer (maker-checker)
