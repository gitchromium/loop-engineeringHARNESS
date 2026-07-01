#!/usr/bin/env python3
"""Minimal HARNESS MCP server — Phase 1 state and workflow resources (stdio JSON-RPC lite)."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def project_root() -> Path:
    return Path(os.environ.get("HARNESS_PROJECT_ROOT", Path(__file__).resolve().parent.parent))


def handle_request(req: dict) -> dict:
    method = req.get("method", "")
    req_id = req.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"resources": {}, "tools": {}},
                "serverInfo": {"name": "harness-mcp", "version": "0.1.0"},
            },
        }

    root = project_root()

    if method == "resources/list":
        resources = [
            {
                "uri": "harness://workflow/problem-solver",
                "name": "Phase 1 workflow",
                "mimeType": "text/markdown",
            },
            {
                "uri": "harness://state/current",
                "name": "STATE.md",
                "mimeType": "text/markdown",
            },
        ]
        state = root / "STATE.md"
        if state.exists():
            for p in (root / "runs").glob("*/02-plan/PLAN.md"):
                rid = p.parts[-3]
                resources.append(
                    {
                        "uri": f"harness://plan/{rid}",
                        "name": f"PLAN {rid}",
                        "mimeType": "text/markdown",
                    }
                )
        return {"jsonrpc": "2.0", "id": req_id, "result": {"resources": resources}}

    if method == "resources/read":
        uri = req.get("params", {}).get("uri", "")
        if uri == "harness://workflow/problem-solver":
            body = (root / "patterns" / "harness-problem-solver.md").read_text(encoding="utf-8")
        elif uri == "harness://state/current":
            body = (root / "STATE.md").read_text(encoding="utf-8")
        elif uri.startswith("harness://plan/"):
            rid = uri.removeprefix("harness://plan/")
            body = (root / "runs" / rid / "02-plan" / "PLAN.md").read_text(encoding="utf-8")
        else:
            body = f"Unknown resource: {uri}"
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"contents": [{"uri": uri, "mimeType": "text/markdown", "text": body}]},
        }

    if method == "tools/list":
        tools = [
            {
                "name": "harness_get_state",
                "description": "Read current STATE.md run fields",
                "inputSchema": {"type": "object", "properties": {}},
            },
            {
                "name": "harness_list_runs",
                "description": "List run IDs under runs/",
                "inputSchema": {"type": "object", "properties": {}},
            },
        ]
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}

    if method == "tools/call":
        name = req.get("params", {}).get("name", "")
        if name == "harness_get_state":
            text = (root / "STATE.md").read_text(encoding="utf-8")
            content = [{"type": "text", "text": text}]
        elif name == "harness_list_runs":
            runs = sorted(p.name for p in (root / "runs").glob("*") if p.is_dir())
            content = [{"type": "text", "text": json.dumps(runs)}]
        else:
            content = [{"type": "text", "text": f"Unknown tool: {name}"}]
        return {"jsonrpc": "2.0", "id": req_id, "result": {"content": content}}

    if method == "notifications/initialized":
        return {}

    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_request(req)
        if resp:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
