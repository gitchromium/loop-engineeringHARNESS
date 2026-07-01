---
name: harness-router
description: Decide when to fetch a loop-engineering skill, pattern, or harness resource via MCP. Routes by stage (phase1 vs phase2) per loop_spec.
---

# Harness Router Skill

Use when starting a run or when the orchestrator is unsure which procedural knowledge to load.

**Source of truth:** [docs/SOURCE-OF-TRUTH.md](../../docs/SOURCE-OF-TRUTH.md) → `orchestrator/loop_spec.py`

## Decision tree

```
READ STATE.md stage + phase

IF stage is empty OR phase1:
  IF new task AND no active run:
    → loop_recommend_pattern(task)
    → IF match: loop_get_pattern(id) — hint only
    → ELSE: harness-problem-solver pattern

  IF phase discover:
    → skills/harness-discover/SKILL.md

  IF phase plan:
    → skills/harness-plan/SKILL.md

  IF phase verify_plan:
    → skills/harness-research-verify/SKILL.md

IF stage is phase2:
  IF phase execute:
    → skills/harness-execute/SKILL.md

  IF phase verify_implement OR awaiting_merge:
    → skills/harness-verify-implement/SKILL.md

IF need cost check:
  → loop_estimate_cost(pattern_id, mode)
  → read loop-budget.md (stage-specific section)

IF resuming run:
  → harness_get_state + loop_get_state
```

## Rules

- Fetch **minimum** context per turn
- loop-engineering MCP is read-only
- Phase 2 implementer session ≠ verifier council session (maker-checker)
- Project rules live in harness MCP and `memory/procedural/`
