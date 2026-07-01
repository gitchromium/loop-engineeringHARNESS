"""HARNESS loop specification — single source of truth for phases, gates, and artifacts.

Authority hierarchy (highest first):
  1. docs/LOOP.MD — loop engineering rules (maker-checker, budget, isolation)
  2. patterns/harness-problem-solver.md — phase outputs and end conditions
  3. LOOP.md — project MCP allowlist, human gates, mode
  4. loop-budget.md — numeric caps per stage
  5. orchestrator/agents/registry.yaml — agent roster (must match stages here)
  6. skills/harness-*/SKILL.md — procedural detail per stage

Code must import from this module; do not duplicate phase names or artifact paths elsewhere.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

PATTERN_ID = "harness-problem-solver"

# --- Stage definitions (align with patterns/harness-problem-solver.md) ---

PHASE1_PHASES = ("intake", "discover", "plan", "verify_plan", "approved", "abandoned")
PHASE2_PHASES = ("execute", "verify_implement", "awaiting_merge", "merged", "abandoned")

# Legacy alias: old runs used "verify" for Phase 1 council
PHASE1_PHASE_ALIASES = {"verify": "verify_plan"}


@dataclass(frozen=True)
class StageSpec:
    id: str
    phases: tuple[str, ...]
    council_dir: str  # suffix under runs/{id}/
    plan_gate_tag: str | None  # git tag template with {run_id}


STAGES: dict[str, StageSpec] = {
    "phase1": StageSpec(
        id="phase1",
        phases=PHASE1_PHASES,
        council_dir="03-verify-council",
        plan_gate_tag="phase1/{run_id}/plan-approved",
    ),
    "phase2": StageSpec(
        id="phase2",
        phases=PHASE2_PHASES,
        council_dir="05-verify-council",
        plan_gate_tag=None,
    ),
}


def normalize_phase(stage: str, phase: str) -> str:
    """Map legacy phase names to canonical ids."""
    if stage == "phase1" and phase in PHASE1_PHASE_ALIASES:
        return PHASE1_PHASE_ALIASES[phase]
    return phase


def plan_approved_tag(run_id: str) -> str:
    return STAGES["phase1"].plan_gate_tag.format(run_id=run_id)


def artifact_table(stage: str, run_id: str) -> str:
    rows = ["| Path | Description |", "|------|-------------|"]
    if stage == "phase1":
        rows.extend(
            [
                f"| runs/{run_id}/00-intake.md | Intake |",
                f"| runs/{run_id}/01-discover/ | Research |",
                f"| runs/{run_id}/02-plan/PLAN.md | Plan deliverable |",
                f"| runs/{run_id}/03-verify-council/ | Plan council |",
                f"| memory/episodic/{run_id}.jsonl | Event trace |",
            ]
        )
    else:
        rows.extend(
            [
                f"| runs/{run_id}/02-plan/PLAN.md | Approved plan (Phase 1) |",
                f"| runs/{run_id}/04-execute/ | Execute artifacts |",
                f"| runs/{run_id}/05-verify-council/ | Implement council |",
                f"| eval/scores/{run_id}.json | Eval score |",
                f"| memory/episodic/{run_id}.jsonl | Event trace |",
            ]
        )
    return "\n".join(rows)


def load_registry(root: Path) -> dict:
    import yaml

    path = root / "orchestrator" / "agents" / "registry.yaml"
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if data.get("pattern") != PATTERN_ID:
        raise ValueError(
            f"registry pattern must be {PATTERN_ID!r}, got {data.get('pattern')!r}"
        )
    return data


def agent_status_rows(registry: dict, stage: str, phase: str) -> list[tuple[str, str, str]]:
    """Agents for one stage+phase only (maker-checker isolation in STATE.md)."""
    phase = normalize_phase(stage, phase)
    rows: list[tuple[str, str, str]] = []
    for name, cfg in registry.get("agents", {}).items():
        agent_stage = cfg.get("stage", "phase1")
        if agent_stage != stage:
            continue
        phases = cfg.get("phases", [])
        if phase not in phases and "all" not in phases:
            continue
        active_phases = ", ".join(phases)
        default = cfg.get("default", "idle")
        if phase in phases:
            status = "active" if default == "active" else default
        elif default == "active":
            status = "active"
        else:
            status = "idle"
        rows.append((name, active_phases, status))
    return rows


def validate_registry(registry: dict) -> list[str]:
    """Return list of alignment errors (empty = ok)."""
    errors: list[str] = []
    if registry.get("pattern") != PATTERN_ID:
        errors.append(f"pattern must be {PATTERN_ID}")
    for name, cfg in registry.get("agents", {}).items():
        stage = cfg.get("stage", "phase1")
        if stage not in STAGES:
            errors.append(f"agent {name}: unknown stage {stage!r}")
            continue
        for ph in cfg.get("phases", []):
            if ph == "all":
                continue
            canonical = normalize_phase(stage, ph)
            if canonical not in STAGES[stage].phases:
                errors.append(f"agent {name}: phase {ph!r} not in {stage} spec")
    return errors


def validate_project(root: Path) -> list[str]:
    """Check repo files against loop_spec."""
    errors: list[str] = []
    for rel in ("docs/LOOP.MD", "LOOP.md", "loop-budget.md", f"patterns/{PATTERN_ID}.md"):
        if not (root / rel).exists():
            errors.append(f"missing source-of-truth file: {rel}")
    try:
        reg = load_registry(root)
        errors.extend(validate_registry(reg))
    except (FileNotFoundError, ValueError) as exc:
        errors.append(str(exc))
    return errors
