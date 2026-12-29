#!/usr/bin/env python3
"""Weekly catalog health patrol: detect dead links (404), archived GitHub repos, or >18-month inactivity.

Usage:
  python3 scripts/check_catalog_health.py [--limit N] [--report /tmp/health_report.md]

Exit codes:
  0 — All checked entries are healthy.
  2 — One or more entries need curator attention (written to --report).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "data" / "catalog.json"


def check_item(item: dict, token: str, cutoff_iso: str) -> str | None:
    name = item["name"]
    url = item["url"]
    parsed = urlparse(url)

    if parsed.netloc.lower() == "github.com":
        parts = [p for p in parsed.path.strip("/").split("/") if p]
        if len(parts) >= 2:
            owner, repo = parts[0], re.sub(r"\.git$", "", parts[1])
            api_url = f"https://api.github.com/repos/{owner}/{repo}"
            headers = {
                "Accept": "application/vnd.github+json",
                "User-Agent": "awesome-cli-for-agents-health-patrol",
            }
            if token:
                headers["Authorization"] = f"Bearer {token}"
            req = urllib.request.Request(api_url, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                if data.get("archived"):
                    return f"**[{name}]({url})** (`{owner}/{repo}`) is marked **archived** on GitHub."
                if data.get("disabled"):
                    return f"**[{name}]({url})** (`{owner}/{repo}`) is marked **disabled** on GitHub."
                pushed_at = str(data.get("pushed_at") or "")
                if pushed_at and pushed_at < cutoff_iso:
                    return f"**[{name}]({url})** (`{owner}/{repo}`) has no pushes since `{pushed_at[:10]}` (>18 months)."
                return None
            except urllib.error.HTTPError as exc:
                if exc.code in (404, 410, 451):
                    return f"**[{name}]({url})** returned HTTP `{exc.code}` from GitHub API."
                return None
            except Exception:
                return None

    # Non-GitHub specification/doc URLs (flag 301/308 permanent redirects too)
    class _NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    opener = urllib.request.build_opener(_NoRedirect)
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; awesome-cli-for-agents-health-patrol/1.0)"},
    )
    try:
        with opener.open(req, timeout=15) as resp:
            if resp.status >= 400:
                return f"**[{name}]({url})** returned HTTP `{resp.status}`."
    except urllib.error.HTTPError as exc:
        if exc.code in (301, 308):
            loc = exc.headers.get("Location", "")
            return f"**[{name}]({url})** returned permanent redirect HTTP `{exc.code}` -> `{loc}`."
        if exc.code in (404, 410):
            return f"**[{name}]({url})** returned HTTP `{exc.code}`."
    except Exception:
        pass
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Check catalog URLs and GitHub archive status.")
    parser.add_argument("--limit", type=int, default=0, help="Limit number of items checked (for smoke tests).")
    parser.add_argument("--report", type=str, default="", help="Write markdown report to path.")
    args = parser.parse_args()

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    token = os.environ.get("GITHUB_TOKEN", "")
    cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=540)).strftime("%Y-%m-%dT%H:%M:%SZ")

    findings: list[str] = []
    checked = 0
    for cat in catalog.get("categories", []):
        for item in cat.get("items", []):
            if args.limit and checked >= args.limit:
                break
            issue = check_item(item, token, cutoff)
            if issue:
                findings.append(f"- {issue} *(Category: {cat['title']})*")
            checked += 1
        if args.limit and checked >= args.limit:
            break

    if args.report:
        today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
        lines = [
            "<!-- weekly-health-patrol -->",
            f"## Automated Catalog Health Patrol (`{today}`)",
            "",
            f"Checked **{checked}** catalog entries for dead URLs, archived repositories, and >18-month inactivity.",
            "",
        ]
        if findings:
            lines.append("### Entries Needing Curator Review")
            lines.append("")
            lines.extend(findings)
        else:
            lines.append("All checked entries are live and active.")
        Path(args.report).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    print(f"Checked {checked} entries; findings: {len(findings)}.")
    return 2 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
