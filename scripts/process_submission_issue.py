#!/usr/bin/env python3
"""Parse a `[Submit CLI]` GitHub Issue Form body, validate via GitHub API & catalog rules,
and update data/catalog.json + generated directory artifacts.

All untrusted Issue inputs are read strictly from environment variables (never shell-interpolated).

Exit codes:
  0 — Validated and built successfully; metadata written to SUBMISSION_OUT_JSON.
  2 — Validation feedback required; markdown feedback written to SUBMISSION_FEEDBACK_MD.
  1 — Unexpected runtime error.
"""

from __future__ import annotations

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
sys.path.insert(0, str(ROOT / "scripts"))
import build  # noqa: E402


def parse_issue_sections(body: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current_key: str | None = None
    for raw_line in body.replace("\r\n", "\n").split("\n"):
        if raw_line.startswith("### "):
            current_key = raw_line[4:].strip()
            sections[current_key] = []
        elif current_key is not None:
            sections[current_key].append(raw_line)
    return {k: "\n".join(v).strip() for k, v in sections.items()}


def clean_inline(text: str) -> str:
    val = text.strip().strip("`").strip()
    if val in ("_No response_", "None", "N/A"):
        return ""
    return re.sub(r"\s+", " ", val)


def normalize_description(text: str) -> str:
    desc = re.sub(r"\s+", " ", text.strip())
    desc = desc.replace("\u2014", ", ").replace("!", ".")
    desc = re.sub(r"\.{2,}$", ".", desc)
    if desc and not desc.endswith("."):
        desc += "."
    return desc


def extract_traits(traits_block: str) -> list[str]:
    selected: list[str] = []
    for line in traits_block.splitlines():
        m = re.match(r"^\s*-\s*\[[xX]\]\s*([a-z-]+)\b", line)
        if m:
            trait = m.group(1).strip()
            if trait in build.ALLOWED_TRAITS and trait not in selected:
                selected.append(trait)
    return selected[:4]


def check_github_repo(url: str, token: str) -> tuple[list[str], dict]:
    """If URL points to github.com/<owner>/<repo>, verify repo is live and non-archived."""
    parsed = urlparse(url)
    if parsed.netloc.lower() != "github.com":
        return [], {}
    parts = [p for p in parsed.path.strip("/").split("/") if p]
    if len(parts) < 2:
        return [f"GitHub URL `{url}` must include both `<owner>/<repo>`."], {}

    owner, repo = parts[0], re.sub(r"\.git$", "", parts[1])
    api_url = f"https://api.github.com/repos/{owner}/{repo}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "awesome-cli-for-agents-bot",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(api_url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return [f"GitHub repository `{owner}/{repo}` returned `404 Not Found` (is it private or misspelled?)."], {}
        return [], {}
    except Exception:
        return [], {}

    warnings: list[str] = []
    if data.get("archived"):
        return [f"GitHub repository `{owner}/{repo}` is marked **archived** and cannot be added."], data
    return warnings, {
        "full_name": data.get("full_name", f"{owner}/{repo}"),
        "stars": data.get("stargazers_count", 0),
        "license": (data.get("license") or {}).get("spdx_id") or "Unspecified",
        "pushed_at": data.get("pushed_at", ""),
    }


def write_feedback(path: str, errors: list[str]) -> None:
    lines = [
        "<!-- submission-bot-feedback -->",
        "Thanks for nominating a CLI for **Awesome CLI for Agents**! Our automated check found a few items to adjust before opening the Pull Request:",
        "",
    ]
    for err in errors:
        lines.append(f"- {err}")
    lines.extend(
        [
            "",
            "Tip: simply click **`...` -> `Edit`** on your issue description above to fix these fields — this workflow will automatically re-run and open your PR!",
        ]
    )
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    body = os.environ.get("ISSUE_BODY", "")
    issue_number = os.environ.get("ISSUE_NUMBER", "0")
    issue_author = os.environ.get("ISSUE_AUTHOR", "contributor")
    gh_token = os.environ.get("GITHUB_TOKEN", "")
    out_json = os.environ.get("SUBMISSION_OUT_JSON", "/tmp/submission_meta.json")
    feedback_md = os.environ.get("SUBMISSION_FEEDBACK_MD", "/tmp/submission_feedback.md")

    sections = parse_issue_sections(body)
    name = clean_inline(sections.get("Tool Name", ""))
    url = clean_inline(sections.get("Repository or Tool HTTPS URL", "")).rstrip("/")
    category_title = clean_inline(sections.get("Workflow Category", ""))
    command = clean_inline(sections.get("CLI Binary / Command Name", ""))
    language = clean_inline(sections.get("Primary Runtime / Language", ""))
    traits = extract_traits(sections.get("Agent-First Ergonomics (Select 2 to 4)", ""))
    raw_desc = sections.get("One-Sentence Technical Description (55-230 chars, ending with a period)", "")
    description = normalize_description(raw_desc)
    disclosure_raw = sections.get("Scope & Maintainer Disclosure", "")
    is_maintainer = bool(
        re.search(r"-\s*\[[xX]\]\s*I am an author or maintainer", disclosure_raw)
    )

    pre_errors: list[str] = []
    if not name or len(name) > 80 or any(ch in name for ch in ("<", ">", "[", "]", "\n")):
        pre_errors.append("`Tool Name` must be a plain display name (1-80 characters, no HTML/Markdown brackets).")
    if not url.startswith("https://"):
        pre_errors.append("`Repository or Tool HTTPS URL` must start with `https://`.")
    if len(traits) < 2 and "spec" not in traits:
        pre_errors.append("Please check at least **2** `Agent-First Ergonomics` traits (or `spec` for specifications).")
    if any(ch in description for ch in ("<script", "](http", "\n")):
        pre_errors.append("`Description` must be plain text without inline links or HTML tags.")

    repo_meta: dict = {}
    if not pre_errors and os.environ.get("SKIP_GITHUB_API") != "1":
        gh_errs, repo_meta = check_github_repo(url, gh_token)
        pre_errors.extend(gh_errs)

    catalog = build.load_catalog()
    target_cat = None
    for cat in catalog["categories"]:
        if cat["title"] == category_title:
            target_cat = cat
            break
    if target_cat is None:
        pre_errors.append(f"Unknown `Workflow Category`: `{category_title}`.")

    if pre_errors:
        write_feedback(feedback_md, pre_errors)
        return 2

    added_today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    new_entry = {
        "name": name,
        "url": url,
        "command": command,
        "language": language,
        "traits": traits,
        "description": description,
        "added": added_today,
    }
    target_cat["items"].append(new_entry)
    build.sort_catalog_in_place(catalog)

    cat_errors = build.validate_catalog(catalog)
    if cat_errors:
        write_feedback(feedback_md, cat_errors)
        return 2

    build.CATALOG_PATH.write_text(
        json.dumps(catalog, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    # Invoke build.py generation
    rc = build.main()
    if rc != 0:
        write_feedback(feedback_md, ["Failed to render generated files cleanly."])
        return 2

    tool_slug = build.slugify_tool(name)
    meta = {
        "issue_number": issue_number,
        "issue_author": issue_author,
        "name": name,
        "slug": tool_slug,
        "url": url,
        "category": category_title,
        "command": command,
        "language": language,
        "traits": traits,
        "description": description,
        "is_maintainer": is_maintainer,
        "repo_meta": repo_meta,
        "branch": f"submission/issue-{issue_number}-{tool_slug[:32]}",
        "deep_url": f"{build.PAGES_URL}#tool-{tool_slug}",
    }
    Path(out_json).write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"Prepared submission PR metadata for '{name}' -> {out_json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
