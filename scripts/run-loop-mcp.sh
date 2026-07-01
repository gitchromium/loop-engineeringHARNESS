#!/usr/bin/env bash
# Start loop-engineering MCP server (stdio).
# Prefers vendor/loop-engineering build; falls back to VPS via SSH if LOOP_MCP_VPS=1.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOOP_PROJECT_ROOT="${LOOP_PROJECT_ROOT:-$ROOT}"
LOOP_ENGINEERING_ROOT="${LOOP_ENGINEERING_ROOT:-$ROOT/vendor/loop-engineering}"
MCP_ENTRY="${LOOP_ENGINEERING_ROOT}/tools/mcp-server/dist/index.js"

if [[ "${LOOP_MCP_VPS:-0}" == "1" ]]; then
  VPS_SSH="${ROOT}/scripts/vps-ssh.sh"
  exec "$VPS_SSH" "LOOP_PROJECT_ROOT=/opt/harness node /opt/loop-engineering/tools/mcp-server/dist/index.js"
fi

if [[ ! -f "$MCP_ENTRY" ]]; then
  echo "loop-mcp: building vendor copy (first run)..." >&2
  "$ROOT/scripts/vendor-loop-engineering.sh" || {
    echo "ERROR: loop-mcp-server not built. Run scripts/vendor-loop-engineering.sh or set LOOP_MCP_VPS=1" >&2
    exit 1
  }
fi

export LOOP_PROJECT_ROOT
exec node "$MCP_ENTRY"
