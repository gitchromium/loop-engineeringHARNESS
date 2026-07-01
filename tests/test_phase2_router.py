"""Tests for Phase 2 router gate and flow."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from orchestrator.phase2_router import Phase2Router


def _seed_plan(tmp_path: Path, run_id: str) -> None:
    plan_dir = tmp_path / "runs" / run_id / "02-plan"
    plan_dir.mkdir(parents=True)
    (plan_dir / "PLAN.md").write_text("# PLAN\n\nApproved.\n", encoding="utf-8")
    reg_dir = tmp_path / "orchestrator" / "agents"
    reg_dir.mkdir(parents=True)
    (reg_dir / "registry.yaml").write_text(
        "pattern: harness-problem-solver\n"
        "agents:\n  implementer:\n    stage: phase2\n    phases: [execute]\n    default: active\n",
        encoding="utf-8",
    )


def test_execute_requires_plan_approved_tag(tmp_path: Path) -> None:
    run_id = "20260701-4d103738"
    _seed_plan(tmp_path, run_id)
    router = Phase2Router(tmp_path)
    with pytest.raises(PermissionError, match="plan-approved"):
        router.execute(run_id, "Implement phase2 CLI")


@patch("orchestrator.phase2_router.has_plan_approved_tag", return_value=True)
@patch("orchestrator.phase2_router.ensure_execute_branch")
def test_execute_creates_artifacts(mock_wt: object, _tag: object, tmp_path: Path) -> None:
    from orchestrator.worktree import WorktreeResult

    run_id = "20260701-4d103738"
    _seed_plan(tmp_path, run_id)
    mock_wt.return_value = WorktreeResult(
        branch=f"phase2/{run_id}-execute",
        path=tmp_path,
        created=True,
        message="test worktree",
    )
    router = Phase2Router(tmp_path)
    result = router.execute(run_id, "Implement phase2 CLI")
    assert result["run_id"] == run_id
    brief = tmp_path / "runs" / run_id / "04-execute" / "implementer-brief.md"
    assert brief.exists()
