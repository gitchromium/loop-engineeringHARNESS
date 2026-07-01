#!/usr/bin/env bash
# Start loop-engineering MCP server (stdio) from in-repo tools/mcp-server.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOOP_PROJECT_ROOT="${LOOP_PROJECT_ROOT:-$ROOT}"
MCP_DIR="${LOOP_MCP_DIR:-$ROOT/tools/mcp-server}"
MCP_ENTRY="${MCP_DIR}/dist/index.js"

if [[ "${LOOP_MCP_VPS:-0}" == "1" ]]; then
  VPS_SSH="${ROOT}/scripts/vps-ssh.sh"
  exec "$VPS_SSH" "LOOP_PROJECT_ROOT=/opt/harness node /opt/harness/tools/mcp-server/dist/index.js"
fi

if [[ ! -f "$MCP_ENTRY" ]]; then
  echo "loop-mcp: building in-repo copy (first run)..." >&2
  "$ROOT/scripts/build-loop-mcp.sh" || {
    echo "ERROR: loop-mcp-server not built. Run scripts/build-loop-mcp.sh or set LOOP_MCP_VPS=1" >&2
    exit 1
  }
fi

export LOOP_PROJECT_ROOT
exec node "$MCP_ENTRY"
