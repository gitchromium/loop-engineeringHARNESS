"""Git worktree helpers for Phase 2 execute."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class WorktreeResult:
    branch: str
    path: Path
    created: bool
    message: str


def _git_ok(cwd: Path) -> bool:
    r = subprocess.run(
        ["git", "rev-parse", "--git-dir"],
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    return r.returncode == 0


def ensure_execute_branch(
    root: Path,
    plan_run_id: str,
    worktree_root: Path | None = None,
) -> WorktreeResult:
    """Create phase2/{plan_run_id}-execute branch and optional worktree."""
    branch = f"phase2/{plan_run_id}-execute"
    wt_root = worktree_root or (root.parent / f"harness-exec-{plan_run_id}")
    wt_path = wt_root.resolve()

    if not _git_ok(root):
        return WorktreeResult(
            branch=branch,
            path=wt_path,
            created=False,
            message="not a git repo — execute on main tree only",
        )

    subprocess.run(["git", "branch", branch], cwd=root, capture_output=True, check=False)
    if wt_path.exists() and any(wt_path.iterdir()):
        return WorktreeResult(
            branch=branch,
            path=wt_path,
            created=False,
            message="worktree path already exists",
        )

    wt_path.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(
        ["git", "worktree", "add", str(wt_path), branch],
        cwd=root,
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        subprocess.run(["git", "checkout", "-b", branch], cwd=root, capture_output=True, check=False)
        return WorktreeResult(
            branch=branch,
            path=root,
            created=True,
            message=f"worktree add failed ({r.stderr.strip()}); using repo root on {branch}",
        )

    return WorktreeResult(
        branch=branch,
        path=wt_path,
        created=True,
        message=f"worktree at {wt_path}",
    )


from orchestrator.loop_spec import plan_approved_tag


def has_plan_approved_tag(root: Path, plan_run_id: str) -> bool:
    if not _git_ok(root):
        return False
    tag = plan_approved_tag(plan_run_id)
    r = subprocess.run(
        ["git", "rev-parse", tag],
        cwd=root,
        capture_output=True,
        text=True,
    )
    return r.returncode == 0
