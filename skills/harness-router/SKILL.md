---
name: harness-router
description: Decide when to fetch a loop-engineering skill, pattern, or harness resource via MCP during discover and plan phases.
---

# Harness Router Skill

Use when starting discover/plan or when the orchestrator is unsure which procedural knowledge to load.

## Decision tree

```
IF new task AND no active run in STATE.md:
  → loop_recommend_pattern(task_description)
  → IF high-confidence match: loop_get_pattern(id) — workflow hint only
  → ELSE: continue with harness-problem-solver pattern

IF in discover AND need research protocol:
  → loop_get_skill("loop-triage") OR read skills/harness-discover/SKILL.md

IF in plan AND need PLAN structure:
  → read skills/harness-plan/SKILL.md

IF in verify:
  → read skills/harness-research-verify/SKILL.md

IF need cost check:
  → loop_estimate_cost(pattern_id, "L1")
  → read loop://budget

IF resuming run:
  → harness_get_state (harness MCP) + loop_get_state
```

## Rules

- Fetch **minimum** context per turn — never load all patterns
- loop-engineering MCP is read-only
- Project-specific rules live in harness MCP and memory/procedural/
