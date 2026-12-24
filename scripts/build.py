#!/usr/bin/env python3
"""Build and validate README.md and llms.txt from data/catalog.json.

Zero third-party dependencies (Python 3.10+ standard library only).

Usage:
  python3 scripts/build.py          # Sort catalog (if --sort), render README.md & llms.txt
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
    """Match GitHub Markdown heading anchor generation."""
    slug = title.lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"\s+", "-", slug.strip())
    return slug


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
        "# Awesome CLI for Agents [![Awesome](https://awesome.re/badge-flat2.svg)](https://awesome.re) [![Validate Catalog](https://github.com/PerrinYong/awesome-cli-for-agents/actions/workflows/validate.yml/badge.svg)](https://github.com/PerrinYong/awesome-cli-for-agents/actions/workflows/validate.yml) [![License: CC0-1.0](https://img.shields.io/badge/License-CC0_1.0-lightgrey.svg)](https://creativecommons.org/publicdomain/zero/1.0/) [![llms.txt](https://img.shields.io/badge/Agent_Index-llms.txt-blue.svg)](https://raw.githubusercontent.com/PerrinYong/awesome-cli-for-agents/main/llms.txt)",
        "",
        "<picture>",
        '  <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg">',
        '  <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg">',
        '  <img alt="Awesome CLI for Agents - Command-line tools and headless micro-engines built for AI coding agents" src="./assets/banner-light.svg" width="100%">',
        "</picture>",
        "",
        f"> Curated directory of **{total_tools} agent-friendly command-line tools, headless micro-engines, shell output compressors, and structured wrappers** that AI coding agents invoke (`2026/2027 Updated`).",
        "",
        "**Scope Boundary**: This list tracks **CLI tools and headless engines invoked by AI agents** (across Claude Code, OpenAI Codex, Cursor, OpenCode, Gemini CLI, Google Antigravity, and CI runners) rather than coding agent runtimes themselves.",
        "",
        "## Why CLIs for AI Agents? (The Inner-Loop Token Economics)",
        "",
        "Connecting five large MCP servers upfront can inject **15,000 to 55,000+ tokens** of JSON tool schemas into every conversation turn before an agent reads a single file. By contrast, frontier models are natively pre-trained on shell composition, exit codes, and `--help` progressive discovery. Pairing a deterministic CLI with a compact `SKILL.md` (or `--describe` introspection) keeps idle context cost near zero while preserving Unix pipe composability.",
        "",
        "| Dimension | Agent-First CLI (+ `SKILL.md`) | Raw Multi-Tool MCP Server |",
        "| :--- | :--- | :--- |",
        "| **Idle Context Footprint** | **~100 - 800 tokens** (pulled on demand via `--help` or `SKILL.md`) | **15,000 - 55,000+ tokens** (full schemas preloaded every turn) |",
        "| **Composability** | Pipes cleanly through `jq`, `rg`, `duckdb`, files, and exit codes | Isolated JSON-RPC turns routed back through LLM context |",
        "| **Model Alignment** | High (billions of shell & CLI traces in pre-training corpora) | Runtime-only schema interpretation |",
        "| **Execution Latency** | Native binary cold start (`< 10 - 50 ms`) | Daemon / stdio / HTTP transport + multi-turn round-trips |",
        "| **Best Architectural Fit** | **Developer inner loop**: code, git, builds, browsers, DBs, headless engines | **Enterprise outer loop**: multi-tenant OAuth gateways, hosted SaaS governance |",
        "",
        "## The 5 Hallmarks of an Agent-First CLI",
        "",
        "Tools in this catalog are tagged against five concrete **Agent DX** capabilities:",
        "",
        "1. **`json` (Structured Output)**: Emits `--json`, NDJSON, or SARIF mapped cleanly to schemas instead of forcing fragile regex parsing on ANSI tables.",
        "2. **`non-interactive` (Zero TTY Lockups)**: Bypasses interactive prompts, spinners, and `less` pagers via `--yes`, `--no-input`, or non-TTY auto-detection.",
        "3. **`token-lean` (Context-Window Discipline)**: Supports field masks (`--fields`, `--jq`), compact accessibility/AST trees, or output compaction.",
        "4. **`dry-run` (Rehearsal & Rollback Safety)**: Provides `--dry-run`, read-only audit modes, transactional rollbacks, and semantic non-zero exit codes.",
        "5. **`headless` / `single-binary` / `skill-md`**: Operates without heavy desktop GUIs and ships concise `SKILL.md` invariants or self-describing subcommands.",
        "",
        "## Quick-Pick Matrix by Agent Task",
        "",
        "| When an AI Agent Needs To... | Recommended CLI Choices | Key Agent Ergonomics |",
        "| :--- | :--- | :--- |",
        "| Slash noisy shell & test output by 60-90% | `rtk`, `context-mode`, `tokenjuice` | Transparent command hooks & token compaction |",
        "| Turn legacy Unix text output into JSON | `jc`, `jq`, `yq` | Parses 100+ standard CLI outputs into typed JSON |",
        "| Map or refactor a large repo without brute-force reads | `ast-grep`, `graphify`, `repomix`, `ripwire` | Tree-sitter AST rewrites & structural code graphs |",
        "| Drive a browser or test web UIs in low tokens | `agent-browser`, `Lightpanda`, `obscura` | Compact AXTree `@eN` refs & sub-second headless CDP |",
        "| Isolate parallel coding agents across branches | `worktrunk`, `jj`, `gh` | Conflict-tolerant VCS, `jj undo`, & worktree automation |",
        "| Diagnose CI/CD builds & cloud deployments | `jops`, `dagger`, `act`, `wrangler` | Queue-to-run correlation, local CI parity & JSON logs |",
        "| Edit Office docs, Google Workspace, or SQL schemas | `OfficeCLI`, `gws`, `duckdb`, `atlas` | Headless `.docx`/`.xlsx` edits, Discovery JSON & schema diffs |",
        "| Model 3D geometry, diagrams, or audit responsive UIs | `Sculta`, `Typst`, `D2`, `ProfileCraft` | 1.2 MB Rust 3D kernel with rollback & 4-mode Playwright checks |",
        "| Audit `SKILL.md` files, HTTP APIs, or perf regressions | `SkillSpector`, `agnix`, `hurl`, `fast-anything` | Static/SARIF skill scanning, plain-text HTTP asserts & perf proofs |",
        "",
        "## Contents",
        "",
    ]

    for cat in categories:
        anchor = slugify_heading(cat["title"])
        lines.append(f"- [{cat['title']}](#{anchor}) ({len(cat['items'])})")
    lines.extend(
        [
            "- [Machine-Readable Discovery (`llms.txt`)](#machine-readable-discovery-llmstxt)",
            "- [Contributing](#contributing)",
            "- [License](#license)",
            "",
        ]
    )

    for cat in categories:
        lines.append(f"## {cat['title']}")
        lines.append("")
        lines.append(f"_{cat['summary']}_")
        lines.append("")
        for item in cat["items"]:
            cmd_part = f"`{item['command']}` · " if item.get("command") else ""
            trait_badges = " ".join(f"`{t}`" for t in item["traits"])
            meta = f"({cmd_part}{item['language']} · {trait_badges})"
            lines.append(f"- **[{item['name']}]({item['url']})** {meta} - {item['description']}")
        lines.append("")

    lines.extend(
        [
            "## Machine-Readable Discovery (`llms.txt`)",
            "",
            "Coding agents can fetch the compact plain-Markdown index directly without HTML chrome:",
            "",
            "```bash",
            "curl -sL https://raw.githubusercontent.com/PerrinYong/awesome-cli-for-agents/main/llms.txt",
            "```",
            "",
            "Both `README.md` and `llms.txt` are compiled from [`data/catalog.json`](data/catalog.json) via [`scripts/build.py`](scripts/build.py) and verified on every commit by GitHub Actions.",
            "",
            "## Contributing",
            "",
            "Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for the Agent-First CLI inclusion rubric, scope boundaries, and instructions on updating `data/catalog.json`.",
            "",
            "## License",
            "",
            "To the extent possible under law, [Perrin Yong](https://www.pystone.net/en/) ([`@PerrinYong`](https://github.com/PerrinYong)) has waived all copyright and related or neighboring rights to this work under [CC0 1.0 Universal](LICENSE).",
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
