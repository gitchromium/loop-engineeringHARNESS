"""Tests for Phase 2 council checks."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from orchestrator.phase2_council import (
    check_scope,
    check_security,
    merge_phase2_brief,
    run_phase2_council,
)


def test_check_scope_missing_execute(tmp_path: Path) -> None:
    run_id = "test-run"
    plan_dir = tmp_path / "runs" / run_id / "02-plan"
    plan_dir.mkdir(parents=True)
    (plan_dir / "PLAN.md").write_text("# PLAN\n", encoding="utf-8")
    result, msg = check_scope(tmp_path, run_id)
    assert result == "fail"
    assert "04-execute" in msg


def test_check_scope_ok(tmp_path: Path) -> None:
    run_id = "test-run"
    plan_dir = tmp_path / "runs" / run_id / "02-plan"
    exec_dir = tmp_path / "runs" / run_id / "04-execute"
    plan_dir.mkdir(parents=True)
    exec_dir.mkdir(parents=True)
    (plan_dir / "PLAN.md").write_text("# PLAN\n", encoding="utf-8")
    (exec_dir / "implementer-brief.md").write_text("# brief\n", encoding="utf-8")
    result, _ = check_scope(tmp_path, run_id)
    assert result == "pass"


def test_check_security_passes_clean_tree(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# ok\n", encoding="utf-8")
    result, _ = check_security(tmp_path)
    assert result == "pass"


def test_merge_phase2_brief_recommends_proceed() -> None:
    findings = [{"agent": "a", "result": "pass", "finding": "ok", "evidence": "x"}]
    brief = merge_phase2_brief("run-1", findings)
    assert "proceed_pr" in brief


@patch("orchestrator.phase2_council.run_pytest", return_value=("pass", "1 passed"))
@patch("orchestrator.phase2_council.run_docker_config", return_value=("pass", "ok"))
@patch("orchestrator.phase2_council.check_security", return_value=("pass", "ok"))
def test_run_phase2_council_all_pass(
    _sec: object,
    _docker: object,
    _pytest: object,
    tmp_path: Path,
) -> None:
    run_id = "test-run"
    plan_dir = tmp_path / "runs" / run_id / "02-plan"
    exec_dir = tmp_path / "runs" / run_id / "04-execute"
    plan_dir.mkdir(parents=True)
    exec_dir.mkdir(parents=True)
    (plan_dir / "PLAN.md").write_text("# PLAN\n", encoding="utf-8")
    (exec_dir / "implementer-brief.md").write_text("# brief\n", encoding="utf-8")
    findings, brief = run_phase2_council(tmp_path, run_id)
    assert all(f["result"] == "pass" for f in findings)
    assert "proceed_pr" in brief
