---
name: harness-verify-implement
description: Verifier council rubric for Phase 2 verify_implement — maker-checker, not the implementer.
---

# Harness Verify Implement Skill

Council agents are **not** the implementer. Spawn on `verify_implement` phase only.

## Checks (source: patterns/harness-problem-solver.md + docs/LOOP.MD rule III)

### CorrectnessVerifier

- `pytest tests/` passes (verifiable goal)
- `docker compose --profile local-dev config` valid
- Evidence paths in council brief

### Phase2ScopeJudge

- `runs/{id}/04-execute/implementer-brief.md` exists
- Changes align with approved `runs/{id}/02-plan/PLAN.md`
- No scope beyond PLAN execution outline

### SecurityCouncil

- No `.env` or inline secrets in diff
- Auth/payment paths flagged for human gate

## Council brief

Write `runs/{run-id}/05-verify-council/council-brief.md` and score to `eval/scores/{run-id}.json`.

## Human gate

- Recommend **proceed_pr** only when all checks pass
- Human merges draft PR manually — never auto-merge
