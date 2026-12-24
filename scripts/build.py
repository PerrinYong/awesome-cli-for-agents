#!/usr/bin/env python3
"""Build and validate README.md and llms.txt from data/catalog.json.

Zero third-party dependencies (Python 3.10+ standard library only).

Usage:
  python3 scripts/build.py          # Render README.md & llms.txt
  python3 scripts/build.py --sort   # Normalize alphabetical order in data/catalog.json and render
  python3 scripts/build.py --check  # CI gate: validate schema, prose rules, sorting & file sync
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "data" / "catalog.json"
README_PATH = ROOT / "README.md"
LLMS_TXT_PATH = ROOT / "llms.txt"

ALLOWED_TRAITS = {
    "json",
    "non-interactive",
    "token-lean",
    "headless",
    "dry-run",
    "skill-md",
    "single-binary",
    "spec",
}

BANNED_WORDS = (
    "game-changing",
    "game changing",
    "revolutionary",
    "seamless",
    "seamlessly",
    "supercharge",
    "blazing-fast",
    "blazingly fast",
    "ultimate",
    "unleash",
    "unlock the power",
    "empower",
    "delve",
    "paradigm-shifting",
    "next-gen",
)

MIN_DESC_LEN = 55
MAX_DESC_LEN = 230


def slugify_heading(title: str) -> str:
    """Match GitHub's github-slugger heading anchor algorithm."""
    slug = title.lower().strip()
    slug = re.sub(r"[^\w -]", "", slug)
    return slug.replace(" ", "-")


def format_item_tags(item: dict) -> str:
    """Render compact trailing metadata tags without repeating obvious command names."""
    tags: list[str] = []
    cmd = str(item.get("command", "")).strip()
    name_norm = re.sub(r"[^a-z0-9]", "", str(item.get("name", "")).lower())
    cmd_norm = re.sub(r"[^a-z0-9]", "", cmd.lower())
    if cmd and cmd_norm and cmd_norm != name_norm and not name_norm.startswith(cmd_norm):
        tags.append(f"`{cmd}`")

    lang = str(item.get("language", "")).strip()
    if lang and lang != "Spec":
        short_lang = {"JavaScript": "JS", "TypeScript": "TS"}.get(lang, lang)
        tags.append(f"`{short_lang}`")

    for trait in item.get("traits", [])[:2]:
        if trait != "spec":
            tags.append(f"`{trait}`")

    return (" " + " ".join(tags)) if tags else ""


def load_catalog() -> dict:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def validate_catalog(catalog: dict) -> list[str]:
    errors: list[str] = []
    categories = catalog.get("categories")
    if not isinstance(categories, list) or not categories:
        return ["catalog.json must define a non-empty 'categories' list."]

    seen_names: dict[str, str] = {}
    seen_urls: dict[str, str] = {}

    for cat in categories:
        cat_id = cat.get("id", "<missing-id>")
        title = cat.get("title", "")
        summary = cat.get("summary", "")
        items = cat.get("items")

        if not title or not summary:
            errors.append(f"Category '{cat_id}' is missing 'title' or 'summary'.")
        if not isinstance(items, list) or not items:
            errors.append(f"Category '{title or cat_id}' has no items.")
            continue

        names_in_order = [str(item.get("name", "")) for item in items]
        sorted_names = sorted(names_in_order, key=str.casefold)
        if names_in_order != sorted_names:
            errors.append(
                f"Category '{title}' is not sorted alphabetically by name. "
                f"Run `python3 scripts/build.py --sort`."
            )

        for item in items:
            name = str(item.get("name", "")).strip()
            url = str(item.get("url", "")).strip()
            desc = str(item.get("description", "")).strip()
            lang = str(item.get("language", "")).strip()
            traits = item.get("traits", [])

            if not name:
                errors.append(f"Category '{title}' contains an item without 'name'.")
                continue

            name_key = name.casefold()
            if name_key in seen_names:
                errors.append(
                    f"Duplicate tool name '{name}' in '{title}' (already in '{seen_names[name_key]}')."
                )
            seen_names[name_key] = title

            parsed = urlparse(url)
            if parsed.scheme != "https" or not parsed.netloc:
                errors.append(f"[{name}] Invalid HTTPS URL: '{url}'.")
            url_key = url.rstrip("/").casefold()
            if url_key in seen_urls:
                errors.append(
                    f"[{name}] Duplicate URL '{url}' (already used by '{seen_urls[url_key]}')."
                )
            seen_urls[url_key] = name

            if not lang:
                errors.append(f"[{name}] Missing 'language' field.")

            if not isinstance(traits, list) or len(traits) < 1 or len(traits) > 4:
                errors.append(f"[{name}] 'traits' must be a list of 1 to 4 tags.")
            else:
                invalid_traits = [t for t in traits if t not in ALLOWED_TRAITS]
                if invalid_traits:
                    errors.append(
                        f"[{name}] Unknown traits {invalid_traits}. Allowed: {sorted(ALLOWED_TRAITS)}."
                    )

            if len(desc) < MIN_DESC_LEN or len(desc) > MAX_DESC_LEN:
                errors.append(
                    f"[{name}] Description length is {len(desc)} chars "
                    f"(expected {MIN_DESC_LEN}..{MAX_DESC_LEN})."
                )
            if "!" in desc:
                errors.append(f"[{name}] Description must not contain exclamation marks.")
            if "\u2014" in desc:
                errors.append(
                    f"[{name}] Description contains an em-dash; use commas, colons, or periods."
                )
            if not desc.endswith("."):
                errors.append(f"[{name}] Description must end with a period.")

            lower_desc = desc.casefold()
            for word in BANNED_WORDS:
                if word in lower_desc:
                    errors.append(f"[{name}] Description contains banned promotional term '{word}'.")

    return errors


def render_readme(catalog: dict) -> str:
    categories = catalog["categories"]
    total_tools = sum(len(cat["items"]) for cat in categories)

    lines: list[str] = [
        "# Awesome CLI for Agents [![Awesome](https://awesome.re/badge-flat2.svg)](https://awesome.re) [![Validate Catalog](https://github.com/PerrinYong/awesome-cli-for-agents/actions/workflows/validate.yml/badge.svg)](https://github.com/PerrinYong/awesome-cli-for-agents/actions/workflows/validate.yml) [![llms.txt](https://img.shields.io/badge/llms.txt-agent_index-blue.svg)](https://raw.githubusercontent.com/PerrinYong/awesome-cli-for-agents/main/llms.txt)",
        "",
        f"Curated list of **{total_tools} command-line tools, headless micro-engines, and shell compressors** built for AI coding agents (`Claude Code`, `Codex`, `Cursor`, `OpenCode`, `Gemini CLI`, `Antigravity`) to invoke.",
        "",
        "## Contents",
        "",
    ]

    for cat in categories:
        anchor = slugify_heading(cat["title"])
        lines.append(f"- [{cat['title']}](#{anchor})")

    lines.append("")

    for cat in categories:
        lines.append(f"## {cat['title']}")
        lines.append("")
        for item in cat["items"]:
            trailing_tags = format_item_tags(item)
            lines.append(f"- **[{item['name']}]({item['url']})** - {item['description']}{trailing_tags}")
        lines.append("")

    lines.extend(
        [
            "---",
            "",
            "## Agent Index (`llms.txt`) & Selection Reference",
            "",
            "Agents can fetch the plain-Markdown catalog directly in a single request:",
            "",
            "```bash",
            "curl -sL https://raw.githubusercontent.com/PerrinYong/awesome-cli-for-agents/main/llms.txt",
            "```",
            "",
            "<details>",
            "<summary><strong>Quick-Pick Matrix by Task &amp; Why CLIs Beat Raw MCP Schemas in the Inner Loop (2026/2027)</strong></summary>",
            "",
            "### Quick-Pick by Agent Task",
            "",
            "| Task | Recommended CLIs | Key Agent Ergonomics |",
            "| :--- | :--- | :--- |",
            "| Cut noisy shell & test output by 60-90% | `rtk`, `context-mode`, `tokenjuice` | Transparent command hooks & output compaction |",
            "| Parse legacy Unix command text into JSON | `jc`, `jq`, `yq` | Converts 100+ classic CLI outputs into typed JSON |",
            "| Map or refactor codebases via AST/graphs | `ast-grep`, `graphify`, `repomix`, `ripwire` | Tree-sitter rewrites & structural symbol graphs |",
            "| Drive browsers & web UIs in minimal tokens | `agent-browser`, `Lightpanda`, `obscura` | Compact AXTree `@eN` refs & sub-second headless CDP |",
            "| Isolate parallel coding agents across branches | `worktrunk`, `jj`, `gh` | Conflict-tolerant VCS, `jj undo`, & worktree automation |",
            "| Diagnose CI/CD builds & cloud deployments | `jops`, `dagger`, `act`, `wrangler` | Queue-to-run correlation, local CI parity & JSON logs |",
            "| Edit Office docs, Workspace, or SQL schemas | `OfficeCLI`, `gws`, `duckdb`, `atlas` | Headless `.docx`/`.xlsx` edits, Discovery JSON & schema diffs |",
            "| Model 3D geometry, diagrams, or audit UIs | `Sculta`, `Typst`, `D2`, `ProfileCraft` | 1.2 MB Rust 3D kernel with rollback & 4-mode Playwright checks |",
            "| Audit `SKILL.md` files, HTTP APIs, or perf | `SkillSpector`, `agnix`, `hurl`, `fast-anything` | Static/SARIF skill scanning, HTTP assertions & timing proofs |",
            "",
            "### Agent-First CLI (+ `SKILL.md`) vs. Multi-Tool MCP Server",
            "",
            "| Dimension | Agent-First CLI (+ `SKILL.md`) | Multi-Tool MCP Server |",
            "| :--- | :--- | :--- |",
            "| **Idle Context Cost** | **~100 - 800 tokens** (on-demand `--help` or `SKILL.md`) | **15,000 - 55,000+ tokens** (full JSON schemas every turn) |",
            "| **Composability** | Unix pipes (`jq`, `rg`, `duckdb`), files, exit codes | Isolated JSON-RPC calls routed through LLM context |",
            "| **Best Fit** | Developer inner loop (code, git, builds, browsers, DBs) | Enterprise outer loop (multi-tenant OAuth & hosted gateways) |",
            "",
            "*(Note: This repository tracks tools **invoked by** coding agents, not coding agent runtimes themselves. Tag legend: `json` structured output · `non-interactive` zero TTY prompts · `token-lean` low context footprint · `dry-run` safe rehearsal/rollback · `headless` no desktop GUI · `skill-md` ships `SKILL.md`.)*",
            "",
            "</details>",
            "",
            "## Contributing & License",
            "",
            "PRs welcome! Edit [`data/catalog.json`](data/catalog.json) and run `python3 scripts/build.py` (see [CONTRIBUTING.md](CONTRIBUTING.md)). Released under [CC0 1.0 Universal](LICENSE) by [Perrin Yong](https://perrinyong.com/en/) ([`@PerrinYong`](https://github.com/PerrinYong)).",
            "",
        ]
    )
    return "\n".join(lines)


def render_llms_txt(catalog: dict) -> str:
    categories = catalog["categories"]
    total_tools = sum(len(cat["items"]) for cat in categories)
    lines: list[str] = [
        "# Awesome CLI for Agents",
        "",
        f"> Machine-readable catalog of {total_tools} agent-friendly command-line tools, headless micro-engines, shell output compressors, and structured wrappers designed for AI coding agents to invoke.",
        "",
        "Repository: https://github.com/PerrinYong/awesome-cli-for-agents",
        "Structured Data: https://raw.githubusercontent.com/PerrinYong/awesome-cli-for-agents/main/data/catalog.json",
        "",
    ]
    for cat in categories:
        lines.append(f"## {cat['title']}")
        lines.append("")
        for item in cat["items"]:
            cmd = f" (`{item['command']}`)" if item.get("command") else ""
            traits = ", ".join(item["traits"])
            lines.append(
                f"- [{item['name']}]({item['url']}){cmd} [{item['language']}; {traits}]: {item['description']}"
            )
        lines.append("")
    return "\n".join(lines)


def sort_catalog_in_place(catalog: dict) -> None:
    for cat in catalog.get("categories", []):
        if isinstance(cat.get("items"), list):
            cat["items"].sort(key=lambda x: str(x.get("name", "")).casefold())


def main() -> int:
    parser = argparse.ArgumentParser(description="Build and validate awesome-cli-for-agents.")
    parser.add_argument("--sort", action="store_true", help="Sort items alphabetically in data/catalog.json.")
    parser.add_argument("--check", action="store_true", help="Validate schema, prose rules, and generated files.")
    args = parser.parse_args()

    if not CATALOG_PATH.exists():
        print(f"Error: {CATALOG_PATH} not found.", file=sys.stderr)
        return 1

    catalog = load_catalog()

    if args.sort:
        sort_catalog_in_place(catalog)
        CATALOG_PATH.write_text(
            json.dumps(catalog, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
            newline="\n",
        )

    errors = validate_catalog(catalog)
    expected_readme = render_readme(catalog)
    expected_llms = render_llms_txt(catalog)

    if args.check:
        if not README_PATH.exists() or README_PATH.read_text(encoding="utf-8") != expected_readme:
            errors.append("README.md is out of sync with data/catalog.json. Run `python3 scripts/build.py`.")
        if not LLMS_TXT_PATH.exists() or LLMS_TXT_PATH.read_text(encoding="utf-8") != expected_llms:
            errors.append("llms.txt is out of sync with data/catalog.json. Run `python3 scripts/build.py`.")

        if errors:
            print(f"Validation failed with {len(errors)} issue(s):", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            return 1

        total = sum(len(c["items"]) for c in catalog["categories"])
        print(f"Validation passed: {total} entries across {len(catalog['categories'])} categories.")
        return 0

    if errors:
        print(f"Catalog validation failed with {len(errors)} issue(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    README_PATH.write_text(expected_readme, encoding="utf-8", newline="\n")
    LLMS_TXT_PATH.write_text(expected_llms, encoding="utf-8", newline="\n")
    total = sum(len(c["items"]) for c in catalog["categories"])
    print(f"Built README.md and llms.txt successfully ({total} entries).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
