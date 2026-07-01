---
name: harness-plan
description: PLAN.md template and two-pass Q&A rules for Phase 1 plan phase.
---

# Harness Plan Skill

## Two-pass Q&A (mandatory)

### Pass 1 — Clarifying questions

Write `runs/{run-id}/02-plan/pass1-questions.md`:

- List 5–10 specific questions about scope, constraints, success criteria, exclusions
- Wait for user answers in `pass1-answers.md` (user or Cursor agent fills)

### Pass 2 — Ending scenario confirmation

Write `runs/{run-id}/02-plan/pass2-questions.md`:

- Restate understood problem in one paragraph
- Confirm **ending scenario** (what "done" looks like for Phase 2 — report vs implement vs PR-only)
- Confirm verifiable goal string
- List assumptions; ask user to confirm or correct

**Do not finalize PLAN.md until pass 2 is answered.**

## PLAN.md sections (all required)

1. Problem statement (post Q&A)
2. Verifiable goal (checker-grade)
3. Ending scenario
4. Research summary (cited sources with trust tags)
5. Phase 2 execution outline (not executed in Phase 1)
6. Agent / skill / MCP manifest for Phase 2
7. Human gates list
8. Visuals (links to PLAN-visuals/)
9. Open questions (must be empty before verify)

## Visual planner

Create under `runs/{run-id}/02-plan/PLAN-visuals/`:

- `phase-flow.mmd` — discover → plan → execute → verify → improve
- `agent-roster.mmd` — Phase 2 agents and idle/on_demand states
- `architecture.mmd` — system context for the solution

Use Mermaid syntax; reference from PLAN.md.

## Verifiable goal examples

- Bad: "Fix auth"
- Good: "All tests in tests/auth/ pass; ruff clean; diff limited to orchestrator/auth/"
