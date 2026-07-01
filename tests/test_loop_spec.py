"""Tests for loop_spec source of truth."""

from __future__ import annotations

from pathlib import Path

from orchestrator.loop_spec import (
    PATTERN_ID,
    STAGES,
    agent_status_rows,
    load_registry,
    normalize_phase,
    plan_approved_tag,
    validate_project,
    validate_registry,
)


def test_plan_approved_tag_format() -> None:
    assert plan_approved_tag("20260701-abc") == "phase1/20260701-abc/plan-approved"


def test_normalize_legacy_verify_phase() -> None:
    assert normalize_phase("phase1", "verify") == "verify_plan"


def test_registry_matches_loop_spec(project_root: Path | None = None) -> None:
    root = project_root or Path(__file__).resolve().parent.parent
    reg = load_registry(root)
    assert reg["pattern"] == PATTERN_ID
    assert validate_registry(reg) == []


def test_validate_project_ok() -> None:
    root = Path(__file__).resolve().parent.parent
    errors = validate_project(root)
    assert errors == [], f"alignment errors: {errors}"


def test_agent_status_rows_stage_isolation() -> None:
    root = Path(__file__).resolve().parent.parent
    reg = load_registry(root)
    p2_rows = agent_status_rows(reg, "phase2", "verify_implement")
    names = {r[0] for r in p2_rows}
    assert "router_orchestrator" not in names
    assert "correctness_verifier" in names
    assert "source_verifier" not in names


def test_stage_phases_defined() -> None:
    assert "verify_plan" in STAGES["phase1"].phases
    assert "verify_implement" in STAGES["phase2"].phases
