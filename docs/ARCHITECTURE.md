# HARNESS Architecture

Four pillars from the harness framework (see `docs/sources/LOOP-HARNESS-transcript.txt`):

```mermaid
flowchart TB
  subgraph harness [Harness]
    OR[orchestrator/]
    TG[Tool calls + end-loop guardrails]
  end
  subgraph memory [Memory]
    PM[memory/procedural/]
    SM[memory/semantic/]
    EM[memory/episodic/]
  end
  subgraph loop [Loop Engineering]
    LD[docs/LOOP.MD]
  end
  subgraph eval [Eval / LLM Ops]
    EV[eval/]
    TR[Tracing + scoring + feedback]
  end
  User --> OR
  OR --> memory
  OR --> TG
  TG --> User
  OR --> EV
  EV --> OR
  LD -.-> OR
```

## Pillar → directory

| Pillar | Directory | Responsibility |
|---|---|---|
| **Harness** | `orchestrator/` | Agent runtime, memory retrieval, tool calls, stop conditions |
| **Memory** | `memory/*` | Procedural (how), semantic (facts), episodic (events) |
| **Loop** | `docs/LOOP.MD` | Maker-checker, heartbeat, isolation, token budget |
| **Eval** | `eval/` | Trace runs, score health, diagnose, feed improvements back |

This file is project-specific reference. Global scaffold rules live in `~/.cursor/rules/project-scaffold-default.mdc`.
