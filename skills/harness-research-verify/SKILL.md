---
name: harness-research-verify
description: Council rubric for Phase 1 verify-plan — filter noise before human gate.
---

# Harness Research Verify Skill

Council agents are **not** the planner. Spawn on `verify_plan` phase only.

## Checks

### SourceVerifier

- Every URL in PLAN exists in sources-index.md
- Trust tags match episodic JSONL
- No raw paths under `unverified/` embedded in PLAN (summaries only)
- Pass / fail + evidence path per source

### CompletenessJudge

- All 9 PLAN.md sections present
- pass1 and pass2 Q&A files exist with answers
- At least one file in PLAN-visuals/

### IntentAlignmentJudge

- Verifiable goal matches pass2 confirmation
- Ending scenario explicit
- User answers from pass1 reflected in problem statement

### ScopeJudge

- Phase 2 outline does not exceed intake constraints
- No execute actions marked as Phase 1 complete

### CostMonitor

- Count `source_fetch` events in episodic JSONL ≤ max_research_fetches
- Count `hermes_invoke` ≤ max_hermes_invocations

## Council brief format

Write `runs/{run-id}/03-verify-council/council-brief.md`:

```markdown
# Council Brief — {run_id}

## Summary
One paragraph: recommend approve / revise / reject

## Findings (high signal only)
| Agent | Result | Finding | Evidence |
...

## Filtered out (noise)
- ...

## Human action required
- [ ] Approve plan → harness phase1 approve
- [ ] Revise → return to plan phase
```

Orchestrator drops duplicate findings and "looks good" without evidence.
