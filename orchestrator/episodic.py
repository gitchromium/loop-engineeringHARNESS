"""Append-only episodic event log per run."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def episodic_path(project_root: Path, run_id: str) -> Path:
    path = project_root / "memory" / "episodic" / f"{run_id}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def append_event(project_root: Path, run_id: str, event: dict[str, Any]) -> None:
    path = episodic_path(project_root, run_id)
    record = {"ts": datetime.now(timezone.utc).isoformat(), **event}
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_events(project_root: Path, run_id: str) -> list[dict[str, Any]]:
    path = episodic_path(project_root, run_id)
    if not path.exists():
        return []
    events = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            events.append(json.loads(line))
    return events


def count_events(project_root: Path, run_id: str, event_name: str | None = None) -> int:
    events = read_events(project_root, run_id)
    if event_name is None:
        return len(events)
    return sum(1 for e in events if e.get("event") == event_name)
