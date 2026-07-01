# HARNESS

## Single repository

This workspace is **one git repo**: [loop-engineeringHARNESS](https://github.com/gitchromium/loop-engineeringHARNESS) (loop-engineering patterns/tools + HARNESS orchestrator). VPS sync target is `/opt/harness` only. Build loop MCP with `./scripts/build-loop-mcp.sh`.

Agent harness, loop engineering, LLM ops, and eval — built as verifiable loops, not turn-by-turn prompts.

## VPS SSH (required for bootstrap/sync)

Default `ssh root@100.99.251.124` **hangs** on post-quantum key exchange over Tailscale. Always use the wrapper:

```bash
./scripts/verify-vps-ssh.sh          # pre-flight (<15s)
./scripts/vps-ssh.sh 'hostname'      # remote command
./scripts/vps-scp-sync.sh            # sync mirror (preferred; flock + scp)
./scripts/bootstrap-vps.sh           # full VPS scaffold
./scripts/vps_sync.sh                # rsync via global agent (one sync at a time)
```

**Do not run parallel rsync/scp** to the VPS (e.g. HARNESS + MG_project) — sessions stall 10+ min.

Kill stuck sessions: `pkill -f 'rsync.*100.99.251.124'`

See `~/infra/vps-sync-agent/docs/ROOT-CAUSE.md`.

## Phase 1 CLI

```bash
# From project root
./scripts/harness phase1 run --task "Your concept problem"
./scripts/harness phase1 status
./scripts/harness phase1 verify --run-id YYYYMMDD-xxxxxxxx
./scripts/harness phase1 approve --run-id YYYYMMDD-xxxxxxxx --tag

# Git branch + worktree per run
./scripts/phase1-new-run.sh "Your task"
```

See [docs/MCP-WIRING.md](docs/MCP-WIRING.md) for MCP servers (global_scraper, loop-engineering, harness).

## Phase 2 CLI

Requires Phase 1 `plan-approved` tag on the plan run id.

```bash
./scripts/harness phase2 execute --plan-run-id 20260701-4d103738 --task "Your execute task"
./scripts/harness phase2 verify --run-id 20260701-4d103738
./scripts/harness phase2 propose-pr --run-id 20260701-4d103738
./scripts/phase2-new-run.sh 20260701-4d103738 "Your execute task"

# Success checks
./scripts/harness validate
pytest tests/ -q
docker compose --profile local-dev config
```

Git lives on **WSL only**; VPS receives synced files (`.git/` excluded). Phase 2 worktrees are created on WSL.

## Architecture pillars

| Pillar | Directory | Role |
|---|---|---|
| Harness | `orchestrator/` | Agent runtime, tool calls, end-loop guardrails |
| Memory | `memory/` | Procedural, semantic, episodic stores |
| Loop | `docs/LOOP.MD` | Maker-checker, heartbeat, isolation rules |
| Eval / LLM Ops | `eval/` | Tracing, scoring, diagnosis, feedback loop |

## Workspace protocol

- **Control plane:** WSL Debian — edit here in Cursor (`WSL: Debian` window)
- **Runtime:** Cloudzy VPS at `/opt/harness/` — venv and services live here only
- **Sync:** `./scripts/vps_sync.sh` → `~/infra/vps-sync-agent`

See `AGENTS.md` and `~/.cursor/rules/vps-workspace-default.mdc`.

## Quick start

```bash
# WSL (control plane)
cd ~/dev-projects/HARNESS

# First-time VPS bootstrap (when VPS reachable)
./scripts/bootstrap-vps.sh

# Sync mirror → VPS
./scripts/vps_sync.sh

# Local Docker smoke test (WSL infra only — not project runtime)
docker compose --profile local-dev config
```

## Docs transferred from Windows seed

- `docs/LOOP.MD` — loop engineering rules (Boris Cherny et al.)
- `docs/sources/LOOP-HARNESS-transcript.txt` — harness / loop / LLM ops / eval overview