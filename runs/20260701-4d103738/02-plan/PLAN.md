# PLAN — 20260701-4d103738

## Problem statement

Research loop-engineering MCP + global scraping stack; produce a PLAN with visuals for Phase 2 execute (implementer + verifier council + git PR flow).

Phase 1 dogfood: research loop-engineering MCP and global scraping stack; produce an approved plan for Phase 2 execute (implementer, verifier council, git PR flow).

## Verifiable goal

Phase 2 complete when: `pytest orchestrator/` passes; `docker compose --profile local-dev config` valid; harness execute opens one draft PR with council verification evidence.

## Ending scenario

Implementer works in git worktree, opens **draft PR**, verifier council runs tests/lint/security checks, human merges. No auto-merge. Phase 1 ends at this approved PLAN only.

## Research summary

| Source | Trust | Finding |
|--------|-------|---------|
| loop-engineering | verified | loop-mcp-server, patterns, maker-checker skills |
| docs/MCP-WIRING.md | verified | global_scraper, playwright_vps, harness MCP |
| LOOP-HARNESS transcript | verified | memory tiers, end-loop guardrails, eval feedback |
| SCRAPING-CONFIG | verified | cost-conscious research stack |

See `01-discover/sources-index.md` and `research-brief.md`.

## Phase 2 execution outline

1. Implement `harness phase2 execute` — worktree + implementer agent
2. Verifier council (correctness, security, scope) — separate from maker
3. GitHub draft PR flow with phase2-guard workflow
4. Episodic trace + eval scoring hook
5. Human merge gate

## Agent / skill / MCP manifest (Phase 2)

| Agent | Skills / MCP |
|-------|----------------|
| implementer | minimal-fix, loop-verifier, git write (draft PR only) |
| verifier | loop-verifier, pytest, read repo state |
| security_council | review-security skill |
| router | harness-router, loop-engineering MCP |

MCP: loop-engineering, global_scraper, playwright_vps, harness, github-propose (read + draft PR)

## Human gates

- Draft PR review before merge
- Security/auth path changes
- Budget exceed during unattended execute

## Visuals

- [phase-flow.mmd](PLAN-visuals/phase-flow.mmd)
- [agent-roster.mmd](PLAN-visuals/agent-roster.mmd)
- [architecture.mmd](PLAN-visuals/architecture.mmd)

## Open questions

(none — ready for verify)
