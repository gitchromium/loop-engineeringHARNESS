#!/usr/bin/env bash
# Create git branch + optional worktree for a Phase 1 run.
# Usage: ./scripts/phase1-new-run.sh "task description"
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

TASK="${1:-}"
if [[ -z "$TASK" ]]; then
  echo "Usage: $0 \"task description\"" >&2
  exit 1
fi

if ! git rev-parse --git-dir >/dev/null 2>&1; then
  echo "WARN: not a git repo — skipping branch/worktree (artifacts still created by harness CLI)"
  exit 0
fi

TS="$(date -u +%Y%m%d)"
SHORT="$(python3 -c 'import uuid; print(uuid.uuid4().hex[:8])')"
RUN_ID="${TS}-${SHORT}"
BRANCH="phase1/${RUN_ID}-discover-plan"
WORKTREE_DIR="${HARNESS_WORKTREE_ROOT:-$ROOT/../harness-run-${RUN_ID}}"

git branch "$BRANCH" 2>/dev/null || git checkout -b "$BRANCH"
git worktree add "$WORKTREE_DIR" "$BRANCH" 2>/dev/null || {
  echo "Worktree exists or failed — continuing on branch $BRANCH in $ROOT"
}

echo "run_id=$RUN_ID"
echo "branch=$BRANCH"
echo "worktree=$WORKTREE_DIR"
echo "Next: PYTHONPATH=$ROOT python3 -m orchestrator.cli phase1 run --task \"$TASK\" --branch \"$BRANCH\""
