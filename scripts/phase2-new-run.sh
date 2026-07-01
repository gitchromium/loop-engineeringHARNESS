#!/usr/bin/env bash
# Create git branch + worktree for Phase 2 execute.
# Usage: ./scripts/phase2-new-run.sh <plan-run-id> ["task description"]
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

PLAN_RUN_ID="${1:-}"
TASK="${2:-Phase 2 execute per approved PLAN}"

if [[ -z "$PLAN_RUN_ID" ]]; then
  echo "Usage: $0 <plan-run-id> [\"task\"]" >&2
  exit 1
fi

export PYTHONPATH="${ROOT}:${PYTHONPATH:-}"
python3 -m orchestrator.cli phase2 execute --plan-run-id "$PLAN_RUN_ID" --task "$TASK"
