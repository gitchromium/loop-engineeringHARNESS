#!/usr/bin/env bash
# HARNESS Phase 1 MCP server (stdio) — workflow state and trust-tagged memory resources.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
HARNESS_PROJECT_ROOT="${HARNESS_PROJECT_ROOT:-$ROOT}"
export HARNESS_PROJECT_ROOT
export PYTHONPATH="${HARNESS_PROJECT_ROOT}:${PYTHONPATH:-}"

exec python3 -m orchestrator.mcp_server
