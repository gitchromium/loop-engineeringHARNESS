"""Trust classification and quarantine paths for research sources."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ALLOWLIST_DOMAINS = frozenset(
    {
        "github.com",
        "raw.githubusercontent.com",
        "cobusgreyling.github.io",
        "cursor.com",
        "anthropic.com",
        "docs.python.org",
    }
)

BLOCKED_EXTENSIONS = frozenset({".exe", ".sh", ".bat", ".ps1", ".dll", ".so"})


def classify_source(url: str, content_type: str = "") -> str:
    """Return verified | unverified | blocked."""
    parsed = urlparse(url)
    host = (parsed.netloc or "").lower().removeprefix("www.")
    path_lower = (parsed.path or "").lower()

    for ext in BLOCKED_EXTENSIONS:
        if path_lower.endswith(ext):
            return "blocked"

    if any(host == d or host.endswith("." + d) for d in ALLOWLIST_DOMAINS):
        return "verified"

    if url.startswith("file://") or path_lower.startswith("/"):
        return "verified"

    if "script" in content_type.lower() or "javascript" in content_type.lower():
        return "blocked"

    return "unverified"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="replace")).hexdigest()


def quarantine_raw(
    project_root: Path,
    run_id: str,
    url: str,
    body: str,
    content_type: str = "text/html",
) -> dict:
    """Store unverified raw content under unverified/research-cache/{run_id}/."""
    trust = classify_source(url, content_type)
    digest = sha256_text(body)
    cache_root = project_root / "unverified" / "research-cache" / run_id
    raw_path = cache_root / "raw" / f"{digest}.html"
    meta_path = cache_root / "meta" / f"{digest}.json"

    if trust == "unverified" and body:
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        meta_path.parent.mkdir(parents=True, exist_ok=True)
        raw_path.write_text(body, encoding="utf-8", errors="replace")
        meta = {
            "url": url,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "trust": trust,
            "content_type": content_type,
            "sha256": digest,
        }
        meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    return {
        "trust": trust,
        "sha256": digest,
        "raw_path": str(raw_path.relative_to(project_root)) if raw_path.exists() else "",
    }


def write_summary(
    project_root: Path,
    run_id: str,
    index: int,
    url: str,
    trust: str,
    summary: str,
) -> Path:
    """Write discover summary; safe for PLAN citation."""
    out_dir = project_root / "runs" / run_id / "01-discover"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"summary-{index:03d}.md"
    path.write_text(
        f"# Summary — source {index:03d}\n\n"
        f"- **URL:** {url}\n"
        f"- **Trust:** {trust}\n\n"
        f"{summary}\n",
        encoding="utf-8",
    )
    return path
