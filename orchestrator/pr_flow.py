"""Draft PR proposal for Phase 2 — gh CLI when available."""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class PrResult:
    ok: bool
    draft: bool
    url: str
    message: str
    proposal_path: str


def _gh_available() -> bool:
    r = subprocess.run(["gh", "--version"], capture_output=True, text=True)
    return r.returncode == 0


def _current_branch(root: Path) -> str:
    r = subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    return r.stdout.strip() if r.returncode == 0 else "phase2/execute"


def propose_draft_pr(
    root: Path,
    run_id: str,
    title: str,
    body: str,
    base: str = "main",
) -> PrResult:
    verify_dir = root / "runs" / run_id / "05-verify-council"
    verify_dir.mkdir(parents=True, exist_ok=True)
    proposal = verify_dir / "pr-proposal.md"
    council = verify_dir / "council-brief.md"
    council_ref = ""
    if council.exists():
        council_ref = f"\n\nCouncil brief: `runs/{run_id}/05-verify-council/council-brief.md`"

    proposal.write_text(
        f"# Draft PR Proposal — {run_id}\n\n"
        f"**Title:** {title}\n\n"
        f"**Base:** {base}\n\n"
        f"## Body\n\n{body}{council_ref}\n",
        encoding="utf-8",
    )

    if not _gh_available():
        return PrResult(
            ok=True,
            draft=True,
            url="",
            message="gh CLI not available — wrote pr-proposal.md only",
            proposal_path=str(proposal),
        )

    branch = _current_branch(root)
    r = subprocess.run(
        [
            "gh",
            "pr",
            "create",
            "--draft",
            "--base",
            base,
            "--head",
            branch,
            "--title",
            title,
            "--body",
            body + council_ref,
        ],
        cwd=root,
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        err = (r.stderr or r.stdout).strip()
        meta = verify_dir / "pr-meta.json"
        meta.write_text(
            json.dumps(
                {
                    "run_id": run_id,
                    "branch": branch,
                    "base": base,
                    "title": title,
                    "error": err,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        offline = "no git remotes" in err.lower() or "push" in err.lower() and "remote" in err.lower()
        return PrResult(
            ok=offline,
            draft=True,
            url="",
            message=err or "gh pr create failed",
            proposal_path=str(proposal),
        )

    url = r.stdout.strip()
    return PrResult(
        ok=True,
        draft=True,
        url=url,
        message="draft PR created",
        proposal_path=str(proposal),
    )
