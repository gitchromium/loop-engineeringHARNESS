# HARNESS Loop Configuration

**Pattern:** `harness-problem-solver` (see [patterns/harness-problem-solver.md](patterns/harness-problem-solver.md))
**Source of truth:** [docs/SOURCE-OF-TRUTH.md](docs/SOURCE-OF-TRUTH.md)
**Cadence:** manual (human triggers each run)

## Modes

| Mode | Stage | Behavior |
|------|-------|----------|
| L1 | Phase 1 | Report and plan only — no execute |
| L2 | Phase 2 | Execute in worktree + verifier council + draft PR |

## Human gates

- Ambiguous goal or ending scenario → escalate before plan finalize
- Any `unverified` source cited in PLAN → council SourceVerifier must pass
- Plan approval required before Phase 2 (`phase1/{run-id}/plan-approved` tag)
- Draft PR review before merge — **no auto-merge**
- Security, auth, payments, infra scope → explicit human sign-off in PLAN

## MCP allowlist

| Server | Phase 1 | Phase 2 |
|--------|---------|---------|
| `loop-engineering` | Pattern/skill recommendation | Same + cost estimate |
| `global_scraper` | Research discover | Read-only if research needed |
| `playwright_vps` | Hard pages (on demand) | On demand |
| `harness` | Run state, trust memory | FSM, council, PR proposal |
| `github` (via `gh`) | — | Draft PR only |

## Denylist

- No auto-commit to `main`
- No auto-merge of PRs
- No execution of files under `unverified/` on WSL host
- No merge or deploy actions without human gate

## Maker-checker

- Phase 1 council verifies research and plan — not the planner
- Phase 2 council verifies implementation — not the implementer

See [docs/LOOP.MD](docs/LOOP.MD) for full loop discipline.
