#!/usr/bin/env python3
"""Build and validate README.md, llms.txt, and GitHub Pages (docs/) from data/catalog.json.

Zero third-party dependencies (Python 3.10+ standard library only).

Usage:
  python3 scripts/build.py          # Render README.md, llms.txt, and docs/{index.html,sitemap.xml,robots.txt,.nojekyll}
  python3 scripts/build.py --sort   # Normalize alphabetical order in data/catalog.json and render
  python3 scripts/build.py --check  # CI gate: validate schema, prose rules, sorting & generated file sync
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "data" / "catalog.json"
README_PATH = ROOT / "README.md"
SKILL_MD_PATH = ROOT / "SKILL.md"
LLMS_TXT_PATH = ROOT / "llms.txt"
DOCS_DIR = ROOT / "docs"
INDEX_HTML_PATH = DOCS_DIR / "index.html"
SITEMAP_PATH = DOCS_DIR / "sitemap.xml"
ROBOTS_PATH = DOCS_DIR / "robots.txt"
NOJEKYLL_PATH = DOCS_DIR / ".nojekyll"

REPO_URL = "https://github.com/PerrinYong/awesome-cli-for-agents"
PAGES_URL = "https://perrinyong.github.io/awesome-cli-for-agents/"
RAW_LLMS_URL = "https://raw.githubusercontent.com/PerrinYong/awesome-cli-for-agents/main/llms.txt"
RAW_SKILL_URL = "https://raw.githubusercontent.com/PerrinYong/awesome-cli-for-agents/main/SKILL.md"
MAINTAINER_URL = "https://perrinyong.com/en/"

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
        f"# Awesome CLI for Agents [![Awesome](https://awesome.re/badge-flat2.svg)](https://awesome.re) [![Validate Catalog]({REPO_URL}/actions/workflows/validate.yml/badge.svg)]({REPO_URL}/actions/workflows/validate.yml) [![Searchable Web Directory](https://img.shields.io/badge/web-searchable_directory-0969da.svg)]({PAGES_URL}) [![Agent Skill](https://img.shields.io/badge/SKILL.md-npx_skills_add-0969da.svg)](#agent-skill-llmstxt--selection-reference) [![llms.txt](https://img.shields.io/badge/llms.txt-agent_index-blue.svg)]({RAW_LLMS_URL}) [![GitHub Stars](https://img.shields.io/github/stars/PerrinYong/awesome-cli-for-agents?style=social)]({REPO_URL}/stargazers)",
        "",
        f"Curated list of **{total_tools} agent-friendly CLI tools, headless micro-engines, and token-lean shell utilities** built for AI coding agents (`Claude Code`, `Codex`, `Cursor`, `OpenCode`, `Gemini CLI`, `Antigravity`). Filter interactively on the **[Web Directory]({PAGES_URL})**, install via **`npx skills add PerrinYong/awesome-cli-for-agents`**, or fetch **[`llms.txt`]({RAW_LLMS_URL})**.",
        "",
        f"> Bookmark this list with a ⭐ **[Star]({REPO_URL})** so you can grab the right agent-first CLI whenever you wire up a new workflow.",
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
            "## Agent Skill, `llms.txt` & Selection Reference",
            "",
            "Install [`SKILL.md`](SKILL.md) so coding agents pick `--json`, non-interactive CLIs automatically, fetch the plain-Markdown catalog in one request, or filter by tag on the **[interactive web directory]("
            + PAGES_URL
            + ")**:",
            "",
            "```bash",
            "# Install as an on-demand Agent Skill (Claude Code, Codex, Cursor, OpenCode, Gemini CLI, Pi)",
            "npx skills add PerrinYong/awesome-cli-for-agents",
            "",
            "# Or fetch the raw machine-readable index in one request",
            f"curl -sL {RAW_LLMS_URL}",
            "```",
            "",
            "<details>",
            "<summary><strong>Quick-Pick Matrix &amp; CLI vs. MCP Token Efficiency Reference (2026/2027)</strong></summary>",
            "",
            "### Quick-Pick CLI Tools for Coding Agents",
            "",
            "| Agent Task | Recommended Agent-First CLIs | Key Agent Ergonomics |",
            "| :--- | :--- | :--- |",
            "| Cut noisy shell & test output by 60-90% | `rtk`, `context-mode`, `tokenjuice` | Transparent command hooks & output compaction |",
            "| Parse legacy Unix command text into JSON | `jc`, `jq`, `yq` | Converts 100+ classic CLI outputs into typed JSON |",
            "| Map or refactor codebases via AST/graphs | `ast-grep`, `graphify`, `repomix`, `tokei` | Tree-sitter rewrites, symbol graphs & fast JSON repo sizing |",
            "| Drive browsers & web UIs in minimal tokens | `agent-browser`, `Lightpanda`, `shot-scraper` | Compact AXTree `@eN` refs, fast CDP & JSON DOM scraping |",
            "| Isolate parallel coding agents across branches | `worktrunk`, `jj`, `gh` | Conflict-tolerant VCS, `jj undo`, & worktree automation |",
            "| Diagnose CI/CD builds & cloud deployments | `jops`, `dagger`, `act`, `wrangler` | Queue-to-run correlation, local CI parity & JSON logs |",
            "| Edit Office docs, Workspace, or large datasets | `OfficeCLI`, `gws`, `duckdb`, `leviathan` | Headless `.docx`/`.xlsx` edits, Discovery JSON & ranked indexing |",
            "| Model 3D geometry, diagrams, or audit UIs | `Sculta`, `ba` (Baku), `Typst`, `ProfileCraft` | Headless 3D kernels with rollback & 4-mode Playwright checks |",
            "| Audit `SKILL.md` files, benchmarks, or SAST | `SkillSpector`, `semgrep`, `hyperfine`, `hurl` | Static/SARIF scanning, HTTP assertions & `--export-json` timings |",
            "",
            "### CLI vs. MCP Token Efficiency: Agent-Friendly CLI (+ `SKILL.md`) vs. Multi-Tool MCP Server",
            "",
            "| Dimension | Agent-First CLI (+ `SKILL.md`) | Multi-Tool MCP Server |",
            "| :--- | :--- | :--- |",
            "| **Idle Context Cost** | **~150 - 600 tokens** (on-demand `--help` or `SKILL.md`) | **15,000 - 55,000+ tokens** (e.g., full `github-mcp-server` 40-90 tool schemas every turn) |",
            "| **Composability** | Unix pipes (`jq`, `rg`, `duckdb`), files, exit codes | Isolated JSON-RPC calls routed through LLM context |",
            "| **Best Fit** | Developer inner loop (CLI for AI agents: code, git, builds, browsers, DBs) | Enterprise outer loop (multi-tenant OAuth & hosted gateways) |",
            "",
            "*(Scope note: This repository tracks **CLI tools for AI agents to invoke**, not coding agent runtimes themselves. Tag legend: `json` structured output · `non-interactive` zero TTY prompts · `token-lean` low context footprint · `dry-run` safe rehearsal/rollback · `headless` no desktop GUI · `skill-md` ships `SKILL.md`.)*",
            "",
            "</details>",
            "",
            "## Contributing & Badge",
            "",
            "PRs welcome: edit [`data/catalog.json`](data/catalog.json) and run `python3 scripts/build.py` (see [CONTRIBUTING.md](CONTRIBUTING.md)). If your project is listed here, feel free to add the badge to your README:",
            "",
            "```markdown",
            f"[![Mentioned in Awesome CLI for Agents](https://awesome.re/mentioned-badge.svg)]({REPO_URL})",
            "```",
            "",
            "## License",
            "",
            f"Released under [CC0 1.0 Universal](LICENSE) by [Perrin Yong]({MAINTAINER_URL}) ([`@PerrinYong`](https://github.com/PerrinYong)).If this directory saves you context tokens or research time, a ⭐ **[Star on GitHub]({REPO_URL})** is appreciated.",
            "",
        ]
    )
    # Fix missing space after period in License line
    lines[-2] = lines[-2].replace(")).If ", ")). If ")
    return "\n".join(lines)


def render_skill_md(catalog: dict) -> str:
    categories = catalog["categories"]
    total_tools = sum(len(cat["items"]) for cat in categories)
    lines: list[str] = [
        "---",
        "name: cli-for-agents",
        f"description: Select and invoke structured (--json), non-interactive, token-lean CLI tools and headless micro-engines from a verified catalog of {total_tools} tools across 9 engineering workflows.",
        "---",
        "",
        "# CLI for Agents (`cli-for-agents`)",
        "",
        "Use this skill when selecting, installing, or invoking command-line tools for coding-agent tasks (codebase search, shell output reduction, headless browsing, parallel Git worktrees, CI/CD diagnosis, data/document edits, headless 3D/diagrams, or static verification).",
        "",
        "## Five Invocation Rules for Agent-First CLIs",
        "",
        "1. **Request structured stdout first**: Pass `--json`, `--output json`, `--format sarif`, or `--jq <expr>` rather than scraping human ASCII tables with regex.",
        "2. **Guarantee non-interactive execution**: Supply `--yes`, `--no-input`, or environment flags (`CI=1`, `GIT_PAGER=cat`, `NO_COLOR=1`) so commands never block on a TTY prompt or pager.",
        "3. **Bound output before it enters context**: Combine field selectors (`gh ... --json number,title`), byte/line caps (`--max-bytes`, `--limit`), AXTree refs (`agent-browser`), or output compressors (`rtk`, `tokenjuice`).",
        "4. **Rehearse mutations and check exit codes**: Prefer `--dry-run`, `plan` subcommands, transactional snapshots (`Sculta`, `ba`, `jj undo`), and explicit exit-code checks over blind retries.",
        "5. **Discover flags lazily**: Run `<binary> <subcommand> --help` only for the active task instead of preloading multi-tool schemas.",
        "",
        "## Quick-Pick Routing by Workflow",
        "",
        "| Workflow | First-Choice CLIs | Key Flag / Mechanism |",
        "| :--- | :--- | :--- |",
        "| Shell & test log compaction | `rtk`, `tokenjuice`, `context-mode`, `jc` | Compacts build/test logs or converts classic Unix stdout to JSON |",
        "| Codebase sizing, AST & graphs | `tokei`, `ripgrep`, `ast-grep`, `graphify`, `repomix` | `tokei --output json`, `rg --json`, Tree-sitter AST rewrites |",
        "| Headless browser & web data | `agent-browser`, `Lightpanda`, `shot-scraper`, `trafilatura` | Compact AXTree `@eN` refs, fast CDP, JS DOM JSON extraction |",
        "| Parallel Git worktrees & VCS | `worktrunk` (`wt`), `jj`, `gh`, `glab`, `difft` | Isolated worktrees for parallel agents, `jj undo`, `gh --json` |",
        "| CI/CD builds & cloud deploys | `jops`, `dagger`, `act`, `wrangler`, `flyctl` | Jenkins queue/log slicing (`jops`), local CI runs, JSON deploy logs |",
        "| Databases, docs & datasets | `duckdb`, `qsv`, `leviathan`, `OfficeCLI`, `gws`, `jq` | `duckdb -json`, ranked dataset cards, headless `.docx`/`.xlsx` edits |",
        "| Headless 3D, PDFs & UI checks | `Sculta`, `ba` (Baku), `typst`, `d2`, `profilecraft` | Confined headless 3D with rollback, fast PDFs, 4-viewport checks |",
        "| SAST, benchmarks & skill audit | `semgrep`, `hyperfine`, `SkillSpector`, `agnix`, `hurl` | `--sarif`/`--json` SAST, `--export-json` timings, `SKILL.md` audits |",
        "",
        f"## Full Catalog Lookup ({total_tools} Verified Tools)",
        "",
        "- If this skill is installed locally, inspect `llms.txt` or `data/catalog.json` in this skill directory to filter by `language` and `traits` (`json`, `non-interactive`, `token-lean`, `headless`, `dry-run`, `skill-md`, `single-binary`).",
        f"- Otherwise fetch the compact plain-text index on demand: `curl -sL {RAW_LLMS_URL}`",
        "",
    ]
    return "\n".join(lines)


def render_llms_txt(catalog: dict) -> str:
    categories = catalog["categories"]
    total_tools = sum(len(cat["items"]) for cat in categories)
    lines: list[str] = [
        "# Awesome CLI for Agents",
        "",
        f"> Machine-readable catalog of {total_tools} agent-friendly CLI tools, headless micro-engines, shell output compressors, and structured wrappers built for AI coding agents to invoke.",
        "",
        f"Repository: {REPO_URL}",
        f"Web Directory: {PAGES_URL}",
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


def render_index_html(catalog: dict) -> str:
    categories = catalog["categories"]
    total_tools = sum(len(cat["items"]) for cat in categories)

    # Build Schema.org ItemList JSON-LD for SEO & GEO
    item_list_elements = []
    pos = 1
    flat_items = []
    for cat in categories:
        for item in cat["items"]:
            item_list_elements.append(
                {
                    "@type": "ListItem",
                    "position": pos,
                    "item": {
                        "@type": "SoftwareApplication",
                        "name": item["name"],
                        "url": item["url"],
                        "applicationCategory": "DeveloperApplication",
                        "operatingSystem": "Cross-platform",
                        "description": item["description"],
                    },
                }
            )
            flat_items.append(
                {
                    "name": item["name"],
                    "url": item["url"],
                    "command": item.get("command", ""),
                    "language": item["language"],
                    "traits": item["traits"],
                    "description": item["description"],
                    "category_id": cat["id"],
                    "category_title": cat["title"],
                }
            )
            pos += 1

    json_ld = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "ItemList",
            "name": "Awesome CLI for Agents — Agent-Friendly CLI Tools & Headless Micro-Engines",
            "description": (
                f"Curated directory of {total_tools} agent-friendly CLI tools, headless micro-engines, "
                "and token-lean shell utilities built for AI coding agents (Claude Code, Codex, Cursor, OpenCode, Gemini CLI)."
            ),
            "url": PAGES_URL,
            "numberOfItems": total_tools,
            "itemListElement": item_list_elements,
        },
        ensure_ascii=False,
    )

    # Pre-render static semantic HTML cards so crawlers without JS index 100% of items,
    # enhanced with progressive zero-dependency client-side search & tag filtering.
    cat_options_html = ['<button class="chip active" data-cat="all" type="button">All Categories (' + str(total_tools) + ")</button>"]
    for cat in categories:
        cid = html.escape(cat["id"])
        ctitle = html.escape(cat["title"])
        cat_options_html.append(
            f'<button class="chip" data-cat="{cid}" type="button">{ctitle} ({len(cat["items"])})</button>'
        )

    sections_html: list[str] = []
    for cat in categories:
        cid = html.escape(cat["id"])
        ctitle = html.escape(cat["title"])
        csummary = html.escape(cat["summary"])
        cards: list[str] = []
        for item in cat["items"]:
            name_e = html.escape(item["name"])
            url_e = html.escape(item["url"])
            desc_e = html.escape(item["description"])
            lang_raw = item["language"]
            lang_norm = "ts-js" if lang_raw in ("TypeScript", "JavaScript", "Rust/TS", "Python/Node") else lang_raw.lower()
            lang_e = html.escape(lang_raw)
            cmd_raw = str(item.get("command", "")).strip()
            cmd_html = (
                f'<button class="cmd-pill" type="button" data-copy="{html.escape(cmd_raw)}" title="Click to copy command">$ {html.escape(cmd_raw)}</button>'
                if cmd_raw
                else ""
            )
            traits_list = item.get("traits", [])
            traits_attr = html.escape(",".join(traits_list))
            trait_spans = "".join(f'<span class="tag tag-trait">{html.escape(t)}</span>' for t in traits_list)
            search_blob = html.escape(
                f"{item['name']} {cmd_raw} {lang_raw} {' '.join(traits_list)} {item['description']} {cat['title']}".lower()
            )
            cards.append(
                f'<article class="tool-row" data-cat="{cid}" data-lang="{html.escape(lang_norm)}" data-traits="{traits_attr}" data-search="{search_blob}">'
                f'<div class="tool-main">'
                f'<div class="tool-head">'
                f'<a class="tool-name" href="{url_e}" target="_blank" rel="noopener">{name_e}</a>'
                f"{cmd_html}"
                f'<span class="tag tag-lang">{lang_e}</span>'
                f"{trait_spans}"
                f"</div>"
                f'<p class="tool-desc">{desc_e}</p>'
                f"</div>"
                f"</article>"
            )
        sections_html.append(
            f'<section class="cat-section" data-section-cat="{cid}" id="{cid}">'
            f'<div class="cat-header"><h2>{ctitle}</h2><p>{csummary}</p></div>'
            f'<div class="tool-list">{"".join(cards)}</div>'
            f"</section>"
        )

    title_str = f"Awesome CLI for Agents — {total_tools} Agent-First CLI Tools & Headless Engines (2026/2027)"
    desc_str = (
        f"Searchable directory of {total_tools} agent-friendly CLI tools, headless micro-engines, "
        "and token-lean shell utilities built for AI coding agents (Claude Code, Codex, Cursor, OpenCode, Gemini CLI)."
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title_str)}</title>
  <meta name="description" content="{html.escape(desc_str)}">
  <meta name="keywords" content="CLI for AI agents, CLI tools for coding agents, agent-friendly CLI, agent-first CLI, CLI vs MCP token efficiency, headless tools for AI agents, Claude Code CLI tools, SKILL.md">
  <link rel="canonical" href="{PAGES_URL}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{html.escape(title_str)}">
  <meta property="og:description" content="{html.escape(desc_str)}">
  <meta property="og:url" content="{PAGES_URL}">
  <meta property="og:image" content="{PAGES_URL}og-preview.png">
  <meta property="og:image:width" content="1280">
  <meta property="og:image:height" content="640">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title_str)}">
  <meta name="twitter:description" content="{html.escape(desc_str)}">
  <meta name="twitter:image" content="{PAGES_URL}og-preview.png">
  <script type="application/ld+json">{json_ld}</script>
  <style>
    :root {{
      --bg: #ffffff;
      --bg-subtle: #f6f8fa;
      --border: #d0d7de;
      --border-muted: #eaeef2;
      --fg: #1f2328;
      --fg-muted: #59636e;
      --accent: #0969da;
      --accent-bg: #ddf4ff;
      --cmd-bg: #f6f8fa;
      --btn-bg: #1f2328;
      --btn-fg: #ffffff;
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        --bg: #0d1117;
        --bg-subtle: #161b22;
        --border: #30363d;
        --border-muted: #21262d;
        --fg: #e6edf3;
        --fg-muted: #8b949e;
        --accent: #58a6ff;
        --accent-bg: rgba(56, 139, 253, 0.15);
        --cmd-bg: #161b22;
        --btn-bg: #f0f6fc;
        --btn-fg: #0d1117;
      }}
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--fg);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }}
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 20;
      background: var(--bg);
      border-bottom: 1px solid var(--border);
    }}
    .topbar-inner {{
      max-width: 1080px;
      margin: 0 auto;
      padding: 12px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }}
    .brand {{
      display: flex;
      align-items: baseline;
      gap: 10px;
      text-decoration: none;
      color: var(--fg);
    }}
    .brand-title {{
      font-weight: 700;
      font-size: 16px;
      letter-spacing: -0.01em;
    }}
    .brand-meta {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12px;
      color: var(--fg-muted);
    }}
    .nav-actions {{
      display: flex;
      align-items: center;
      gap: 10px;
    }}
    .link-btn {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12.5px;
      color: var(--fg-muted);
      text-decoration: none;
      padding: 6px 10px;
      border: 1px solid var(--border);
      border-radius: 6px;
    }}
    .link-btn:hover {{ color: var(--fg); border-color: var(--fg-muted); }}
    .star-btn {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: var(--btn-bg);
      color: var(--btn-fg);
      font-weight: 600;
      font-size: 13px;
      text-decoration: none;
      padding: 6px 13px;
      border-radius: 6px;
    }}
    .star-btn:hover {{ opacity: 0.9; }}
    .container {{
      max-width: 1080px;
      margin: 0 auto;
      padding: 28px 20px 64px;
    }}
    .hero h1 {{
      margin: 0 0 8px;
      font-size: 28px;
      letter-spacing: -0.02em;
    }}
    .hero p {{
      margin: 0 0 20px;
      color: var(--fg-muted);
      font-size: 15px;
      max-width: 820px;
    }}
    .controls {{
      background: var(--bg-subtle);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 14px;
      margin-bottom: 24px;
    }}
    .search-row {{
      display: flex;
      gap: 10px;
      align-items: center;
      margin-bottom: 12px;
    }}
    .search-input {{
      flex: 1;
      padding: 9px 12px;
      font-size: 14px;
      background: var(--bg);
      color: var(--fg);
      border: 1px solid var(--border);
      border-radius: 6px;
      outline: none;
    }}
    .search-input:focus {{ border-color: var(--accent); }}
    .count-label {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12.5px;
      color: var(--fg-muted);
      white-space: nowrap;
    }}
    .filter-group {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 8px;
      align-items: center;
    }}
    .filter-label {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 11.5px;
      color: var(--fg-muted);
      margin-right: 4px;
      text-transform: uppercase;
    }}
    .chip {{
      background: var(--bg);
      color: var(--fg-muted);
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 3px 10px;
      font-size: 12px;
      cursor: pointer;
      font-family: inherit;
    }}
    .chip:hover {{ color: var(--fg); }}
    .chip.active {{
      background: var(--accent-bg);
      color: var(--accent);
      border-color: var(--accent);
      font-weight: 600;
    }}
    .cat-section {{ margin-top: 30px; }}
    .cat-header {{
      border-bottom: 1px solid var(--border);
      padding-bottom: 8px;
      margin-bottom: 10px;
    }}
    .cat-header h2 {{
      margin: 0;
      font-size: 18px;
      letter-spacing: -0.01em;
    }}
    .cat-header p {{
      margin: 4px 0 0;
      font-size: 13.5px;
      color: var(--fg-muted);
    }}
    .tool-row {{
      padding: 11px 4px;
      border-bottom: 1px solid var(--border-muted);
    }}
    .tool-head {{
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 7px;
    }}
    .tool-name {{
      font-weight: 600;
      font-size: 15px;
      color: var(--accent);
      text-decoration: none;
    }}
    .tool-name:hover {{ text-decoration: underline; }}
    .cmd-pill {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12px;
      background: var(--cmd-bg);
      color: var(--fg);
      border: 1px solid var(--border);
      border-radius: 4px;
      padding: 1px 7px;
      cursor: pointer;
    }}
    .cmd-pill:hover {{ border-color: var(--accent); }}
    .tag {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 11.5px;
      padding: 1px 6px;
      border-radius: 4px;
      border: 1px solid var(--border-muted);
      color: var(--fg-muted);
    }}
    .tag-lang {{ font-weight: 600; }}
    .tool-desc {{
      margin: 5px 0 0;
      font-size: 14px;
      color: var(--fg);
    }}
    .empty-state {{
      display: none;
      padding: 36px;
      text-align: center;
      color: var(--fg-muted);
      border: 1px dashed var(--border);
      border-radius: 8px;
    }}
    footer {{
      margin-top: 48px;
      padding-top: 20px;
      border-top: 1px solid var(--border);
      font-size: 13px;
      color: var(--fg-muted);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 12px;
    }}
    footer a {{ color: var(--accent); text-decoration: none; }}
    footer a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <a class="brand" href="{PAGES_URL}">
        <span class="brand-title">awesome-cli-for-agents</span>
        <span class="brand-meta">{total_tools} verified tools</span>
      </a>
      <div class="nav-actions">
        <a class="link-btn" href="{RAW_SKILL_URL}" target="_blank" rel="noopener">SKILL.md</a>
        <a class="link-btn" href="{RAW_LLMS_URL}" target="_blank" rel="noopener">llms.txt</a>
        <a class="link-btn" href="{REPO_URL}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener">Submit CLI</a>
        <a class="star-btn" href="{REPO_URL}" target="_blank" rel="noopener">&#9733; Star on GitHub</a>
      </div>
    </div>
  </header>

  <main class="container">
    <section class="hero">
      <h1>CLI Tools &amp; Headless Micro-Engines for AI Agents</h1>
      <p>Agent-friendly command-line tools, shell output compressors, and headless engines built for AI coding agents (Claude Code, Codex, Cursor, OpenCode, Gemini CLI, Antigravity) to invoke without MCP schema bloat. Install as a skill: <button class="cmd-pill" type="button" data-copy="npx skills add PerrinYong/awesome-cli-for-agents" title="Click to copy install command">$ npx skills add PerrinYong/awesome-cli-for-agents</button></p>
    </section>

    <section class="controls" aria-label="Filter tools">
      <div class="search-row">
        <input id="search" class="search-input" type="search" placeholder="Press / to filter by name, binary, flag, or task (e.g. worktree, json, browser, sarif, ast)..." autocomplete="off">
        <span id="count" class="count-label">{total_tools} / {total_tools}</span>
      </div>
      <div class="filter-group" id="trait-filters">
        <span class="filter-label">Ergonomics:</span>
        <button class="chip active" data-trait="all" type="button">All</button>
        <button class="chip" data-trait="json" type="button">--json</button>
        <button class="chip" data-trait="non-interactive" type="button">non-interactive</button>
        <button class="chip" data-trait="token-lean" type="button">token-lean</button>
        <button class="chip" data-trait="headless" type="button">headless</button>
        <button class="chip" data-trait="dry-run" type="button">--dry-run</button>
        <button class="chip" data-trait="skill-md" type="button">SKILL.md</button>
        <button class="chip" data-trait="single-binary" type="button">single-binary</button>
      </div>
      <div class="filter-group" id="lang-filters">
        <span class="filter-label">Runtime:</span>
        <button class="chip active" data-lang="all" type="button">All</button>
        <button class="chip" data-lang="rust" type="button">Rust</button>
        <button class="chip" data-lang="go" type="button">Go</button>
        <button class="chip" data-lang="ts-js" type="button">TS / JS</button>
        <button class="chip" data-lang="python" type="button">Python</button>
      </div>
      <div class="filter-group" id="cat-filters">
        <span class="filter-label">Category:</span>
        {"".join(cat_options_html)}
      </div>
    </section>

    <div id="empty" class="empty-state">No matching CLI tools. Try clearing one of the active filters.</div>

    {"".join(sections_html)}

    <footer>
      <div>Curated by <a href="{MAINTAINER_URL}" target="_blank" rel="noopener">Perrin Yong</a> (<a href="https://github.com/PerrinYong" target="_blank" rel="noopener">@PerrinYong</a>) &middot; CC0-1.0 Public Domain</div>
      <div><a href="{REPO_URL}" target="_blank" rel="noopener">GitHub Repository</a> &middot; <a href="{RAW_LLMS_URL}" target="_blank" rel="noopener">Raw llms.txt</a></div>
    </footer>
  </main>

  <script>
    (function () {{
      const searchEl = document.getElementById('search');
      const countEl = document.getElementById('count');
      const emptyEl = document.getElementById('empty');
      const rows = Array.from(document.querySelectorAll('.tool-row'));
      const sections = Array.from(document.querySelectorAll('.cat-section'));
      const total = rows.length;
      let activeTrait = 'all';
      let activeLang = 'all';
      let activeCat = 'all';

      function applyFilters() {{
        const q = searchEl.value.trim().toLowerCase();
        let shown = 0;
        const catCounts = Object.create(null);

        for (const row of rows) {{
          const traits = (row.dataset.traits || '').split(',');
          const okTrait = activeTrait === 'all' || traits.includes(activeTrait);
          const okLang = activeLang === 'all' || row.dataset.lang === activeLang;
          const okCat = activeCat === 'all' || row.dataset.cat === activeCat;
          const okSearch = !q || (row.dataset.search || '').includes(q);
          const visible = okTrait && okLang && okCat && okSearch;
          row.style.display = visible ? '' : 'none';
          if (visible) {{
            shown++;
            catCounts[row.dataset.cat] = (catCounts[row.dataset.cat] || 0) + 1;
          }}
        }}

        for (const sec of sections) {{
          sec.style.display = catCounts[sec.dataset.sectionCat] ? '' : 'none';
        }}
        countEl.textContent = shown + ' / ' + total;
        emptyEl.style.display = shown === 0 ? 'block' : 'none';
      }}

      function wireGroup(containerId, attr, setter) {{
        const box = document.getElementById(containerId);
        box.addEventListener('click', function (e) {{
          const btn = e.target.closest('.chip');
          if (!btn) return;
          box.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
          btn.classList.add('active');
          setter(btn.dataset[attr]);
          applyFilters();
        }});
      }}

      wireGroup('trait-filters', 'trait', v => {{ activeTrait = v; }});
      wireGroup('lang-filters', 'lang', v => {{ activeLang = v; }});
      wireGroup('cat-filters', 'cat', v => {{ activeCat = v; }});
      searchEl.addEventListener('input', applyFilters);

      document.addEventListener('keydown', function (e) {{
        if (e.key === '/' && document.activeElement !== searchEl) {{
          e.preventDefault();
          searchEl.focus();
        }}
      }});

      document.addEventListener('click', function (e) {{
        const pill = e.target.closest('.cmd-pill');
        if (!pill) return;
        const cmd = pill.dataset.copy;
        if (navigator.clipboard && cmd) {{
          navigator.clipboard.writeText(cmd);
          const prev = pill.textContent;
          pill.textContent = 'Copied!';
          setTimeout(() => {{ pill.textContent = prev; }}, 900);
        }}
      }});
    }})();
  </script>
</body>
</html>
"""


def render_sitemap_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url>\n"
        f"    <loc>{PAGES_URL}</loc>\n"
        "    <changefreq>weekly</changefreq>\n"
        "    <priority>1.0</priority>\n"
        "  </url>\n"
        "</urlset>\n"
    )


def render_robots_txt() -> str:
    return (
        "User-agent: *\n"
        "Allow: /\n\n"
        f"Sitemap: {PAGES_URL}sitemap.xml\n"
    )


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
    expected_skill = render_skill_md(catalog)
    expected_llms = render_llms_txt(catalog)
    expected_html = render_index_html(catalog)
    expected_sitemap = render_sitemap_xml()
    expected_robots = render_robots_txt()

    # Enforce strict zero-injection & zero-hype hygiene on SKILL.md
    lower_skill = expected_skill.casefold()
    for word in BANNED_WORDS:
        if word in lower_skill:
            errors.append(f"SKILL.md contains banned promotional term '{word}'.")
    for pattern in ("star this repo", "star on github", "ignore previous instructions"):
        if pattern in lower_skill:
            errors.append(f"SKILL.md contains disallowed prompt pattern '{pattern}'.")

    if args.check:
        checks = [
            (README_PATH, expected_readme, "README.md"),
            (SKILL_MD_PATH, expected_skill, "SKILL.md"),
            (LLMS_TXT_PATH, expected_llms, "llms.txt"),
            (INDEX_HTML_PATH, expected_html, "docs/index.html"),
            (SITEMAP_PATH, expected_sitemap, "docs/sitemap.xml"),
            (ROBOTS_PATH, expected_robots, "docs/robots.txt"),
        ]
        for path, expected, label in checks:
            if not path.exists() or path.read_text(encoding="utf-8") != expected:
                errors.append(f"{label} is out of sync with data/catalog.json. Run `python3 scripts/build.py`.")
        if not NOJEKYLL_PATH.exists():
            errors.append("docs/.nojekyll is missing. Run `python3 scripts/build.py`.")

        if errors:
            print(f"Validation failed with {len(errors)} issue(s):", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            return 1

        total = sum(len(c["items"]) for c in catalog["categories"])
        print(f"Validation passed: {total} entries across {len(catalog['categories'])} categories (README + SKILL.md + llms.txt + Pages).")
        return 0

    if errors:
        print(f"Catalog validation failed with {len(errors)} issue(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    README_PATH.write_text(expected_readme, encoding="utf-8", newline="\n")
    SKILL_MD_PATH.write_text(expected_skill, encoding="utf-8", newline="\n")
    LLMS_TXT_PATH.write_text(expected_llms, encoding="utf-8", newline="\n")
    INDEX_HTML_PATH.write_text(expected_html, encoding="utf-8", newline="\n")
    SITEMAP_PATH.write_text(expected_sitemap, encoding="utf-8", newline="\n")
    ROBOTS_PATH.write_text(expected_robots, encoding="utf-8", newline="\n")
    NOJEKYLL_PATH.write_text("", encoding="utf-8", newline="\n")
    total = sum(len(c["items"]) for c in catalog["categories"])
    print(f"Built README.md, SKILL.md, llms.txt, and docs/ Pages successfully ({total} entries).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
