# Pattern: Harness Problem Solver (Phase 1)

**ID:** `harness-problem-solver`
**Goal:** Transform a concept problem into a human-approved PLAN with verified research
**Cadence:** manual
**Risk:** low (Phase 1 — no code execution)
**Week one mode:** L1

## Phases (Phase 1 subset)

| Phase | Output | End condition |
|-------|--------|---------------|
| discover | `runs/{id}/01-discover/research-log.md`, `sources-index.md` | Research brief complete or budget hit |
| plan | `runs/{id}/02-plan/PLAN.md`, `PLAN-visuals/`, Q&A passes | Two-pass Q&A done; PLAN draft complete |
| verify-plan | `runs/{id}/03-verify-council/council-brief.md` | Council pass + human approval |

## Human gates

- Ending scenario confirmed in pass 2 Q&A
- Council brief reviewed before `plan-approved` tag
- Unverified sources summarized only — never raw in PLAN

## Skills

- `harness-router` — MCP fetch decisions
- `harness-discover` — research + trust tagging
- `harness-plan` — PLAN template + Q&A
- `harness-research-verify` — council rubric

## State

- `STATE.md` — active run
- `memory/episodic/{run-id}.jsonl` — event trace

## Phase 2 (out of scope here)

execute → verify-implement → improve
