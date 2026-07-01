"""Council verification for Phase 1 plan — deterministic checks + brief merge."""

from __future__ import annotations

import re
from pathlib import Path

from orchestrator.episodic import count_events, read_events


PLAN_SECTIONS = [
    "Problem statement",
    "Verifiable goal",
    "Ending scenario",
    "Research summary",
    "Phase 2 execution outline",
    "Agent / skill / MCP manifest",
    "Human gates",
    "Visuals",
    "Open questions",
]


def _finding(agent: str, result: str, finding: str, evidence: str) -> dict:
    return {"agent": agent, "result": result, "finding": finding, "evidence": evidence}


def run_council(project_root: Path, run_id: str) -> tuple[list[dict], str]:
    """Run all council checks; return findings and markdown brief."""
    findings: list[dict] = []
    run_dir = project_root / "runs" / run_id
    plan_path = run_dir / "02-plan" / "PLAN.md"
    sources_path = run_dir / "01-discover" / "sources-index.md"
    pass1 = run_dir / "02-plan" / "pass1-questions.md"
    pass1_a = run_dir / "02-plan" / "pass1-answers.md"
    pass2 = run_dir / "02-plan" / "pass2-questions.md"
    pass2_a = run_dir / "02-plan" / "pass2-answers.md"
    visuals_dir = run_dir / "02-plan" / "PLAN-visuals"
    intake = run_dir / "00-intake.md"

    # SourceVerifier
    if plan_path.exists() and sources_path.exists():
        plan_text = plan_path.read_text(encoding="utf-8")
        if "unverified/research-cache" in plan_text and "/raw/" in plan_text:
            findings.append(
                _finding(
                    "source_verifier",
                    "fail",
                    "PLAN embeds raw unverified paths",
                    str(plan_path),
                )
            )
        else:
            findings.append(
                _finding(
                    "source_verifier",
                    "pass",
                    "No raw unverified paths in PLAN",
                    str(plan_path),
                )
            )
    else:
        findings.append(
            _finding(
                "source_verifier",
                "fail",
                "Missing PLAN or sources-index",
                str(run_dir),
            )
        )

    # CompletenessJudge
    if plan_path.exists():
        plan_text = plan_path.read_text(encoding="utf-8")
        missing = [s for s in PLAN_SECTIONS if s.lower() not in plan_text.lower()]
        if missing:
            findings.append(
                _finding(
                    "completeness_judge",
                    "fail",
                    f"Missing sections: {', '.join(missing)}",
                    str(plan_path),
                )
            )
        else:
            findings.append(
                _finding(
                    "completeness_judge",
                    "pass",
                    "All PLAN sections present",
                    str(plan_path),
                )
            )
    for label, p in [("pass1 Q&A", pass1), ("pass1 answers", pass1_a), ("pass2 Q&A", pass2), ("pass2 answers", pass2_a)]:
        if not p.exists():
            findings.append(_finding("completeness_judge", "fail", f"Missing {label}", str(p)))
    if visuals_dir.exists() and any(visuals_dir.iterdir()):
        findings.append(_finding("completeness_judge", "pass", "Visuals present", str(visuals_dir)))
    else:
        findings.append(_finding("completeness_judge", "fail", "No PLAN-visuals", str(visuals_dir)))

    # IntentAlignmentJudge
    if pass2_a.exists() and plan_path.exists():
        a2 = pass2_a.read_text(encoding="utf-8").lower()
        plan_text = plan_path.read_text(encoding="utf-8").lower()
        if "ending scenario" in plan_text:
            findings.append(
                _finding(
                    "intent_alignment_judge",
                    "pass",
                    "Ending scenario documented in PLAN",
                    str(plan_path),
                )
            )
        else:
            findings.append(
                _finding(
                    "intent_alignment_judge",
                    "fail",
                    "PLAN missing ending scenario section",
                    str(plan_path),
                )
            )
        if len(a2.strip()) < 20:
            findings.append(
                _finding(
                    "intent_alignment_judge",
                    "fail",
                    "Pass 2 answers too short",
                    str(pass2_a),
                )
            )
    else:
        findings.append(
            _finding(
                "intent_alignment_judge",
                "fail",
                "Pass 2 Q&A incomplete",
                str(run_dir / "02-plan"),
            )
        )

    # ScopeJudge
    if intake.exists() and plan_path.exists():
        findings.append(
            _finding(
                "scope_judge",
                "pass",
                "Intake and PLAN both present for scope review",
                f"{intake}; {plan_path}",
            )
        )

    # CostMonitor
    fetches = count_events(project_root, run_id, "source_fetch")
    hermes = count_events(project_root, run_id, "hermes_invoke")
    budget_path = project_root / "loop-budget.md"
    max_fetch = 25
    max_hermes = 10
    if budget_path.exists():
        m = re.search(r"max_research_fetches\s*\|\s*(\d+)", budget_path.read_text())
        if m:
            max_fetch = int(m.group(1))
        m = re.search(r"max_hermes_invocations\s*\|\s*(\d+)", budget_path.read_text())
        if m:
            max_hermes = int(m.group(1))
    if fetches <= max_fetch and hermes <= max_hermes:
        findings.append(
            _finding(
                "cost_monitor",
                "pass",
                f"fetches={fetches}/{max_fetch}, hermes={hermes}/{max_hermes}",
                str(project_root / "memory" / "episodic" / f"{run_id}.jsonl"),
            )
        )
    else:
        findings.append(
            _finding(
                "cost_monitor",
                "fail",
                f"Budget exceeded: fetches={fetches}, hermes={hermes}",
                "loop-budget.md",
            )
        )

    brief = merge_brief(run_id, findings)
    return findings, brief


def merge_brief(run_id: str, findings: list[dict]) -> str:
    """Filter duplicate/noise; produce council-brief.md content."""
    fails = [f for f in findings if f["result"] == "fail"]
    passes = [f for f in findings if f["result"] == "pass"]
    recommend = "approve" if not fails else "revise"

    lines = [
        f"# Council Brief — {run_id}",
        "",
        "## Summary",
        f"Council recommends: **{recommend}**. "
        f"{len(passes)} pass, {len(fails)} fail.",
        "",
        "## Findings (high signal only)",
        "| Agent | Result | Finding | Evidence |",
        "|-------|--------|---------|----------|",
    ]
    seen: set[str] = set()
    for f in findings:
        key = f"{f['agent']}:{f['finding']}"
        if key in seen:
            continue
        seen.add(key)
        lines.append(
            f"| {f['agent']} | {f['result']} | {f['finding']} | {f['evidence']} |"
        )

    lines.extend(
        [
            "",
            "## Human action required",
            "- [ ] Approve plan → `harness phase1 approve`",
            "- [ ] Revise → update PLAN and re-run `harness phase1 verify`",
            "",
        ]
    )
    return "\n".join(lines)
