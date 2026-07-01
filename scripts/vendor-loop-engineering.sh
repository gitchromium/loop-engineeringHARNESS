#!/usr/bin/env bash
# Deprecated name — builds loop MCP from this repo (no vendor/ clone).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec "$ROOT/scripts/build-loop-mcp.sh" "$@"
