# MCP wiring — HARNESS Phase 1

Cursor reads [`.cursor/mcp.json`](../.cursor/mcp.json). Secrets stay in `~/.hermes/.env` (never commit).

## Servers

| Server | Script | Purpose |
|--------|--------|---------|
| `global_scraper` | `~/.kimi/scripts/run-global-scraper-mcp.sh` | SearXNG + Playwright + Browserless research |
| `playwright_vps` | HTTP `100.99.251.124:3000` | Hard pages via VPS Playwright MCP |
| `loop-engineering` | `scripts/run-loop-mcp.sh` | Patterns, skills, budget, state lookup |
| `harness` | `scripts/run-harness-mcp.sh` | Phase 1 FSM, run artifacts, trust memory |

## loop-engineering MCP

**Single repo:** loop MCP ships in `tools/mcp-server/` (same tree as HARNESS + loop-engineering fork).

**Build once** (WSL or VPS after sync):

```bash
./scripts/build-loop-mcp.sh
```

(`scripts/vendor-loop-engineering.sh` is a thin alias for the same build.)

**VPS runtime:** `/opt/harness/tools/mcp-server/dist/` — no separate `/opt/loop-engineering` clone.

**VPS fallback** (run MCP over SSH from WSL when local node build is skipped):

```bash
LOOP_MCP_VPS=1 ./scripts/run-loop-mcp.sh
```

Set `LOOP_PROJECT_ROOT` to the repo root (`/opt/harness` on VPS, `~/dev-projects/HARNESS` on WSL).

## Hermes research

Phase 1 CLI invokes Hermes for research jobs when `HERMES_BIN` is set (default: `hermes` on PATH with venv active). Hermes uses the same `global_scraper` stack documented in `~/infra/SCRAPING-CONFIG.md`.

## Unverified isolation

Scraped raw content goes to `unverified/research-cache/{run-id}/` only. Inspect with:

```bash
docker compose --profile unverified run --rm unverified-sandbox
```

See `~/infra/UNVERIFIED-ISOLATION.md`.
