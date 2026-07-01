#!/usr/bin/env python3
"""HARNESS CLI — Phase 1 discover, plan, verify."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from orchestrator.router import Phase1Router, project_root


def main() -> int:
    root = project_root()
    parser = argparse.ArgumentParser(prog="harness", description="HARNESS agent harness CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p1 = sub.add_parser("phase1", help="Phase 1 discover / plan / verify")
    p1_sub = p1.add_subparsers(dest="phase1_cmd", required=True)

    run_p = p1_sub.add_parser("run", help="Start Phase 1 run")
    run_p.add_argument("--task", required=True, help="Concept problem / task description")
    run_p.add_argument("--branch", default="", help="Git branch name (default: phase1/{run-id}-discover-plan)")
    run_p.add_argument("--worktree", action="store_true", help="Create git worktree via scripts/phase1-new-run.sh")

    p1_sub.add_parser("status", help="Show STATE.md fields")

    verify_p = p1_sub.add_parser("verify", help="Re-run council on a run")
    verify_p.add_argument("--run-id", required=True)

    approve_p = p1_sub.add_parser("approve", help="Human approve plan")
    approve_p.add_argument("--run-id", required=True)
    approve_p.add_argument("--tag", action="store_true", help="Create git tag phase1/{run-id}/plan-approved")

    abandon_p = p1_sub.add_parser("abandon", help="Abandon run")
    abandon_p.add_argument("--run-id", required=True)
    abandon_p.add_argument("--reason", default="")

    args = parser.parse_args()
    router = Phase1Router(root)

    if args.command == "phase1":
        if args.phase1_cmd == "run":
            if args.worktree:
                script = root / "scripts" / "phase1-new-run.sh"
                if script.exists():
                    subprocess.run([str(script), args.task], check=False, cwd=root)
            run_id = router.run(args.task, args.branch)
            print(f"run_id={run_id}")
            print(f"artifacts=runs/{run_id}/")
            print(f"plan=runs/{run_id}/02-plan/PLAN.md")
            print(f"council=runs/{run_id}/03-verify-council/council-brief.md")
            return 0
        if args.phase1_cmd == "status":
            st = router.status()
            for k, v in st.items():
                print(f"{k}: {v}")
            return 0
        if args.phase1_cmd == "verify":
            path = router.verify(args.run_id)
            print(f"council_brief={path}")
            return 0
        if args.phase1_cmd == "approve":
            router.approve(args.run_id)
            if args.tag:
                tag = f"phase1/{args.run_id}/plan-approved"
                subprocess.run(["git", "tag", tag], cwd=root, check=False)
                print(f"tag={tag}")
            print(f"approved={args.run_id}")
            return 0
        if args.phase1_cmd == "abandon":
            router.abandon(args.run_id, args.reason)
            print(f"abandoned={args.run_id}")
            return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
