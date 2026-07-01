# Source of Truth — HARNESS

How phases, gates, and code stay aligned. **When in doubt, higher rows win.**

| Priority | Document / module | Governs |
|----------|-------------------|---------|
| 1 | [docs/LOOP.MD](LOOP.MD) | Loop engineering: verifiable goals, maker-checker, isolation, budget, memory |
| 2 | [patterns/harness-problem-solver.md](../patterns/harness-problem-solver.md) | Phase outputs, end conditions, skills list |
| 3 | [LOOP.md](../LOOP.md) | Project mode, MCP allowlist, human gates |
| 4 | [loop-budget.md](../loop-budget.md) | Numeric caps per stage |
| 5 | [orchestrator/loop_spec.py](../orchestrator/loop_spec.py) | **Code mirror** of stages, phases, artifact paths, gates |
| 6 | [orchestrator/agents/registry.yaml](../orchestrator/agents/registry.yaml) | Agent roster (`stage` + `phases` must match `loop_spec`) |
| 7 | [skills/harness-*/SKILL.md](../skills/) | Procedural detail per stage |

## Stage flow (canonical)

```mermaid
flowchart LR
  subgraph p1 [Phase1]
    intake --> discover --> plan --> verify_plan --> approved
  end
  approved -->|"git tag plan-approved"| execute
  subgraph p2 [Phase2]
    execute --> verify_implement --> awaiting_merge --> merged
  end
```

| Stage | Phases | Council dir | Gate |
|-------|--------|-------------|------|
| phase1 | intake → discover → plan → verify_plan → approved | `runs/{id}/03-verify-council/` | Human approve + `phase1/{id}/plan-approved` tag |
| phase2 | execute → verify_implement → awaiting_merge → merged | `runs/{id}/05-verify-council/` | Draft PR + human merge (no auto-merge) |

## Validation

```bash
./scripts/harness validate   # checks registry + required docs vs loop_spec
```


## Single-repo model

- **GitHub:** [gitchromium/loop-engineeringHARNESS](https://github.com/gitchromium/loop-engineeringHARNESS) — fork of loop-engineering plus HARNESS runtime (`orchestrator/`, `runs/`, `memory/`, `eval/`).
- **loop MCP:** `tools/mcp-server/` in this repo (not a second clone under `vendor/` or `/opt/loop-engineering`).
- **VPS:** `/opt/harness` receives rsync from WSL; Python venv on VPS; optional `npm run build` in `tools/mcp-server/`.

## Git placement

- **WSL** (`~/dev-projects/HARNESS`): git repo, branches, tags, worktrees
- **VPS** (`/opt/harness`): synced files only — `.git/` excluded from rsync

## LOOP.MD rules mapped to HARNESS

| LOOP.MD rule | HARNESS enforcement |
|--------------|---------------------|
| II. Verifiable goal | PLAN.md + pytest / docker config in Phase 2 council |
| III. Maker-checker | Separate council agents; implementer ≠ verifier |
| V. Isolate agents | `git worktree` per Phase 2 execute (`scripts/phase2-new-run.sh`) |
| VI. Externalize memory | `memory/procedural/`, lessons on approve |
| VII. Let loop act | Draft PR via `harness phase2 propose-pr` |
| VIII. Token bill | `loop-budget.md` + CostMonitor / turn caps |
