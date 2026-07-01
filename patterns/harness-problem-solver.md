# Pattern: Harness Problem Solver

**ID:** `harness-problem-solver` (canonical — must match `orchestrator/loop_spec.py` and `registry.yaml`)
**Goal:** Concept problem → verified research → approved PLAN → executed change with checker evidence
**Cadence:** manual
**Risk:** low (Phase 1) → medium (Phase 2 execute)
**Week one mode:** L1 (Phase 1) → L2 (Phase 2 with human merge gate)

See [docs/SOURCE-OF-TRUTH.md](../docs/SOURCE-OF-TRUTH.md) for authority hierarchy.

## Phase 1 — discover, plan, verify_plan

| Phase | Output | End condition |
|-------|--------|---------------|
| intake | `runs/{id}/00-intake.md` | Task + constraints recorded |
| discover | `runs/{id}/01-discover/research-log.md`, `sources-index.md` | Research brief complete or budget hit |
| plan | `runs/{id}/02-plan/PLAN.md`, `PLAN-visuals/`, Q&A passes | Two-pass Q&A done; PLAN draft complete |
| verify_plan | `runs/{id}/03-verify-council/council-brief.md` | Council pass + human approval |
| approved | git tag `phase1/{id}/plan-approved` | Gate for Phase 2 |

## Phase 2 — execute, verify_implement, improve

| Phase | Output | End condition |
|-------|--------|---------------|
| execute | `runs/{id}/04-execute/`, worktree on `phase2/{id}-execute` | Implementer completes scoped work |
| verify_implement | `runs/{id}/05-verify-council/council-brief.md`, `eval/scores/{id}.json` | pytest + docker config pass; checker ≠ maker |
| awaiting_merge | draft PR or `pr-proposal.md` | Human reviews council evidence |
| merged | PR merged manually | Lesson recorded to procedural memory |

## Human gates

- Ending scenario confirmed in pass 2 Q&A (Phase 1)
- Council brief reviewed before `plan-approved` tag (Phase 1)
- Unverified sources summarized only — never raw in PLAN (Phase 1)
- Draft PR review before merge — no auto-merge (Phase 2)
- Security/auth path changes → explicit sign-off (both stages)

## Skills

| Stage | Skills |
|-------|--------|
| Phase 1 | `harness-router`, `harness-discover`, `harness-plan`, `harness-research-verify` |
| Phase 2 | `harness-router`, `harness-execute`, `harness-verify-implement` |

## State

- `STATE.md` — active run (`stage`, `phase`, `pending_human_gate`)
- `memory/episodic/{run-id}.jsonl` — event trace
- `memory/procedural/` — lessons on approve / merge

## Maker-checker

Council agents verify research/plan (Phase 1) and implementation (Phase 2). They are never the agent that authored the deliverable under review.
