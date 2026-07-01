#!/usr/bin/env bash
# Build loop-engineering MCP from in-repo tools/mcp-server (single-repo model).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MCP_DIR="${LOOP_MCP_DIR:-$ROOT/tools/mcp-server}"

if [[ ! -f "$MCP_DIR/package.json" ]]; then
  echo "ERROR: missing $MCP_DIR/package.json — sync full loop-engineeringHARNESS tree" >&2
  exit 1
fi

if ! command -v node >/dev/null 2>&1; then
  echo "ERROR: node required to build loop-mcp-server" >&2
  exit 1
fi

cd "$MCP_DIR"
npm ci 2>/dev/null || npm install
npm run build
echo "Built: $MCP_DIR/dist/index.js"
