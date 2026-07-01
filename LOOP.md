# HARNESS Loop Configuration

**Pattern:** harness-problem-solver (Phase 1 subset: discover, plan, verify-plan)
**Mode:** L1 — report and plan only; no execute until Phase 2
**Cadence:** manual (human triggers each run)

## Human gates

- Ambiguous goal or ending scenario → escalate before plan finalize
- Any `unverified` source cited in PLAN → council SourceVerifier must pass
- Plan approval required before Phase 2 (`phase1/{run-id}/plan-approved` tag)
- Security, auth, payments, infra scope → explicit human sign-off in PLAN

## MCP allowlist

| Server | Phase 1 use |
|--------|-------------|
| `loop-engineering` | Pattern/skill recommendation, cost estimate |
| `global_scraper` | Research discover |
| `playwright_vps` | Hard pages (on demand) |
| `harness` | Run state, trust memory |

## Denylist

- No auto-commit to `main`
- No execution of files under `unverified/` on WSL host
- No merge or deploy actions in Phase 1

## Maker-checker

Council agents verify research and plan; they are never the same agent that authored PLAN.md.

See [docs/LOOP.MD](docs/LOOP.MD) for full loop discipline.
