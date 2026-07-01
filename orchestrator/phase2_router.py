"""Phase 2 finite-state machine — execute, verify_implement, propose PR."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from orchestrator.episodic import append_event
from orchestrator.loop_spec import STAGES, agent_status_rows, artifact_table, load_registry, plan_approved_tag
from orchestrator.phase2_council import run_phase2_council
from orchestrator.pr_flow import propose_draft_pr
from orchestrator.state import append_run_log, read_state, write_state
from orchestrator.worktree import ensure_execute_branch, has_plan_approved_tag
from eval.score import score_run


def init_execute_dirs(root: Path, run_id: str, task: str, branch: str, worktree: str) -> Path:
    execute_dir = root / "runs" / run_id / "04-execute"
    verify_dir = root / "runs" / run_id / STAGES["phase2"].council_dir
    execute_dir.mkdir(parents=True, exist_ok=True)
    verify_dir.mkdir(parents=True, exist_ok=True)

    brief = execute_dir / "implementer-brief.md"
    brief.write_text(
        f"# Implementer Brief — {run_id}\n\n"
        f"**Task:** {task}\n\n"
        f"**Branch:** {branch}\n\n"
        f"**Worktree:** {worktree}\n\n"
        f"**Started:** {datetime.now(timezone.utc).isoformat()}\n\n"
        "## Scope\n\n"
        "Implement changes in the execute worktree. Maker only — verifier council runs separately.\n\n"
        "## Acceptance (from patterns/harness-problem-solver.md)\n\n"
        "- `pytest tests/` passes\n"
        "- `docker compose --profile local-dev config` valid\n"
        "- Draft PR opened with council evidence\n",
        encoding="utf-8",
    )

    execute_log = execute_dir / "EXECUTE.md"
    execute_log.write_text(
        f"# Execute log — {run_id}\n\n"
        f"| Step | Status |\n|------|--------|\n"
        f"| worktree | {worktree} |\n"
        f"| implementer | pending |\n"
        f"| verify_implement | pending |\n"
        f"| draft PR | pending |\n",
        encoding="utf-8",
    )
    return execute_dir


def update_execute_log(root: Path, run_id: str, **steps: str) -> None:
    path = root / "runs" / run_id / "04-execute" / "EXECUTE.md"
    if not path.exists():
        return
    labels = {
        "worktree": "worktree",
        "implementer": "implementer",
        "verify_implement": "verify_implement",
        "draft_pr": "draft PR",
    }
    lines = [f"# Execute log — {run_id}", "", "| Step | Status |", "|------|--------|"]
    for key, label in labels.items():
        status = steps.get(key, "pending")
        lines.append(f"| {label} | {status} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def update_phase2_state(
    root: Path,
    run_id: str,
    branch: str,
    phase: str,
    status: str,
    task: str,
    pending_gate: str = "none",
) -> None:
    registry = load_registry(root)
    rows = agent_status_rows(registry, "phase2", phase)
    write_state(
        root,
        {
            "stage": "phase2",
            "run_id": run_id,
            "branch": branch,
            "phase": phase,
            "status": status,
            "task": task.replace("|", "\\|"),
            "started_at": datetime.now(timezone.utc).isoformat(),
            "pending_human_gate": pending_gate,
            "artifacts_table": artifact_table("phase2", run_id),
            "agent_table": "",
            "notes": f"Phase 2 run {run_id} — phase `{phase}`.",
        },
        agent_rows=rows,
    )


class Phase2Router:
    def __init__(self, root: Path):
        self.root = root

    def _require_plan(self, plan_run_id: str) -> Path:
        plan_path = self.root / "runs" / plan_run_id / "02-plan" / "PLAN.md"
        if not plan_path.exists():
            raise FileNotFoundError(f"Approved PLAN missing: {plan_path}")
        if not has_plan_approved_tag(self.root, plan_run_id):
            raise PermissionError(
                f"Phase 2 gate: git tag {plan_approved_tag(plan_run_id)!r} required "
                "(see docs/SOURCE-OF-TRUTH.md)"
            )
        return plan_path

    def execute(self, plan_run_id: str, task: str) -> dict:
        self._require_plan(plan_run_id)
        wt = ensure_execute_branch(self.root, plan_run_id)
        init_execute_dirs(self.root, plan_run_id, task, wt.branch, wt.message)
        append_run_log(self.root, plan_run_id, "phase2_execute", task[:80])
        append_event(
            self.root,
            plan_run_id,
            {
                "phase": "execute",
                "event": "execute_start",
                "task": task,
                "branch": wt.branch,
                "worktree": str(wt.path),
            },
        )
        update_phase2_state(
            self.root,
            plan_run_id,
            wt.branch,
            "execute",
            "active",
            task,
            "implementer_work",
        )
        update_execute_log(
            self.root,
            plan_run_id,
            worktree=wt.message,
            implementer="active",
        )
        return {
            "run_id": plan_run_id,
            "branch": wt.branch,
            "worktree": str(wt.path),
            "brief": str(self.root / "runs" / plan_run_id / "04-execute" / "implementer-brief.md"),
        }

    def verify(self, run_id: str) -> str:
        findings, brief = run_phase2_council(self.root, run_id)
        verify_dir = self.root / "runs" / run_id / STAGES["phase2"].council_dir
        verify_dir.mkdir(parents=True, exist_ok=True)
        path = verify_dir / "council-brief.md"
        path.write_text(brief, encoding="utf-8")
        append_event(
            self.root,
            run_id,
            {"phase": "verify_implement", "event": "phase2_council", "findings_count": len(findings)},
        )
        score_path = score_run(self.root, run_id, findings)
        append_event(
            self.root,
            run_id,
            {"phase": "verify_implement", "event": "eval_score", "path": str(score_path)},
        )
        fails = sum(1 for f in findings if f["result"] == "fail")
        state = read_state(self.root)
        update_phase2_state(
            self.root,
            run_id,
            state.get("branch", f"phase2/{run_id}-execute"),
            "verify_implement",
            "awaiting_human" if fails == 0 else "revise",
            state.get("task", "—"),
            "draft_pr_review" if fails == 0 else "council_revise",
        )
        update_execute_log(
            self.root,
            run_id,
            worktree="ready",
            implementer="complete",
            verify_implement="pass" if fails == 0 else "fail",
        )
        return str(path)

    def propose_pr(self, run_id: str, title: str = "", body: str = "") -> dict:
        council_path = self.root / "runs" / run_id / STAGES["phase2"].council_dir / "council-brief.md"
        if not council_path.exists():
            self.verify(run_id)
        state = read_state(self.root)
        title = title or f"Phase 2 execute — {run_id}"
        body = body or (
            f"HARNESS Phase 2 execute for run `{run_id}`.\n\n"
            "Verifier council evidence attached. Human merge required."
        )
        result = propose_draft_pr(self.root, run_id, title, body)
        append_event(
            self.root,
            run_id,
            {
                "phase": "execute",
                "event": "draft_pr",
                "ok": result.ok,
                "url": result.url,
            },
        )
        if result.ok:
            update_phase2_state(
                self.root,
                run_id,
                state.get("branch", f"phase2/{run_id}-execute"),
                "awaiting_merge",
                "awaiting_merge",
                state.get("task", "—"),
                "human_merge",
            )
            update_execute_log(
                self.root,
                run_id,
                worktree="ready",
                implementer="complete",
                verify_implement="pass",
                draft_pr=result.url or result.proposal_path,
            )
            lesson = self.root / "memory" / "procedural" / f"phase2-{run_id}-lesson.md"
            lesson.write_text(
                f"# Lesson — {run_id}\n\n"
                f"Phase 2 council passed. Draft PR gate: `{result.url or result.proposal_path}`.\n"
                "Human merge required — no auto-merge.\n",
                encoding="utf-8",
            )
        return {
            "ok": result.ok,
            "draft": result.draft,
            "url": result.url,
            "message": result.message,
            "proposal": result.proposal_path,
        }

    def status(self) -> dict:
        return read_state(self.root)
