#!/usr/bin/env bash
# Vendor loop-engineering for local WSL MCP (read-only reference; VPS canonical at /opt/loop-engineering).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENDOR="${LOOP_ENGINEERING_ROOT:-$ROOT/vendor/loop-engineering}"
TAG="${LOOP_ENGINEERING_TAG:-v1.5.0}"

mkdir -p "$(dirname "$VENDOR")"

if [[ ! -d "$VENDOR/.git" ]]; then
  git clone --depth 1 --branch "$TAG" https://github.com/cobusgreyling/loop-engineering.git "$VENDOR" \
    || git clone https://github.com/cobusgreyling/loop-engineering.git "$VENDOR"
fi

cd "$VENDOR"
git fetch --tags --depth 1 2>/dev/null || true
git checkout "$TAG" 2>/dev/null || echo "WARN: tag $TAG not found; using current branch"

if ! command -v node >/dev/null 2>&1; then
  echo "ERROR: node required to build loop-mcp-server" >&2
  exit 1
fi

cd tools/mcp-server
npm ci
npm run build
echo "Built: $VENDOR/tools/mcp-server/dist/index.js"
