"""Tests for Phase 2 worktree helpers."""

from __future__ import annotations

from pathlib import Path

from orchestrator.worktree import ensure_execute_branch, has_plan_approved_tag


def test_has_plan_approved_tag_false_without_git(tmp_path: Path) -> None:
    assert has_plan_approved_tag(tmp_path, "20260701-test") is False


def test_ensure_execute_branch_no_git(tmp_path: Path) -> None:
    result = ensure_execute_branch(tmp_path, "20260701-test")
    assert result.branch == "phase2/20260701-test-execute"
    assert result.created is False
    assert "not a git repo" in result.message
