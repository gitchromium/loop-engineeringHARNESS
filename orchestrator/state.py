"""STATE.md and loop-run-log.md helpers."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path


def read_state(project_root: Path) -> dict[str, str]:
    path = project_root / "STATE.md"
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    fields: dict[str, str] = {}
    for match in re.finditer(r"\|\s\*\*(\w+)\*\*\s\|\s([^|]+)\|", text):
        fields[match.group(1)] = match.group(2).strip()
    return fields


def write_state(project_root: Path, fields: dict[str, str], agent_rows: list[tuple[str, str, str]] | None = None) -> None:
    path = project_root / "STATE.md"
    artifacts = fields.get("artifacts_table", "| — | No active run |")
    council = fields.get("council_table", "| — | — | — |")

    agent_table = ""
    if agent_rows:
        lines = ["| Agent | Phase | Status |", "|-------|-------|--------|"]
        for name, phase, status in agent_rows:
            lines.append(f"| {name} | {phase} | {status} |")
        agent_table = "\n".join(lines)
    else:
        agent_table = fields.get("agent_table", "")

    content = f"""# HARNESS Run State

<!-- Updated by: harness phase1|phase2 run|status|approve|abandon|validate -->

| Field | Value |
|-------|-------|
| **stage** | {fields.get("stage", "—")} |
| **run_id** | {fields.get("run_id", "—")} |
| **branch** | {fields.get("branch", "—")} |
| **phase** | {fields.get("phase", "idle")} |
| **status** | {fields.get("status", "idle")} |
| **task** | {fields.get("task", "—")} |
| **started_at** | {fields.get("started_at", "—")} |
| **pending_human_gate** | {fields.get("pending_human_gate", "none")} |

## Agent status

{agent_table}

## Artifacts

{artifacts}

## Council (last verify)

{council}

## Notes

{fields.get("notes", "")}
"""
    path.write_text(content, encoding="utf-8")


def append_run_log(project_root: Path, run_id: str, event: str, detail: str = "") -> None:
    path = project_root / "loop-run-log.md"
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    line = f"| {ts} | {run_id} | {event} | {detail} |"
    if not path.exists():
        path.write_text(
            "# Loop Run Log\n\nAppend-only history.\n\n| ts | run_id | event | detail |\n",
            encoding="utf-8",
        )
    text = path.read_text(encoding="utf-8")
    if line not in text:
        path.write_text(text.rstrip() + "\n" + line + "\n", encoding="utf-8")
