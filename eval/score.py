"""Minimal eval scoring hook for Phase 2 runs."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def score_run(project_root: Path, run_id: str, findings: list[dict[str, Any]]) -> Path:
    """Write eval score JSON from council findings."""
    eval_dir = project_root / "eval" / "scores"
    eval_dir.mkdir(parents=True, exist_ok=True)
    fails = sum(1 for f in findings if f.get("result") == "fail")
    passes = sum(1 for f in findings if f.get("result") == "pass")
    score = passes / max(passes + fails, 1)

    record = {
        "run_id": run_id,
        "ts": datetime.now(timezone.utc).isoformat(),
        "score": round(score, 3),
        "passes": passes,
        "fails": fails,
        "findings": findings,
    }
    path = eval_dir / f"{run_id}.json"
    path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    return path
