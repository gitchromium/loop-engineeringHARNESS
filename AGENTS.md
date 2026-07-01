# HARNESS — Agent Instructions

## Purpose

Build an AI agent harness: memory + loops + eval. Follow `docs/LOOP.MD` for all loop design.

**Repo:** `gitchromium/loop-engineeringHARNESS` — loop-engineering fork + HARNESS runtime in one tree.

## Environment

| Layer | Location |
|---|---|
| Edit / sync mirror | `~/dev-projects/HARNESS` (WSL) |
| Runtime + venv | `/opt/harness/` (VPS `100.99.251.124`) |
| Loop MCP | `tools/mcp-server/` in this repo (not a separate clone) |
| Orchestration | Hermes on WSL host (`~/.hermes/`) — not containerized |

## Docker rules (from `~/infra/.cursorrules`)

- Remote services run in Docker on VPS with `--profile vps-prod`
- WSL uses `--profile local-dev` for smoke tests only
- Tiered networks: `public_outbound`, `internal_processing`, `database_backend`
- DB hostname is `postgres`, never `localhost`
- Secrets in `.env` only — never commit
- Unverified third-party code: profile `unverified`, never on WSL host

## Loop rules (mandatory)

1. Goals must be verifiable (tests pass, lint clean, metric threshold)
2. Maker-checker split — evaluator is not the builder
3. Token budget and turn limits before unattended runs
4. One agent per git worktree for parallel work
5. Lessons go into this file or `memory/procedural/` — not chat-only

## Source of truth (read before changing phases)

| Priority | Path |
|----------|------|
| 1 | `docs/LOOP.MD` |
| 2 | `patterns/harness-problem-solver.md` |
| 3 | `LOOP.md`, `loop-budget.md` |
| 4 | `orchestrator/loop_spec.py` (code mirror) |
| 5 | `docs/SOURCE-OF-TRUTH.md` (full hierarchy) |

Run `./scripts/harness validate` after changing registry, phases, or gates.

## Project-specific content

- Loop discipline: `docs/LOOP.MD`
- Harness architecture reference: `docs/sources/LOOP-HARNESS-transcript.txt`

---

## loop-engineering upstream (this repo also contains)

Patterns, starters, `tools/loop-audit`, `tools/loop-init`, daily-triage workflows. See root `LOOP.md` (upstream section) and `CONTRIBUTING.md`. CI runs validate-patterns + audit on push/PR.
