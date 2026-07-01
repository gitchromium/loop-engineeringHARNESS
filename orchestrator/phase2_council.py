"""Verifier council for Phase 2 execute — maker-checker separation."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path


def _finding(agent: str, result: str, finding: str, evidence: str) -> dict:
    return {"agent": agent, "result": result, "finding": finding, "evidence": evidence}


def run_pytest(project_root: Path) -> tuple[str, str]:
    tests_dir = project_root / "tests"
    if not tests_dir.exists():
        return "fail", "tests/ directory missing"
    r = subprocess.run(
        ["python3", "-m", "pytest", "tests/", "-q"],
        cwd=project_root,
        capture_output=True,
        text=True,
    )
    if r.returncode == 0:
        summary = (r.stdout or r.stderr).strip().splitlines()[-1] if r.stdout or r.stderr else "ok"
        return "pass", summary or "pytest passed"
    tail = (r.stdout + r.stderr).strip()[-500:]
    return "fail", tail or "pytest failed"


def run_docker_config(project_root: Path) -> tuple[str, str]:
    compose = project_root / "docker-compose.yml"
    if not compose.exists():
        return "fail", "docker-compose.yml missing"
    r = subprocess.run(
        ["docker", "compose", "--profile", "local-dev", "config"],
        cwd=project_root,
        capture_output=True,
        text=True,
    )
    if r.returncode == 0:
        return "pass", "docker compose --profile local-dev config valid"
    return "fail", (r.stderr or r.stdout).strip()[-500:] or "docker compose config failed"


def check_scope(project_root: Path, run_id: str) -> tuple[str, str]:
    execute_dir = project_root / "runs" / run_id / "04-execute"
    plan_path = project_root / "runs" / run_id / "02-plan" / "PLAN.md"
    if not plan_path.exists():
        return "fail", f"missing {plan_path}"
    if not execute_dir.exists():
        return "fail", f"missing {execute_dir}"
    brief = execute_dir / "implementer-brief.md"
    if not brief.exists():
        return "fail", f"missing {brief}"
    return "pass", "PLAN and execute artifacts present"


def check_security(project_root: Path) -> tuple[str, str]:
    hits: list[str] = []
    for path in project_root.rglob("*"):
        if not path.is_file():
            continue
        if ".git" in path.parts or "venv" in path.parts or "__pycache__" in path.parts:
            continue
        if path.name == ".env":
            hits.append(str(path.relative_to(project_root)))
            continue
        if path.suffix in {".py", ".md", ".yaml", ".yml", ".sh"} and path.stat().st_size < 500_000:
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if re.search(r"(?i)(api[_-]?key|secret|password)\s*=\s*['\"][^'\"]{8,}", text):
                hits.append(str(path.relative_to(project_root)))
    if hits:
        return "fail", f"possible secrets in: {', '.join(hits[:5])}"
    return "pass", "no obvious inline secrets in tracked tree scan"


def run_phase2_council(project_root: Path, run_id: str) -> tuple[list[dict], str]:
    findings: list[dict] = []

    scope_result, scope_msg = check_scope(project_root, run_id)
    findings.append(_finding("phase2_scope_judge", scope_result, scope_msg, f"runs/{run_id}/04-execute"))

    pytest_result, pytest_msg = run_pytest(project_root)
    findings.append(_finding("correctness_verifier", pytest_result, pytest_msg, "pytest tests/"))

    docker_result, docker_msg = run_docker_config(project_root)
    findings.append(_finding("correctness_verifier", docker_result, docker_msg, "docker-compose.yml"))

    sec_result, sec_msg = check_security(project_root)
    findings.append(_finding("security_council", sec_result, sec_msg, project_root.as_posix()))

    brief = merge_phase2_brief(run_id, findings)
    return findings, brief


def merge_phase2_brief(run_id: str, findings: list[dict]) -> str:
    fails = [f for f in findings if f["result"] == "fail"]
    passes = [f for f in findings if f["result"] == "pass"]
    recommend = "proceed_pr" if not fails else "revise"

    lines = [
        f"# Phase 2 Council Brief — {run_id}",
        "",
        "## Summary",
        f"Council recommends: **{recommend}**. {len(passes)} pass, {len(fails)} fail.",
        "",
        "## Findings",
        "| Agent | Result | Finding | Evidence |",
        "|-------|--------|---------|----------|",
    ]
    for f in findings:
        finding = f["finding"].replace("|", "\\|")[:120]
        lines.append(f"| {f['agent']} | {f['result']} | {finding} | {f['evidence']} |")

    lines.extend(
        [
            "",
            "## Human action required",
            "- [ ] Review draft PR → merge manually (no auto-merge)",
            "- [ ] Revise → fix failures and re-run `harness phase2 verify`",
            "",
        ]
    )
    return "\n".join(lines)
