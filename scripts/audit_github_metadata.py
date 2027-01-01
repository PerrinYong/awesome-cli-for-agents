#!/usr/bin/env python3
"""Audit live GitHub repository metadata, governance signals & nested test suites.

Supports two workflows:
  1. Full-catalog batch audit (feeds `scripts/score_catalog.py --raw`):
       python3 scripts/audit_github_metadata.py --catalog data/catalog.json --out /tmp/audit.json
  2. Pre-admission candidate Gate 4 audit (with recursive nested test counting & Dimension A preview):
       python3 scripts/audit_github_metadata.py --repo crate-ci/typos homeport/dyff --deep-tests

Zero third-party dependencies (Python 3.10+ stdlib; uses `gh api` or `GITHUB_TOKEN`/`GH_TOKEN` HTTPS fallback).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from score_catalog import score_dimension_a  # noqa: E402

GH_REPO_RE = re.compile(r"^https?://github\.com/([^/]+)/([^/#?]+)")
TEST_DIRS = {
    "test", "tests", "spec", "specs", "__tests__", "e2e",
    "integration-tests", "integration_tests", "testing", "testsuite",
}
NESTED_TEST_FILE_RE = re.compile(
    r"(?:^|/)(?:tests?|__tests__|specs?)/|"
    r"(?:_test\.(?:go|rs|py|c|cc|cpp)|\.test\.[jt]sx?$|\.spec\.[jt]sx?$|(?:^|/)test_[^/]+\.py$)",
    re.IGNORECASE,
)


def parse_gh_owner_repo(url_or_slug: str) -> tuple[str, str] | None:
    raw = url_or_slug.strip().rstrip("/")
    m = GH_REPO_RE.match(raw)
    if m:
        owner, repo = m.group(1), m.group(2)
    elif "/" in raw and "://" not in raw and raw.count("/") == 1:
        owner, repo = raw.split("/", 1)
    else:
        return None
    if repo.endswith(".git"):
        repo = repo[:-4]
    return (owner, repo) if owner and repo else None


def _run_gh_graphql(query: str) -> dict:
    gh_bin = shutil.which("gh")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if gh_bin:
        proc = subprocess.run(
            [gh_bin, "api", "graphql", "-f", f"query={query}"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        if proc.returncode == 0 or proc.stdout.strip():
            return json.loads(proc.stdout)
        if not token:
            raise RuntimeError(f"gh api graphql failed: {proc.stderr.strip()}")
    if token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": query}).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "awesome-cli-for-agents-auditor",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    raise RuntimeError("Neither `gh` CLI nor GITHUB_TOKEN/GH_TOKEN is available for GitHub GraphQL audit.")


def _run_gh_rest(endpoint: str) -> dict:
    gh_bin = shutil.which("gh")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if gh_bin:
        proc = subprocess.run(
            [gh_bin, "api", endpoint],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return json.loads(proc.stdout)
    if token:
        req = urllib.request.Request(
            f"https://api.github.com/{endpoint.lstrip('/')}",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "awesome-cli-for-agents-auditor",
            },
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    return {}


def count_nested_test_files(owner: str, repo: str) -> int:
    tree_payload = _run_gh_rest(f"repos/{owner}/{repo}/git/trees/HEAD?recursive=1")
    entries = tree_payload.get("tree") or []
    return sum(
        1
        for entry in entries
        if entry.get("type") == "blob" and NESTED_TEST_FILE_RE.search(str(entry.get("path", "")))
    )


def extract_repo_signals(node: dict) -> dict:
    lic_info = node.get("licenseInfo")
    spdx = (lic_info.get("spdxId") if lic_info else None) or "NONE"
    pushed_raw = node.get("pushedAt") or ""
    entries = ((node.get("root") or {}).get("entries")) or []
    dirs_lower = {e["name"].lower() for e in entries if e.get("type") == "tree"}
    files_lower = {e["name"].lower() for e in entries if e.get("type") == "blob"}
    all_lower = dirs_lower | files_lower
    return {
        "gh": {
            "stars": int(node.get("stargazerCount") or 0),
            "archived": bool(node.get("isArchived")),
            "disabled": bool(node.get("isDisabled")),
            "pushed": pushed_raw[:10],
            "license": spdx,
        },
        "code_signals": {
            "has_tests_dir": bool(dirs_lower & TEST_DIRS),
            "has_github_dir": ".github" in dirs_lower,
            "has_contributing_md": any(n.startswith("contributing") for n in all_lower),
            "has_security_md": any(n.startswith("security") for n in all_lower),
            "has_changelog": any(
                n in {"changelog", "changelog.md", "changelog.txt", "changes", "changes.md", "history.md"}
                for n in all_lower
            ),
        },
        "root_dirs": sorted(dirs_lower),
    }


def fetch_graphql_batch(pairs: list[tuple[str, str]]) -> dict[tuple[str, str], dict]:
    fields = []
    for idx, (owner, name) in enumerate(pairs):
        fields.append(
            f'r{idx}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) {{'
            f' stargazerCount isArchived isDisabled pushedAt'
            f' licenseInfo {{ spdxId }}'
            f' root: object(expression: "HEAD:") {{ ... on Tree {{ entries {{ name type }} }} }}'
            f' }}'
        )
    payload = _run_gh_graphql("query {\n" + "\n".join(fields) + "\n}")
    data = payload.get("data") or {}
    out: dict[tuple[str, str], dict] = {}
    for idx, pair in enumerate(pairs):
        node = data.get(f"r{idx}")
        if node:
            out[pair] = extract_repo_signals(node)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit GitHub metadata & engineering signals for catalog or candidates.")
    ap.add_argument("--catalog", help="Path to data/catalog.json for full-catalog audit.")
    ap.add_argument("--out", help="Output JSON file path for full-catalog audit.")
    ap.add_argument("--repo", nargs="*", default=[], help="Candidate owner/repo slugs or GitHub URLs to audit.")
    ap.add_argument("--deep-tests", action="store_true", help="Count recursive nested test files when top-level tests/ is absent.")
    ap.add_argument("--batch-size", type=int, default=35, help="GraphQL repositories per query batch (default: 35).")
    ap.add_argument("--json", action="store_true", help="Emit candidate audit summary as JSON on stdout.")
    args = ap.parse_args()

    if not args.catalog and not args.repo:
        ap.error("Provide --catalog <path> and/or --repo <owner/name ...>.")

    pair_set: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    catalog_items: list[tuple[str, dict, tuple[str, str] | None]] = []

    if args.catalog:
        cat = json.loads(Path(args.catalog).read_text(encoding="utf-8"))
        for c in cat["categories"]:
            ctitle = c["title"]
            for it in c["items"]:
                pr = parse_gh_owner_repo(it["url"])
                if pr and pr not in seen:
                    seen.add(pr)
                    pair_set.append(pr)
                catalog_items.append((ctitle, it, pr))

    candidate_pairs: list[tuple[str, str]] = []
    for raw_repo in args.repo:
        pr = parse_gh_owner_repo(raw_repo)
        if not pr:
            print(f"ERROR: Invalid GitHub repo slug or URL: {raw_repo}", file=sys.stderr)
            return 2
        candidate_pairs.append(pr)
        if pr not in seen:
            seen.add(pr)
            pair_set.append(pr)

    fetched: dict[tuple[str, str], dict] = {}
    step = max(1, args.batch_size)
    for i in range(0, len(pair_set), step):
        fetched.update(fetch_graphql_batch(pair_set[i : i + step]))

    if args.catalog:
        records = []
        for ctitle, it, pr in catalog_items:
            info = fetched.get(pr) if pr else None
            nested_count = None
            if args.deep_tests and pr and info and not info["code_signals"]["has_tests_dir"]:
                nested_count = count_nested_test_files(pr[0], pr[1])
            rec = {
                "name": it["name"],
                "category_title": ctitle,
                "url": it["url"],
                "traits": it.get("traits", []),
                "evidence": it.get("evidence", "link-checked"),
                "description": it.get("description", ""),
                "gh": info["gh"] if info else None,
                "code_signals": info["code_signals"] if info else {},
            }
            if nested_count is not None:
                rec["nested_test_files"] = nested_count
            records.append(rec)
        if args.out:
            out_path = Path(args.out)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
            if not args.json:
                print(f"Audited {len(records)} catalog entries ({len(fetched)} GitHub repos) -> {out_path}")
        elif args.json and not candidate_pairs:
            print(json.dumps(records, indent=2, ensure_ascii=False))

    if candidate_pairs:
        today = dt.date.today()
        cand_reports = []
        for owner, repo in candidate_pairs:
            info = fetched.get((owner, repo))
            if not info:
                cand_reports.append({"repo": f"{owner}/{repo}", "error": "not_found"})
                continue
            nested = None
            sig_for_score = dict(info["code_signals"])
            if args.deep_tests and not sig_for_score["has_tests_dir"]:
                nested = count_nested_test_files(owner, repo)
                if nested > 0:
                    sig_for_score["has_tests_dir"] = True
            score_a, flags_a = score_dimension_a(
                {"name": repo, "traits": [], "gh": info["gh"], "code_signals": sig_for_score},
                today,
            )
            cand_reports.append({
                "repo": f"{owner}/{repo}",
                "gh": info["gh"],
                "code_signals": info["code_signals"],
                "nested_test_files": nested,
                "dimension_a_score": score_a,
                "dimension_a_flags": flags_a,
            })
        if args.json:
            print(json.dumps(cand_reports, indent=2, ensure_ascii=False))
        else:
            print("| Candidate Repo | Stars | License | Last Push | Score A (/35) | Nested Tests | Flags |")
            print("| :--- | ---: | :--- | :--- | ---: | ---: | :--- |")
            for r in cand_reports:
                if "error" in r:
                    print(f"| `{r['repo']}` | - | - | - | ERR | - | `{r['error']}` |")
                    continue
                gh = r["gh"]
                nt = str(r["nested_test_files"]) if r["nested_test_files"] is not None else ("root" if r["code_signals"]["has_tests_dir"] else "-")
                fl = ", ".join(r["dimension_a_flags"]) or "clean"
                print(f"| `{r['repo']}` | {gh['stars']} | `{gh['license']}` | `{gh['pushed']}` | **{r['dimension_a_score']}** | {nt} | `{fl}` |")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
