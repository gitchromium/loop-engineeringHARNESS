#!/usr/bin/env python3
"""HARNESS CLI — Phase 1 discover/plan/verify; Phase 2 execute/verify/propose-pr."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from orchestrator.phase2_router import Phase2Router
from orchestrator.loop_spec import plan_approved_tag, validate_project
from orchestrator.router import Phase1Router, project_root


def main() -> int:
    root = project_root()
    parser = argparse.ArgumentParser(prog="harness", description="HARNESS agent harness CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("validate", help="Check docs/registry alignment with loop_spec")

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

    p2 = sub.add_parser("phase2", help="Phase 2 execute / verify / propose PR")
    p2_sub = p2.add_subparsers(dest="phase2_cmd", required=True)

    exec_p = p2_sub.add_parser("execute", help="Start Phase 2 execute (requires plan-approved tag)")
    exec_p.add_argument("--plan-run-id", required=True, help="Phase 1 run id with approved PLAN")
    exec_p.add_argument("--task", required=True, help="Execute task scoped to approved PLAN")

    p2_sub.add_parser("status", help="Show STATE.md fields")

    p2_verify = p2_sub.add_parser("verify", help="Run verifier council (pytest, docker, scope)")
    p2_verify.add_argument("--run-id", required=True)

    pr_p = p2_sub.add_parser("propose-pr", help="Open draft PR with council evidence")
    pr_p.add_argument("--run-id", required=True)
    pr_p.add_argument("--title", default="")
    pr_p.add_argument("--body", default="")

    args = parser.parse_args()

    if args.command == "validate":
        errors = validate_project(root)
        if errors:
            for err in errors:
                print(f"FAIL: {err}", file=sys.stderr)
            return 1
        print("OK: project aligned with loop_spec source of truth")
        return 0

    if args.command == "phase1":
        router = Phase1Router(root)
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
                tag = plan_approved_tag(args.run_id)
                subprocess.run(["git", "tag", tag], cwd=root, check=False)
                print(f"tag={tag}")
            print(f"approved={args.run_id}")
            return 0
        if args.phase1_cmd == "abandon":
            router.abandon(args.run_id, args.reason)
            print(f"abandoned={args.run_id}")
            return 0

    if args.command == "phase2":
        router = Phase2Router(root)
        if args.phase2_cmd == "execute":
            try:
                result = router.execute(args.plan_run_id, args.task)
            except (FileNotFoundError, PermissionError) as exc:
                print(str(exc), file=sys.stderr)
                return 1
            print(f"run_id={result['run_id']}")
            print(f"branch={result['branch']}")
            print(f"worktree={result['worktree']}")
            print(f"brief={result['brief']}")
            return 0
        if args.phase2_cmd == "status":
            st = router.status()
            for k, v in st.items():
                print(f"{k}: {v}")
            return 0
        if args.phase2_cmd == "verify":
            path = router.verify(args.run_id)
            print(f"council_brief={path}")
            return 0
        if args.phase2_cmd == "propose-pr":
            result = router.propose_pr(args.run_id, args.title, args.body)
            print(f"ok={result['ok']}")
            print(f"draft={result['draft']}")
            if result["url"]:
                print(f"url={result['url']}")
            print(f"message={result['message']}")
            print(f"proposal={result['proposal']}")
            return 0 if result["ok"] else 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
