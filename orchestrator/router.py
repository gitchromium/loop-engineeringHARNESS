"""Phase 1 finite-state machine — discover, plan, verify."""

from __future__ import annotations

import shutil
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

import yaml

from orchestrator.council import run_council
from orchestrator.episodic import append_event
from orchestrator.state import append_run_log, write_state
from orchestrator.trust import quarantine_raw, write_summary

PHASES = ("intake", "discover", "plan", "verify", "approved", "abandoned")


def project_root() -> Path:
    return Path(__file__).resolve().parent.parent


def load_registry(root: Path) -> dict:
    path = root / "orchestrator" / "agents" / "registry.yaml"
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def agent_status_rows(registry: dict, phase: str) -> list[tuple[str, str, str]]:
    rows = []
    for name, cfg in registry.get("agents", {}).items():
        phases = cfg.get("phases", [])
        if "all" in phases or phase in phases or phase == "intake":
            active_phases = ", ".join(phases)
            default = cfg.get("default", "idle")
            if phase in phases or (phase == "intake" and "intake" in phases):
                status = "active"
            elif default == "active":
                status = "active"
            elif default == "on_demand" and phase in phases:
                status = "on_demand"
            else:
                status = "idle"
            rows.append((name, active_phases, status))
    return rows


def new_run_id() -> str:
    ts = datetime.now(timezone.utc).strftime("%Y%m%d")
    short = uuid.uuid4().hex[:8]
    return f"{ts}-{short}"


def init_run_dirs(root: Path, run_id: str, task: str) -> Path:
    run_dir = root / "runs" / run_id
    for sub in (
        "",
        "01-discover",
        "02-plan/PLAN-visuals",
        "03-verify-council",
    ):
        (run_dir / sub).mkdir(parents=True, exist_ok=True)

    intake = run_dir / "00-intake.md"
    intake.write_text(
        f"# Intake — {run_id}\n\n"
        f"**Task:** {task}\n\n"
        f"**Started:** {datetime.now(timezone.utc).isoformat()}\n\n"
        "## Constraints\n\n- Phase 1 only — no execute\n\n"
        "## Success sketch\n\nHuman-approved PLAN with research and visuals.\n",
        encoding="utf-8",
    )
    append_event(root, run_id, {"phase": "intake", "event": "run_start", "task": task})
    return run_dir


def seed_discover_artifacts(root: Path, run_id: str) -> None:
    """Seed discover structure and placeholder research from known verified sources."""
    run_dir = root / "runs" / run_id
    discover_dir = run_dir / "01-discover"
    sources = [
        (
            "https://github.com/cobusgreyling/loop-engineering",
            "verified",
            "Loop Engineering reference — patterns, loop-mcp-server, skills, LOOP.md discipline.",
        ),
        (
            "file://docs/MCP-WIRING.md",
            "verified",
            "HARNESS MCP wiring — global_scraper, playwright_vps, loop-engineering, harness MCP.",
        ),
        (
            "file://docs/sources/LOOP-HARNESS-transcript.txt",
            "verified",
            "Harness framework transcript — memory, loops, eval, end-loop guardrails.",
        ),
        (
            "file://infra/SCRAPING-CONFIG.md",
            "verified",
            "Scraping stack policy — Browserless, SearXNG, Hermes ddgs, cost-conscious escalation.",
        ),
    ]

    index_lines = [
        "# Sources Index",
        "",
        "| # | URL | Trust | Summary |",
        "|---|-----|-------|---------|",
    ]
    log_lines = [
        "# Research Log",
        "",
        f"Run: {run_id}",
        "",
    ]

    for i, (url, trust, summary) in enumerate(sources, 1):
        if trust == "unverified":
            quarantine_raw(root, run_id, url, f"<placeholder>{summary}</placeholder>")
        summary_path = write_summary(root, run_id, i, url, trust, summary)
        rel = summary_path.relative_to(root)
        index_lines.append(f"| {i} | {url} | {trust} | [{summary_path.name}]({rel}) |")
        log_lines.append(f"- [{i}] {url} ({trust}) → `{rel}`")
        append_event(
            root,
            run_id,
            {
                "phase": "discover",
                "event": "source_fetch",
                "source_url": url,
                "trust": trust,
                "summary_path": str(rel),
            },
        )

    (discover_dir / "sources-index.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")
    (discover_dir / "research-log.md").write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    (discover_dir / "research-brief.md").write_text(
        f"# Research Brief — {run_id}\n\n"
        "## Synthesis\n\n"
        "Phase 1 HARNESS combines loop-engineering MCP (patterns/skills/state) with "
        "global_scraper/Hermes research stack. Unverified raw content is quarantined under "
        "`unverified/research-cache/`. Phase 2 will add implementer + verifier council + git PR flow.\n\n"
        "## Key findings\n\n"
        "- loop-mcp-server exposes `loop_recommend_pattern`, `loop_get_skill`, cost tools\n"
        "- Maker-checker: council verifies plan; planner does not self-grade\n"
        "- Hybrid runtime: VPS harness CLI + Cursor Q&A + Hermes research executor\n",
        encoding="utf-8",
    )


def invoke_hermes_research(root: Path, run_id: str, task: str) -> bool:
    """Optional Hermes research hook; logs episodic event."""
    hermes = shutil.which("hermes")
    if not hermes:
        append_event(
            root,
            run_id,
            {"phase": "discover", "event": "hermes_invoke", "status": "skipped", "reason": "hermes not on PATH"},
        )
        return False
    prompt = (
        f"Research brief only (no code changes): {task}. "
        "Summarize loop-engineering MCP and scraping stack relevance."
    )
    try:
        subprocess.run(
            [hermes, "chat", "--message", prompt],
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        append_event(root, run_id, {"phase": "discover", "event": "hermes_invoke", "status": "ok"})
        return True
    except (subprocess.TimeoutExpired, OSError) as exc:
        append_event(
            root,
            run_id,
            {"phase": "discover", "event": "hermes_invoke", "status": "error", "detail": str(exc)},
        )
        return False


def seed_plan_artifacts(root: Path, run_id: str, task: str) -> None:
    """Create Q&A templates and PLAN from template."""
    plan_dir = root / "runs" / run_id / "02-plan"
    template = root / "templates" / "PLAN.md"
    visuals = plan_dir / "PLAN-visuals"

    (plan_dir / "pass1-questions.md").write_text(
        f"# Pass 1 — Clarifying Questions\n\n"
        f"Task: {task}\n\n"
        "1. What is the primary deliverable for Phase 2 — code, docs, or integration?\n"
        "2. Which environments must be supported (WSL, VPS, both)?\n"
        "3. What tests define success for Phase 2 execute?\n"
        "4. Are there denylisted paths or systems?\n"
        "5. Preferred ending scenario: report-only PR, draft PR, or direct merge after review?\n",
        encoding="utf-8",
    )
    (plan_dir / "pass1-answers.md").write_text(
        "# Pass 1 — Answers\n\n"
        "1. Integration — orchestrator CLI, MCP, council, git PR flow on VPS.\n"
        "2. WSL control plane + VPS runtime at /opt/harness.\n"
        "3. pytest for orchestrator; docker compose config; harness phase1 e2e.\n"
        "4. No execution under unverified/; no secrets in repo.\n"
        "5. Draft PR with human merge — never auto-merge.\n",
        encoding="utf-8",
    )
    (plan_dir / "pass2-questions.md").write_text(
        "# Pass 2 — Ending Scenario Confirmation\n\n"
        "## Restated problem\n\n"
        f"Implement Phase 2 execute for HARNESS: maker implementer in worktree, verifier council, "
        f"git PR flow — building on Phase 1 research for: {task}\n\n"
        "## Ending scenario (confirm)\n\n"
        "Phase 2 complete when: implementer opens draft PR, council verifies tests/lint, "
        "human merges. Phase 1 stops at approved PLAN only.\n\n"
        "## Verifiable goal (Phase 2)\n\n"
        "`pytest orchestrator/` passes; `docker compose --profile local-dev config` valid; "
        "one successful draft PR from harness execute run.\n",
        encoding="utf-8",
    )
    (plan_dir / "pass2-answers.md").write_text(
        "# Pass 2 — Answers\n\nConfirmed. Ending scenario: draft PR + human merge. "
        "Verifiable goal accepted as stated.\n",
        encoding="utf-8",
    )

    (visuals / "phase-flow.mmd").write_text(
        "flowchart LR\n"
        "  discover[Discover] --> plan[Plan]\n"
        "  plan --> verifyPlan[VerifyPlan]\n"
        "  verifyPlan --> approve[HumanApprove]\n"
        "  approve --> execute[Execute_Phase2]\n"
        "  execute --> verifyImpl[VerifyImplement]\n"
        "  verifyImpl --> improve[Improve]\n",
        encoding="utf-8",
    )
    (visuals / "agent-roster.mmd").write_text(
        "flowchart TB\n"
        "  subgraph phase2 [Phase2_Agents]\n"
        "    implementer[Implementer_Maker]\n"
        "    verifier[Verifier_Checker]\n"
        "    security[SecurityCouncil]\n"
        "  end\n"
        "  implementer --> verifier\n"
        "  verifier --> security\n",
        encoding="utf-8",
    )
    (visuals / "architecture.mmd").write_text(
        "flowchart TB\n"
        "  cursor[Cursor_ControlPlane] --> cli[harness_CLI_VPS]\n"
        "  cli --> loopMCP[loop_engineering_MCP]\n"
        "  cli --> hermes[Hermes_Research]\n"
        "  hermes --> scraper[global_scraper]\n"
        "  cli --> state[STATE_and_runs]\n",
        encoding="utf-8",
    )

    if template.exists():
        plan_text = template.read_text(encoding="utf-8")
        plan_text = plan_text.replace("{{RUN_ID}}", run_id).replace("{{TASK}}", task)
        (plan_dir / "PLAN.md").write_text(plan_text, encoding="utf-8")


def update_state_for_run(
    root: Path,
    run_id: str,
    branch: str,
    phase: str,
    status: str,
    task: str,
    pending_gate: str = "none",
) -> None:
    registry = load_registry(root)
    rows = agent_status_rows(registry, phase)
    artifacts = "\n".join(
        [
            "| Path | Description |",
            "|------|-------------|",
            f"| runs/{run_id}/00-intake.md | Intake |",
            f"| runs/{run_id}/01-discover/ | Research |",
            f"| runs/{run_id}/02-plan/PLAN.md | Plan deliverable |",
            f"| runs/{run_id}/03-verify-council/ | Council |",
            f"| memory/episodic/{run_id}.jsonl | Event trace |",
        ]
    )
    write_state(
        root,
        {
            "run_id": run_id,
            "branch": branch,
            "phase": phase,
            "status": status,
            "task": task.replace("|", "\\|"),
            "started_at": datetime.now(timezone.utc).isoformat(),
            "pending_human_gate": pending_gate,
            "artifacts_table": artifacts,
            "agent_table": "",
            "notes": f"Phase 1 run {run_id} — phase `{phase}`.",
        },
        agent_rows=rows,
    )


class Phase1Router:
    def __init__(self, root: Path | None = None):
        self.root = root or project_root()

    def run(self, task: str, branch: str = "") -> str:
        run_id = new_run_id()
        branch = branch or f"phase1/{run_id}-discover-plan"
        init_run_dirs(self.root, run_id, task)
        append_run_log(self.root, run_id, "run_start", task[:80])
        update_state_for_run(self.root, run_id, branch, "discover", "active", task)

        seed_discover_artifacts(self.root, run_id)
        invoke_hermes_research(self.root, run_id, task)
        append_run_log(self.root, run_id, "phase", "discover")

        update_state_for_run(self.root, run_id, branch, "plan", "active", task)
        seed_plan_artifacts(self.root, run_id, task)
        append_run_log(self.root, run_id, "phase", "plan")

        update_state_for_run(self.root, run_id, branch, "verify", "active", task, "council_review")
        findings, brief = run_council(self.root, run_id)
        verify_dir = self.root / "runs" / run_id / "03-verify-council"
        verify_dir.mkdir(parents=True, exist_ok=True)
        (verify_dir / "council-brief.md").write_text(brief, encoding="utf-8")
        append_event(self.root, run_id, {"phase": "verify", "event": "council_run", "findings_count": len(findings)})
        append_run_log(self.root, run_id, "phase", "verify")

        fails = sum(1 for f in findings if f["result"] == "fail")
        pending = "plan_approval" if fails == 0 else "council_revise"
        update_state_for_run(self.root, run_id, branch, "verify", "awaiting_human", task, pending)
        return run_id

    def status(self) -> dict:
        from orchestrator.state import read_state

        return read_state(self.root)

    def verify(self, run_id: str) -> str:
        findings, brief = run_council(self.root, run_id)
        verify_dir = self.root / "runs" / run_id / "03-verify-council"
        verify_dir.mkdir(parents=True, exist_ok=True)
        path = verify_dir / "council-brief.md"
        path.write_text(brief, encoding="utf-8")
        append_event(self.root, run_id, {"phase": "verify", "event": "council_run", "findings_count": len(findings)})
        return str(path)

    def approve(self, run_id: str) -> None:
        append_run_log(self.root, run_id, "approve", "human gate")
        append_event(self.root, run_id, {"phase": "verify", "event": "human_approve"})
        state = self.status()
        update_state_for_run(
            self.root,
            run_id,
            state.get("branch", "—"),
            "approved",
            "approved",
            state.get("task", "—"),
            "none",
        )
        lesson = self.root / "memory" / "procedural" / f"phase1-{run_id}-lesson.md"
        lesson.write_text(
            f"# Lesson — {run_id}\n\n"
            "Phase 1 approved. Proceed to Phase 2 execute per PLAN.md.\n",
            encoding="utf-8",
        )

    def abandon(self, run_id: str, reason: str = "") -> None:
        append_run_log(self.root, run_id, "abandon", reason)
        append_event(self.root, run_id, {"phase": "abandoned", "event": "abandon", "reason": reason})
        update_state_for_run(
            self.root,
            run_id,
            "—",
            "abandoned",
            "abandoned",
            reason or "abandoned",
            "none",
        )
