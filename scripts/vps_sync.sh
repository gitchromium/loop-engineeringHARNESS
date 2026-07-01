#!/usr/bin/env bash
# HARNESS → VPS sync hook (calls global agent at ~/infra/vps-sync-agent)
set -euo pipefail

PROJECT_ID="harness"
AGENT_ROOT="${VPS_SYNC_AGENT_ROOT:-${HOME}/infra/vps-sync-agent}"
CLI="${AGENT_ROOT}/scripts/vps-sync"
CONFIG="${VPS_SYNC_CONFIG:-${AGENT_ROOT}/config/projects.json}"

if [[ ! -x "$CLI" ]]; then
  chmod +x "$CLI" 2>/dev/null || true
fi
if [[ ! -f "$CLI" ]]; then
  echo "vps-sync CLI not found at $CLI" >&2
  exit 1
fi

case "${1:-}" in
  --daemon)
    exec python3 "${AGENT_ROOT}/agent/daemon.py" --config "$CONFIG"
    ;;
  --dry-run)
    exec python3 "$CLI" --config "$CONFIG" run "$PROJECT_ID" --dry-run
    ;;
  --help|-h)
    cat <<EOF
Usage: $(basename "$0") [--dry-run | --daemon]

  (default)  Sync harness to VPS /opt/harness now
  --dry-run  Preview rsync without transferring
  --daemon   Background queue processor (all projects)

Global agent: ${AGENT_ROOT}
EOF
    exit 0
    ;;
  "")
    exec python3 "$CLI" --config "$CONFIG" run "$PROJECT_ID"
    ;;
  *)
    echo "Unknown option: $1 (try --help)" >&2
    exit 2
    ;;
esac
