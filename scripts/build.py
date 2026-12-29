#!/usr/bin/env python3
"""Build and validate README.md, README.zh-CN.md, SKILL.md, llms.txt, and GitHub Pages (docs/).

Zero third-party dependencies (Python 3.10+ standard library only).

Usage:
  python3 scripts/build.py          # Render all READMEs, SKILL.md, llms.txt, and docs/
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
README_ZH_PATH = ROOT / "README.zh-CN.md"
SKILL_MD_PATH = ROOT / "SKILL.md"
PORTABLE_SKILL_MD_PATH = ROOT / "skills" / "cli-for-agents" / "SKILL.md"
PORTABLE_CATALOG_TXT_PATH = ROOT / "skills" / "cli-for-agents" / "references" / "catalog.txt"
LLMS_TXT_PATH = ROOT / "llms.txt"
DOCS_DIR = ROOT / "docs"
DOCS_LLMS_TXT_PATH = DOCS_DIR / "llms.txt"
INDEX_HTML_PATH = DOCS_DIR / "index.html"
FEED_XML_PATH = DOCS_DIR / "feed.xml"
SITEMAP_PATH = DOCS_DIR / "sitemap.xml"
ROBOTS_PATH = DOCS_DIR / "robots.txt"
NOJEKYLL_PATH = DOCS_DIR / ".nojekyll"

REPO_URL = "https://github.com/PerrinYong/awesome-cli-for-agents"
SUBMIT_ISSUE_URL = f"{REPO_URL}/issues/new?template=submit-cli.yml"
GOOD_FIRST_ISSUES_URL = f"{REPO_URL}/issues?q=is%3Aopen+is%3Aissue+label%3A%22good+first+issue%22"
PAGES_URL = "https://perrinyong.github.io/awesome-cli-for-agents/"
FEED_URL = f"{PAGES_URL}feed.xml"
RAW_LLMS_URL = "https://raw.githubusercontent.com/PerrinYong/awesome-cli-for-agents/main/llms.txt"
RAW_SKILL_URL = "https://raw.githubusercontent.com/PerrinYong/awesome-cli-for-agents/main/SKILL.md"
MAINTAINER_URL = "https://perrinyong.com/en/"
MAINTAINER_ZH_URL = "https://perrinyong.com/"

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

ALLOWED_EVIDENCE = {
    "benchmarked",
    "source-checked",
    "link-checked",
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
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def slugify_heading(title: str) -> str:
    """Match GitHub's github-slugger heading anchor algorithm."""
    slug = title.lower().strip()
    slug = re.sub(r"[^\w -]", "", slug)
    return slug.replace(" ", "-")


def slugify_tool(name: str) -> str:
    """Deterministic ASCII anchor slug for per-tool deep links (#tool-<slug>)."""
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "tool"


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
    seen_slugs: dict[str, str] = {}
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
            added = str(item.get("added", "2026-12-24")).strip()

            if not name:
                errors.append(f"Category '{title}' contains an item without 'name'.")
                continue

            name_key = name.casefold()
            if name_key in seen_names:
                errors.append(
                    f"Duplicate tool name '{name}' in '{title}' (already in '{seen_names[name_key]}')."
                )
            seen_names[name_key] = title

            tool_slug = slugify_tool(name)
            if tool_slug in seen_slugs:
                errors.append(
                    f"Duplicate tool slug '{tool_slug}' for '{name}' (collides with '{seen_slugs[tool_slug]}')."
                )
            seen_slugs[tool_slug] = name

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

            if not DATE_RE.match(added):
                errors.append(f"[{name}] Invalid 'added' date '{added}' (expected YYYY-MM-DD).")

            evidence = str(item.get("evidence", "link-checked")).strip()
            if evidence not in ALLOWED_EVIDENCE:
                errors.append(
                    f"[{name}] Unknown 'evidence' tier '{evidence}'. Allowed: {sorted(ALLOWED_EVIDENCE)}."
                )

            if "checked" in item:
                checked = str(item.get("checked", "")).strip()
                if not DATE_RE.match(checked):
                    errors.append(f"[{name}] Invalid 'checked' date '{checked}' (expected YYYY-MM-DD).")

            if "example" in item:
                example = str(item.get("example", ""))
                if not example.strip() or "\n" in example or len(example) > 180:
                    errors.append(
                        f"[{name}] 'example' must be a non-empty single line <= 180 chars."
                    )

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
        f"Curated list of **{total_tools} agent-friendly CLI tools, headless micro-engines, and token-lean shell utilities** built for AI coding agents (`Claude Code`, `Codex`, `Cursor`, `OpenCode`, `Gemini CLI`, `Antigravity`).",
        "",
        f"**English** · **[简体中文](README.zh-CN.md)** · **[Web Directory]({PAGES_URL})** · **[+ Submit a CLI (30s Form)]({SUBMIT_ISSUE_URL})** · **[Benchmarks](benchmarks/RESULTS.md)** · **[RSS Feed]({FEED_URL})**",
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
            ev = str(item.get("evidence", "link-checked"))
            ev_tag = f" `{ev}`" if ev in ("benchmarked", "source-checked") else ""
            lines.append(f"- **[{item['name']}]({item['url']})** - {item['description']}{trailing_tags}{ev_tag}")
        lines.append("")

    example_rows = [
        (item["name"], str(item.get("evidence", "link-checked")), str(item["example"]))
        for cat in categories
        for item in cat["items"]
        if item.get("example")
    ]
    if example_rows:
        lines.extend(
            [
                "<details>",
                f"<summary><strong>Copy-Paste Starter Commands ({len(example_rows)} source-checked / benchmarked entries)</strong></summary>",
                "",
                "| Tool | Evidence | Example Command (from upstream docs or checked-in fixture) |",
                "| :--- | :--- | :--- |",
            ]
        )
        for tname, tev, tex in example_rows:
            esc = tex.replace("|", "\\|")
            lines.append(f"| **{tname}** | `{tev}` | `{esc}` |")
        lines.extend(["", "</details>", ""])

    lines.extend(
        [
            "---",
            "",
            "## Agent Skill, `llms.txt` & Selection Reference",
            "",
            "Install [`SKILL.md`](SKILL.md) so coding agents pick `--json`, non-interactive CLIs automatically, fetch the plain-Markdown catalog in one request, or filter by tag on the **[interactive web directory]("
            + PAGES_URL
            + ")** (see reproducible stdout-compaction measurements in [`benchmarks/RESULTS.md`](benchmarks/RESULTS.md)):",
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
            "| Diagnose CI/CD builds & cloud deployments | `dagger`, `act`, `wrangler`, `jops` *(maintainer's tool)* | Local CI parity, JSON deploy logs, Jenkins queue/log correlation |",
            "| Edit Office docs, Workspace, or large datasets | `OfficeCLI`, `gws`, `duckdb`, `leviathan` | Headless `.docx`/`.xlsx` edits, Discovery JSON & ranked indexing |",
            "| Model 3D geometry, diagrams, or render video | `Sculta`, `ba` (Baku), `Typst`, `Multiplane`, `OrkasVideoStudio` | Headless 3D kernels with rollback, fast PDFs & MP4 rendering |",
            "| Audit `SKILL.md` files, benchmarks, or SAST | `SkillSpector`, `semgrep`, `hyperfine`, `hurl` | Static/SARIF scanning, HTTP assertions & `--export-json` timings |",
            "",
            "### CLI vs. MCP Token Efficiency: Agent-Friendly CLI (+ `SKILL.md`) vs. Multi-Tool MCP Server",
            "",
            "| Dimension | Agent-First CLI (+ `SKILL.md`) | Multi-Tool MCP Server |",
            "| :--- | :--- | :--- |",
            "| **Idle Context Cost** | On-demand `--help` or `SKILL.md` frontmatter (varies by skill size) | High when schemas are eagerly loaded (e.g., Anthropic reported ~55k tokens for 5 servers / 58 tools); lower with deferred tool search |",
            "| **Composability** | Unix pipes (`jq`, `rg`, `duckdb`), files, exit codes | Isolated JSON-RPC calls; server-side filtering keeps intermediates off context |",
            "| **Best Fit** | Developer inner loop (local code, git, builds, browsers, DBs) | Enterprise outer loop (multi-tenant OAuth, hosted gateways, no-shell clients) |",
            "",
            "### Output Projection & Cap Checklist (Avoiding JSON Bloat)",
            "",
            "Unfiltered JSON is often **larger** than human text (e.g., in the checked-in [Ruff `0.17.8` fixture](benchmarks/RESULTS.md), raw JSON is `9,034 B` vs `4,414 B` full text, while 5-field projected JSON drops to `1,521 B`). When evaluating or building agent-first CLIs, check for:",
            "",
            "- **Field projection**: `--select`, `--json field1,field2`, or `--jq` so agents request only the fields needed for the current step.",
            "- **Hard caps & truncation markers**: `--limit`, `--max-bytes`, or `--tail N` that bound stdout predictably and emit an explicit truncated flag/cursor.",
            "- **Compact summary modes**: terse pass/fail summaries for large suites and `--jsonl` streaming for large lists.",
            "- **Clean stdout/stderr & exit codes**: machine-readable stdout, human diagnostics on stderr, deterministic non-zero exit codes.",
            "",
            "*(Scope & verification note: This repository tracks **CLI tools for AI agents to invoke**, not coding agent runtimes themselves. Listings are **link- and metadata-checked** (HTTP reachability, non-archived status, license/flags docs) — not runtime-benchmarked unless a reproducible fixture appears in [`benchmarks/RESULTS.md`](benchmarks/RESULTS.md). Entries failing checks are removed. Tag legend: `json` structured output · `non-interactive` zero TTY prompts · `token-lean` low context footprint · `dry-run` safe rehearsal/rollback · `headless` no desktop GUI · `skill-md` ships `SKILL.md`.)*",
            "",
            "</details>",
            "",
            "## Submit a CLI, Co-Curate & Badge",
            "",
            f"- **30-Second No-Code Submission**: **[Fill out the Submit CLI Issue Form]({SUBMIT_ISSUE_URL})** and our bot will validate the repository, sort `data/catalog.json`, and open a Pull Request automatically.",
            f"- **Pull Requests & Wanted Tools**: Direct PRs editing [`data/catalog.json`](data/catalog.json) are welcome (see [CONTRIBUTING.md](CONTRIBUTING.md) and open **[`good first issue` curation requests]({GOOD_FIRST_ISSUES_URL})**).",
            "- **Category Co-Curators**: Contributors who submit or review 2+ curated, link-checked tools in any workflow domain are invited to join as credited **[Category Co-Curators](CONTRIBUTING.md#category-co-curators)**.",
            "- **Mentioned Badge**: If your project is listed here, you get a dedicated highlight card (`"
            + PAGES_URL
            + "#tool-<name>`) and can add the badge to your README:",
            "",
            "```markdown",
            f"[![Mentioned in Awesome CLI for Agents](https://awesome.re/mentioned-badge.svg)]({REPO_URL})",
            "```",
            "",
            "## License",
            "",
            f"Released under [CC0 1.0 Universal](LICENSE) by [Perrin Yong]({MAINTAINER_URL}) ([`@PerrinYong`](https://github.com/PerrinYong)). If this directory saves you context tokens or research time, a ⭐ **[Star on GitHub]({REPO_URL})** is appreciated.",
            "",
        ]
    )
    return "\n".join(lines)


def render_readme_zh(catalog: dict) -> str:
    categories = catalog["categories"]
    total_tools = sum(len(cat["items"]) for cat in categories)

    lines: list[str] = [
        f"# Awesome CLI for Agents（面向 AI Agent 的命令行与无头工具精选） [![Awesome](https://awesome.re/badge-flat2.svg)](https://awesome.re) [![Validate Catalog]({REPO_URL}/actions/workflows/validate.yml/badge.svg)]({REPO_URL}/actions/workflows/validate.yml) [![Searchable Web Directory](https://img.shields.io/badge/web-在线可筛选目录-0969da.svg)]({PAGES_URL}) [![Agent Skill](https://img.shields.io/badge/SKILL.md-npx_skills_add-0969da.svg)](#agent-skill-安装与-llmstxt-索引) [![GitHub Stars](https://img.shields.io/github/stars/PerrinYong/awesome-cli-for-agents?style=social)]({REPO_URL}/stargazers)",
        "",
        f"严选 **{total_tools} 款专为 AI 编程 Agent（`Claude Code`、`Codex`、`Cursor`、`OpenCode`、`Gemini CLI`、`Antigravity`）调用而设计的命令行工具、无头微引擎与终端输出压缩器**（支持 `--json`、非交互执行、低 Token 占用与 `SKILL.md`）。",
        "",
        f"**[English](README.md)** · **简体中文** · **[在线标签筛选目录]({PAGES_URL})** · **[+ 30 秒提交新工具（免改代码表单）]({SUBMIT_ISSUE_URL})** · **[实测字节压缩基准](benchmarks/RESULTS.md)** · **[RSS 订阅]({FEED_URL})**",
        "",
        f"> 建议顺手点一颗 ⭐ **[Star]({REPO_URL})** 作为书签，方便每次搭建新 Agent 工作流或编写 `SKILL.md` 时快速检索。",
        "",
        "## 目录导航",
        "",
    ]

    for cat in categories:
        zh_title = cat.get("title_zh") or cat["title"]
        anchor = slugify_heading(zh_title)
        lines.append(f"- [{zh_title}](#{anchor})")

    lines.append("")

    for cat in categories:
        zh_title = cat.get("title_zh") or cat["title"]
        zh_summary = cat.get("summary_zh") or cat["summary"]
        lines.append(f"## {zh_title}")
        lines.append("")
        lines.append(f"*{zh_summary}*")
        lines.append("")
        for item in cat["items"]:
            trailing_tags = format_item_tags(item)
            ev = str(item.get("evidence", "link-checked"))
            ev_tag = f" `{ev}`" if ev in ("benchmarked", "source-checked") else ""
            lines.append(f"- **[{item['name']}]({item['url']})** - {item['description']}{trailing_tags}{ev_tag}")
        lines.append("")

    example_rows = [
        (item["name"], str(item.get("evidence", "link-checked")), str(item["example"]))
        for cat in categories
        for item in cat["items"]
        if item.get("example")
    ]
    if example_rows:
        lines.extend(
            [
                "<details>",
                f"<summary><strong>开箱即用命令速查（{len(example_rows)} 条经上游文档/样本实核）</strong></summary>",
                "",
                "| 工具 | 核验等级 | 可复制示例命令（取自上游文档或本仓样本） |",
                "| :--- | :--- | :--- |",
            ]
        )
        for tname, tev, tex in example_rows:
            esc = tex.replace("|", "\\|")
            lines.append(f"| **{tname}** | `{tev}` | `{esc}` |")
        lines.extend(["", "</details>", ""])

    lines.extend(
        [
            "---",
            "",
            "## Agent Skill 安装与 `llms.txt` 索引",
            "",
            "支持一键安装为按需触发的 Agent Skill、单请求拉取纯文本 `llms.txt`，或在 **[在线交互目录]("
            + PAGES_URL
            + ")** 按 `--json`、`headless`、`Rust/Go` 实时组合过滤（输出压缩实测见 [`benchmarks/RESULTS.md`](benchmarks/RESULTS.md)）：",
            "",
            "```bash",
            "# 一键安装为按需选型 Agent Skill（支持 Claude Code / Codex / Cursor / OpenCode / Gemini CLI / Pi）",
            "npx skills add PerrinYong/awesome-cli-for-agents",
            "",
            "# 或由编程 Agent 单次请求直接拉取紧凑索引",
            f"curl -sL {RAW_LLMS_URL}",
            "```",
            "",
            "### 为什么在本地研发内循环优先用 Agent-First CLI（+ `SKILL.md`）？",
            "",
            "| 对比维度 | Agent-First CLI（+ `SKILL.md`） | 多工具 MCP Server |",
            "| :--- | :--- | :--- |",
            "| **空闲常驻上下文开销** | 按需读取 `--help` 或 `SKILL.md` frontmatter（取决于技能体积） | 全量预加载时很高（例如 Anthropic 公开案例中 5 个 Server / 58 工具约 55k Tokens）；启用按需 Tool Search 后可显著降低 |",
            "| **组合与过滤能力** | 原生 Unix 管道（`jq`、`rg`、`duckdb`）、临时文件与退出码 | 独立 JSON-RPC 调用，支持服务端预过滤减少中间载荷回传 |",
            "| **最佳适用场景** | 本地与容器研发内循环（代码检索、Git、构建排障、浏览器、数据与静态分析） | 企业外部 SaaS 集成（无 Shell 客户端、多租户 OAuth 与集中审计网关） |",
            "",
            "### 避免 JSON 输出膨胀的四项设计检查（Projection & Caps）",
            "",
            "未筛选的原始 JSON 往往比普通文本**更费 Token**（如本仓 [Ruff `0.17.8` 离线样本](benchmarks/RESULTS.md)：原始 JSON `9,034 B`、全文 `4,414 B`，而筛选 5 个字段后降至 `1,521 B`）。选型或构建 Agent-First CLI 时建议优先核查：",
            "",
            "- **字段投影**：支持 `--select`、`--json f1,f2` 或 `--jq`，只回传当前步骤所需的字段。",
            "- **硬上限与截断标记**：提供 `--limit`、`--max-bytes` 或 `--tail N`，并在截断时给出显式标记或分页游标。",
            "- **摘要模式**：大测试集默认输出简洁汇总，长列表支持 `--jsonl` 流式筛选。",
            "- **输出分离与退出码**：结构化数据走 stdout，提示走 stderr，退出码确定可判。",
            "",
            "## 30 秒提交新工具、联合策展人招募与反向徽章",
            "",
            f"- **免改代码 30 秒提名**：**[填写 Submit CLI 表单]({SUBMIT_ISSUE_URL})**，GitHub Action 机器人会自动验活仓库、按字母序更新 `data/catalog.json` 并生成合规 PR。",
            f"- **认领待补空白清单**：欢迎查看 **[`good first issue` 工具征集单]({GOOD_FIRST_ISSUES_URL})** 或直接按 [CONTRIBUTING.md](CONTRIBUTING.md) 提交 PR。",
            "- **九大工作流联合策展人（Category Co-Curators）**：在任一分类贡献或参与审校 2 款以上优质工具的开发者，欢迎加入联合策展人署名墙（详见 [CONTRIBUTING.md](CONTRIBUTING.md#category-co-curators)）。",
            "- **收录反向徽章**：已被本目录收录的项目拥有独立高亮分享链接（`"
            + PAGES_URL
            + "#tool-<name>`），欢迎在项目 README 顶部挂载徽章：",
            "",
            "```markdown",
            f"[![Mentioned in Awesome CLI for Agents](https://awesome.re/mentioned-badge.svg)]({REPO_URL})",
            "```",
            "",
            "## 许可协议",
            "",
            f"采用 [CC0 1.0 Universal](LICENSE) 公共领域协议开源，由 [Perrin Yong]({MAINTAINER_ZH_URL})（[`@PerrinYong`](https://github.com/PerrinYong)）与社区贡献者共同维护。如果本目录帮你省下了上下文 Token 或选型时间，欢迎点亮 ⭐ **[Star]({REPO_URL})** 支持。",
            "",
        ]
    )
    return "\n".join(lines)


def render_skill_md(catalog: dict) -> str:
    categories = catalog["categories"]
    total_tools = sum(len(cat["items"]) for cat in categories)
    lines: list[str] = [
        "---",
        "name: cli-for-agents",
        f"description: Choose non-interactive, structured-output CLIs and apply field projection and output-cap recipes across 9 coding-agent workflows (backed by a link-checked catalog of {total_tools} tools).",
        "---",
        "",
        "# CLI for Agents (`cli-for-agents`)",
        "",
        "Use this skill when selecting a CLI for a coding-agent task or shaping noisy command stdout (`json`, XML, test logs, diffs) so results stay compact and parsable before entering context.",
        "",
        "## Why Projection & Caps Matter (Checked-In Fixtures)",
        "",
        "Unfiltered structured output is often **larger** than plain text:",
        "- **Ruff `0.17.8` (16 diagnostics)**: full text `4,414 B` (`1,397` `o200k_base` tok) vs raw `--output-format json` `9,034 B` (`2,770` tok, **+104.7% bytes**). Projecting to `{file, line, column, code, message}` drops to `1,521 B` (`459` tok, **-67.1% tok**).",
        "- **pytest `8.3.4` (13 tests, 2 fail)**: `-v` text `2,829 B` (`651` tok) vs `--junitxml` `2,633 B` (`710` tok, **+9.1% tok**). Failure-only JSON drops to `400 B` (`120` tok, **-81.6% tok**).",
        "- **`git log` (15 commits)**: default `4,771 B` (`1,418` tok) vs full-field JSONL `4,901 B` (`1,454` tok, **+2.5% tok**). Plain `--oneline` drops to `980 B` (`256` tok, **-81.9% tok**), beating even minimal projected JSONL (`1,310 B` / `348` tok).",
        "",
        "## Copy-Paste Projection & Non-Interactive Recipes",
        "",
        "```bash",
        "# GitHub: request only needed fields, never scrape padded ASCII tables",
        "gh pr list --limit 20 --json number,title,state --jq '.[] | {number,title,state}'",
        "",
        "# Git history: plain --oneline beats JSONL when fields are fixed",
        "git --no-pager log -n 15 --oneline",
        "",
        "# Code search: cap matches and avoid ANSI/pager noise",
        "rg --no-heading --line-number --max-count 5 --max-columns 200 \"pattern\" path/",
        "",
        "# Lint (Ruff): project diagnostics and fail if Ruff or jq fails (Bash)",
        "(set -o pipefail; ruff check --output-format json . | jq -c '[.[] | {file:.filename,line:.location.row,col:.location.column,code,message}]')",
        "",
        "# Tests (pytest): drop passing test lines and shorten tracebacks",
        "pytest -q --tb=short --no-header -p no:cacheprovider",
        "",
        "# JSON / CSV / Parquet slicing: aggregate outside context with jq or duckdb",
        "duckdb -json -c \"SELECT col, count(*) AS n FROM 'data.parquet' GROUP BY 1 ORDER BY 2 DESC LIMIT 10\"",
        "```",
        "",
        "## Five Execution Rules",
        "",
        "1. **Project fields explicitly**: Prefer `--json f1,f2`, `--select`, or `| jq` over raw unfiltered JSON/XML dumps.",
        "2. **Bound stdout predictably**: Pass `--limit`, `--max-count`, `--tail N`, or `head`/`--max-bytes` and preserve truncation awareness.",
        "3. **Force non-interactive mode**: Pass `--yes`, `--no-input`, `CI=1`, `GIT_PAGER=cat`, `NO_COLOR=1` so shells never block on TTY prompts.",
        "4. **Rehearse mutations & check exit codes**: Prefer `--dry-run`, `plan` modes, or undoable snapshots (`jj undo`, `Sculta`, `ba`) before mutating state.",
        "5. **Inspect `--help` lazily**: Read `<binary> <subcommand> --help` only for the active step.",
        "",
        "## Representative CLIs by Workflow",
        "",
        "| Workflow | Representative CLIs | Key Flag / Mechanism |",
        "| :--- | :--- | :--- |",
        "| Shell & test log compaction | `rtk`, `tokenjuice`, `context-mode`, `jc` | Compacts build/test logs or converts classic Unix stdout to JSON |",
        "| Codebase sizing, AST & graphs | `tokei`, `ripgrep`, `ast-grep`, `graphify`, `repomix` | `tokei --output json`, `rg --json`, Tree-sitter AST rewrites |",
        "| Headless browser & web data | `agent-browser`, `Lightpanda`, `shot-scraper`, `trafilatura` | Compact AXTree `@eN` refs, fast CDP, JS DOM JSON extraction |",
        "| Parallel Git worktrees & VCS | `worktrunk` (`wt`), `jj`, `gh`, `glab`, `difft` | Isolated worktrees for parallel agents, `jj undo`, `gh --json` |",
        "| CI/CD builds & cloud deploys | `dagger`, `act`, `wrangler`, `flyctl`, `jops` *(maintainer's tool)* | Local CI runs, JSON deploy logs, Jenkins queue/log slicing |",
        "| Databases, docs & datasets | `duckdb`, `qsv`, `leviathan`, `OfficeCLI`, `gws`, `jq` | `duckdb -json`, ranked dataset cards, headless `.docx`/`.xlsx` edits |",
        "| Headless 3D, PDFs & video | `Sculta`, `ba` (Baku), `typst`, `d2`, `OrkasVideoStudio` | Confined headless 3D with rollback, fast PDFs, MP4 rendering |",
        "| SAST, benchmarks & skill audit | `semgrep`, `hyperfine`, `SkillSpector`, `agnix`, `hurl` | `--sarif`/`--json` SAST, `--export-json` timings, `SKILL.md` audits |",
        "",
        f"## Offline Catalog Lookup ({total_tools} Link-Checked Entries)",
        "",
        "- Read `references/catalog.txt` (bundled inside this portable skill) or `llms.txt` / `data/catalog.json` (at repository root) to filter entries offline by `language` and `traits` (`json`, `non-interactive`, `token-lean`, `headless`, `dry-run`, `skill-md`, `single-binary`).",
        "- *Verification scope*: Links, non-archived status, and license/flag metadata are audited; runtime benchmarks apply only where fixtures exist in `benchmarks/RESULTS.md`.",
        f"- Interactive web directory & Atom feed: {PAGES_URL}",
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
        f"RSS / Atom Feed: {FEED_URL}",
        f"Skill Manifest: {RAW_SKILL_URL}",
        "Structured Data: https://raw.githubusercontent.com/PerrinYong/awesome-cli-for-agents/main/data/catalog.json",
        "",
    ]
    for cat in categories:
        lines.append(f"## {cat['title']}")
        lines.append("")
        for item in cat["items"]:
            cmd = f" (`{item['command']}`)" if item.get("command") else ""
            traits = ", ".join(item["traits"])
            ev = str(item.get("evidence", "link-checked"))
            ex = f" | cmd: `{item['example']}`" if item.get("example") else ""
            lines.append(
                f"- [{item['name']}]({item['url']}){cmd} [{item['language']}; {traits}; {ev}]: {item['description']}{ex}"
            )
        lines.append("")
    return "\n".join(lines)


def render_index_html(catalog: dict) -> str:
    categories = catalog["categories"]
    total_tools = sum(len(cat["items"]) for cat in categories)
    all_dates = [str(item.get("added", "2026-12-24")) for cat in categories for item in cat["items"]]
    latest_date = max(all_dates) if all_dates else "2026-12-24"
    has_distinct_recent = len(set(all_dates)) > 1

    # Build Schema.org ItemList JSON-LD for SEO & GEO
    item_list_elements = []
    pos = 1
    for cat in categories:
        for item in cat["items"]:
            slug = slugify_tool(item["name"])
            item_list_elements.append(
                {
                    "@type": "ListItem",
                    "position": pos,
                    "url": f"{PAGES_URL}#tool-{slug}",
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

    cat_options_html = [
        f'<button class="chip active" data-cat="all" type="button">All Categories ({total_tools})</button>'
    ]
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
            slug = slugify_tool(item["name"])
            tool_dom_id = f"tool-{html.escape(slug)}"
            share_url = f"{PAGES_URL}#{tool_dom_id}"
            name_e = html.escape(item["name"])
            url_e = html.escape(item["url"])
            desc_e = html.escape(item["description"])
            lang_raw = item["language"]
            lang_norm = (
                "ts-js"
                if lang_raw in ("TypeScript", "JavaScript", "Rust/TS", "Python/Node")
                else lang_raw.lower()
            )
            lang_e = html.escape(lang_raw)
            cmd_raw = str(item.get("command", "")).strip()
            cmd_html = (
                f'<button class="cmd-pill" type="button" data-copy="{html.escape(cmd_raw)}" title="Click to copy binary name">$ {html.escape(cmd_raw)}</button>'
                if cmd_raw
                else ""
            )
            is_new = has_distinct_recent and str(item.get("added", "")) == latest_date
            new_badge = '<span class="tag tag-new" title="Recently added">NEW</span>' if is_new else ""
            ev_raw = str(item.get("evidence", "link-checked")).strip()
            ev_cls = {"benchmarked": "tag-ev-bench", "source-checked": "tag-ev-src"}.get(ev_raw, "tag-ev-link")
            ev_title = {
                "benchmarked": "Reproducible fixture checked into benchmarks/fixtures/",
                "source-checked": "Example flags checked against upstream README, source, or --help",
                "link-checked": "URL reachable, non-archived, license & metadata audited",
            }.get(ev_raw, "")
            ev_badge = f'<span class="tag {ev_cls}" title="{html.escape(ev_title)}">{html.escape(ev_raw)}</span>'
            ex_raw = str(item.get("example", "")).strip()
            ex_html = (
                f'<div class="tool-example"><code>{html.escape(ex_raw)}</code>'
                f'<button class="copy-ex-btn" type="button" data-copy="{html.escape(ex_raw)}" title="Copy example command">Copy</button></div>'
                if ex_raw
                else ""
            )
            traits_list = list(item.get("traits", []))
            traits_for_filter = traits_list + (["recent"] if is_new else [])
            traits_attr = html.escape(",".join(traits_for_filter))
            trait_spans = "".join(f'<span class="tag tag-trait">{html.escape(t)}</span>' for t in traits_list)
            search_blob = html.escape(
                f"{item['name']} {cmd_raw} {lang_raw} {ev_raw} {ex_raw} {' '.join(traits_list)} {item['description']} {cat['title']}".lower()
            )
            cards.append(
                f'<article class="tool-row" id="{tool_dom_id}" data-cat="{cid}" data-lang="{html.escape(lang_norm)}" data-evidence="{html.escape(ev_raw)}" data-traits="{traits_attr}" data-search="{search_blob}">'
                f'<div class="tool-main">'
                f'<div class="tool-head">'
                f'<a class="tool-name" href="{url_e}" target="_blank" rel="noopener">{name_e}</a>'
                f"{new_badge}"
                f"{ev_badge}"
                f"{cmd_html}"
                f'<span class="tag tag-lang">{lang_e}</span>'
                f"{trait_spans}"
                f'<button class="anchor-btn" type="button" data-share="{html.escape(share_url)}" data-anchor="{tool_dom_id}" title="Copy direct highlight link to {name_e}">#</button>'
                f"</div>"
                f'<p class="tool-desc">{desc_e}</p>'
                f"{ex_html}"
                f"</div>"
                f"</article>"
            )
        sections_html.append(
            f'<section class="cat-section" data-section-cat="{cid}" id="{cid}">'
            f'<div class="cat-header"><h2>{ctitle}</h2><p>{csummary}</p></div>'
            f'<div class="tool-list">{"".join(cards)}</div>'
            f"</section>"
        )

    recent_chip_html = (
        '<button class="chip" data-trait="recent" type="button">Recently Added</button>'
        if has_distinct_recent
        else ""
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
  <link rel="alternate" type="application/atom+xml" title="Awesome CLI for Agents — New Additions" href="{FEED_URL}">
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
      --new-fg: #1a7f37;
      --new-bg: #dafbe1;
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
        --new-fg: #3fb950;
        --new-bg: rgba(46, 160, 67, 0.18);
        --cmd-bg: #161b22;
        --btn-bg: #f0f6fc;
        --btn-fg: #0d1117;
      }}
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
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
      gap: 8px;
      flex-wrap: wrap;
    }}
    .link-btn {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12.5px;
      color: var(--fg-muted);
      text-decoration: none;
      padding: 6px 10px;
      border: 1px solid var(--border);
      border-radius: 6px;
      background: transparent;
      cursor: pointer;
    }}
    .link-btn:hover {{ color: var(--fg); border-color: var(--fg-muted); }}
    .submit-btn {{
      color: var(--accent);
      border-color: var(--accent);
      font-weight: 600;
    }}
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
      max-width: 840px;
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
      flex-wrap: wrap;
    }}
    .search-input {{
      flex: 1;
      min-width: 220px;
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
      padding: 11px 8px;
      border-bottom: 1px solid var(--border-muted);
      border-radius: 6px;
      scroll-margin-top: 76px;
      transition: background-color 0.2s ease, box-shadow 0.2s ease;
    }}
    .tool-row:target, .tool-row.highlighted {{
      background: var(--accent-bg);
      box-shadow: inset 0 0 0 1px var(--accent);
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
    .tag-new {{
      color: var(--new-fg);
      background: var(--new-bg);
      border-color: transparent;
      font-weight: 700;
      font-size: 10.5px;
    }}
    .tag-ev-bench {{
      color: #1a7f37;
      background: #dafbe1;
      border-color: #82e596;
      font-weight: 600;
    }}
    .tag-ev-src {{
      color: #0969da;
      background: #ddf4ff;
      border-color: #80ccff;
      font-weight: 600;
    }}
    .tag-ev-link {{
      color: var(--fg-muted);
      background: transparent;
    }}
    @media (prefers-color-scheme: dark) {{
      .tag-ev-bench {{ color: #3fb950; background: #12261e; border-color: #238636; }}
      .tag-ev-src {{ color: #58a6ff; background: #121d2f; border-color: #1f6feb; }}
    }}
    .tool-example {{
      margin-top: 7px;
      display: flex;
      align-items: center;
      gap: 8px;
      background: var(--cmd-bg);
      border: 1px solid var(--border-muted);
      border-radius: 5px;
      padding: 4px 8px;
      overflow-x: auto;
    }}
    .tool-example code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12px;
      color: var(--fg);
      white-space: nowrap;
    }}
    .copy-ex-btn {{
      margin-left: auto;
      flex-shrink: 0;
      background: transparent;
      border: 1px solid var(--border);
      border-radius: 4px;
      color: var(--fg-muted);
      font-size: 11px;
      padding: 2px 7px;
      cursor: pointer;
    }}
    .copy-ex-btn:hover {{ color: var(--fg); border-color: var(--accent); }}
    .anchor-btn {{
      margin-left: auto;
      background: transparent;
      border: 1px solid transparent;
      border-radius: 4px;
      color: var(--fg-muted);
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12px;
      padding: 1px 6px;
      cursor: pointer;
      opacity: 0.55;
    }}
    .tool-row:hover .anchor-btn, .anchor-btn:focus {{
      opacity: 1;
      border-color: var(--border);
    }}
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
        <span class="brand-meta">{total_tools} link-checked tools</span>
      </a>
      <div class="nav-actions">
        <a class="link-btn submit-btn" href="{SUBMIT_ISSUE_URL}" target="_blank" rel="noopener">+ Submit CLI (30s)</a>
        <a class="link-btn" href="{RAW_SKILL_URL}" target="_blank" rel="noopener">SKILL.md</a>
        <a class="link-btn" href="{RAW_LLMS_URL}" target="_blank" rel="noopener">llms.txt</a>
        <a class="link-btn" href="{FEED_URL}" target="_blank" rel="noopener">RSS</a>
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
        <button id="copy-view" class="link-btn" type="button" title="Copy URL to this filtered view">Share View</button>
      </div>
      <div class="filter-group" id="trait-filters">
        <span class="filter-label">Ergonomics:</span>
        <button class="chip active" data-trait="all" type="button">All</button>
        {recent_chip_html}
        <button class="chip" data-trait="json" type="button">--json</button>
        <button class="chip" data-trait="non-interactive" type="button">non-interactive</button>
        <button class="chip" data-trait="token-lean" type="button">token-lean</button>
        <button class="chip" data-trait="headless" type="button">headless</button>
        <button class="chip" data-trait="dry-run" type="button">--dry-run</button>
        <button class="chip" data-trait="skill-md" type="button">SKILL.md</button>
        <button class="chip" data-trait="single-binary" type="button">single-binary</button>
      </div>
      <div class="filter-group" id="ev-filters">
        <span class="filter-label">Evidence:</span>
        <button class="chip active" data-ev="all" type="button">All</button>
        <button class="chip" data-ev="benchmarked" type="button">benchmarked</button>
        <button class="chip" data-ev="source-checked" type="button">source-checked</button>
        <button class="chip" data-ev="link-checked" type="button">link-checked</button>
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
      <div>Curated by <a href="{MAINTAINER_URL}" target="_blank" rel="noopener">Perrin Yong</a> (<a href="https://github.com/PerrinYong" target="_blank" rel="noopener">@PerrinYong</a>) &amp; <a href="{REPO_URL}/blob/main/CONTRIBUTING.md#category-co-curators" target="_blank" rel="noopener">Category Co-Curators</a> &middot; CC0-1.0</div>
      <div><a href="{SUBMIT_ISSUE_URL}" target="_blank" rel="noopener">Submit a CLI</a> &middot; <a href="{GOOD_FIRST_ISSUES_URL}" target="_blank" rel="noopener">Wanted CLIs</a> &middot; <a href="{FEED_URL}" target="_blank" rel="noopener">Atom Feed</a> &middot; <a href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a></div>
    </footer>
  </main>

  <script>
    (function () {{
      const searchEl = document.getElementById('search');
      const countEl = document.getElementById('count');
      const emptyEl = document.getElementById('empty');
      const copyViewBtn = document.getElementById('copy-view');
      const rows = Array.from(document.querySelectorAll('.tool-row'));
      const sections = Array.from(document.querySelectorAll('.cat-section'));
      const total = rows.length;
      let activeTrait = 'all';
      let activeLang = 'all';
      let activeCat = 'all';
      let activeEv = 'all';

      function syncUrlState() {{
        const params = new URLSearchParams();
        const q = searchEl.value.trim();
        if (q) params.set('q', q);
        if (activeTrait !== 'all') params.set('trait', activeTrait);
        if (activeLang !== 'all') params.set('lang', activeLang);
        if (activeCat !== 'all') params.set('cat', activeCat);
        if (activeEv !== 'all') params.set('evidence', activeEv);
        const qs = params.toString();
        const nextUrl = window.location.pathname + (qs ? '?' + qs : '') + window.location.hash;
        window.history.replaceState(null, '', nextUrl);
      }}

      function activateChip(containerId, attr, val) {{
        const box = document.getElementById(containerId);
        const target = box.querySelector('[data-' + attr + '="' + CSS.escape(val) + '"]');
        if (!target) return false;
        box.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
        target.classList.add('active');
        return true;
      }}

      function applyFilters(updateUrl) {{
        const q = searchEl.value.trim().toLowerCase();
        let shown = 0;
        const catCounts = Object.create(null);

        for (const row of rows) {{
          const traits = (row.dataset.traits || '').split(',');
          const okTrait = activeTrait === 'all' || traits.includes(activeTrait);
          const okLang = activeLang === 'all' || row.dataset.lang === activeLang;
          const okCat = activeCat === 'all' || row.dataset.cat === activeCat;
          const okEv = activeEv === 'all' || row.dataset.evidence === activeEv;
          const okSearch = !q || (row.dataset.search || '').includes(q);
          const visible = okTrait && okLang && okCat && okEv && okSearch;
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
        if (updateUrl !== false) syncUrlState();
      }}

      function wireGroup(containerId, attr, setter) {{
        const box = document.getElementById(containerId);
        box.addEventListener('click', function (e) {{
          const btn = e.target.closest('.chip');
          if (!btn) return;
          box.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
          btn.classList.add('active');
          setter(btn.dataset[attr]);
          applyFilters(true);
        }});
      }}

      wireGroup('trait-filters', 'trait', v => {{ activeTrait = v; }});
      wireGroup('ev-filters', 'ev', v => {{ activeEv = v; }});
      wireGroup('lang-filters', 'lang', v => {{ activeLang = v; }});
      wireGroup('cat-filters', 'cat', v => {{ activeCat = v; }});
      searchEl.addEventListener('input', () => applyFilters(true));

      // Hydrate initial filter state from URL query parameters & hash highlight
      const initParams = new URLSearchParams(window.location.search);
      if (initParams.get('q')) searchEl.value = initParams.get('q');
      if (initParams.get('trait') && activateChip('trait-filters', 'trait', initParams.get('trait'))) {{
        activeTrait = initParams.get('trait');
      }}
      if (initParams.get('evidence') && activateChip('ev-filters', 'ev', initParams.get('evidence'))) {{
        activeEv = initParams.get('evidence');
      }}
      if (initParams.get('lang') && activateChip('lang-filters', 'lang', initParams.get('lang'))) {{
        activeLang = initParams.get('lang');
      }}
      if (initParams.get('cat') && activateChip('cat-filters', 'cat', initParams.get('cat'))) {{
        activeCat = initParams.get('cat');
      }}
      applyFilters(false);

      if (window.location.hash && window.location.hash.startsWith('#tool-')) {{
        const targetRow = document.getElementById(window.location.hash.slice(1));
        if (targetRow) {{
          targetRow.classList.add('highlighted');
          setTimeout(() => targetRow.scrollIntoView({{ block: 'center', behavior: 'smooth' }}), 60);
        }}
      }}

      copyViewBtn.addEventListener('click', function () {{
        if (navigator.clipboard) {{
          navigator.clipboard.writeText(window.location.href);
          const prev = copyViewBtn.textContent;
          copyViewBtn.textContent = 'URL Copied!';
          setTimeout(() => {{ copyViewBtn.textContent = prev; }}, 1000);
        }}
      }});

      document.addEventListener('keydown', function (e) {{
        if (e.key === '/' && document.activeElement !== searchEl) {{
          e.preventDefault();
          searchEl.focus();
        }}
      }});

      document.addEventListener('click', function (e) {{
        const pill = e.target.closest('.cmd-pill, .copy-ex-btn');
        if (pill) {{
          const cmd = pill.dataset.copy;
          if (navigator.clipboard && cmd) {{
            navigator.clipboard.writeText(cmd);
            const prev = pill.textContent;
            pill.textContent = 'Copied!';
            setTimeout(() => {{ pill.textContent = prev; }}, 900);
          }}
          return;
        }}
        const anchorBtn = e.target.closest('.anchor-btn');
        if (anchorBtn) {{
          const shareUrl = anchorBtn.dataset.share;
          const domId = anchorBtn.dataset.anchor;
          rows.forEach(r => r.classList.remove('highlighted'));
          const row = document.getElementById(domId);
          if (row) row.classList.add('highlighted');
          window.history.replaceState(null, '', window.location.pathname + window.location.search + '#' + domId);
          if (navigator.clipboard && shareUrl) {{
            navigator.clipboard.writeText(shareUrl);
            const prev = anchorBtn.textContent;
            anchorBtn.textContent = 'Copied';
            setTimeout(() => {{ anchorBtn.textContent = prev; }}, 900);
          }}
        }}
      }});
    }})();
  </script>
</body>
</html>
"""


def render_feed_xml(catalog: dict) -> str:
    """Render deterministic Atom 1.0 syndication feed of newest catalog entries."""
    entries: list[tuple[str, str, dict]] = []
    for cat in catalog["categories"]:
        for item in cat["items"]:
            added = str(item.get("added", "2026-12-24"))
            entries.append((added, cat["title"], item))

    entries.sort(key=lambda t: (t[0], t[2]["name"].casefold()), reverse=True)
    feed_updated = (entries[0][0] if entries else "2026-12-24") + "T00:00:00Z"

    xml_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom">',
        "  <title>Awesome CLI for Agents — New Additions</title>",
        "  <subtitle>Agent-friendly CLI tools, headless micro-engines, and token-lean shell utilities for AI coding agents.</subtitle>",
        f'  <link href="{FEED_URL}" rel="self" type="application/atom+xml"/>',
        f'  <link href="{PAGES_URL}" rel="alternate" type="text/html"/>',
        f"  <id>{PAGES_URL}</id>",
        f"  <updated>{feed_updated}</updated>",
        "  <author><name>Perrin Yong &amp; Contributors</name></author>",
    ]

    for added, cat_title, item in entries[:40]:
        slug = slugify_tool(item["name"])
        deep_url = f"{PAGES_URL}#tool-{slug}"
        traits_str = ", ".join(item.get("traits", []))
        summary = f"[{cat_title} · {item['language']} · {traits_str}] {item['description']} Upstream: {item['url']}"
        xml_lines.extend(
            [
                "  <entry>",
                f"    <title>{html.escape(item['name'])}</title>",
                f'    <link href="{html.escape(deep_url)}" rel="alternate" type="text/html"/>',
                f'    <link href="{html.escape(item["url"])}" rel="related"/>',
                f"    <id>{html.escape(deep_url)}</id>",
                f"    <updated>{added}T00:00:00Z</updated>",
                f"    <summary>{html.escape(summary)}</summary>",
                "  </entry>",
            ]
        )

    xml_lines.append("</feed>\n")
    return "\n".join(xml_lines)


def render_sitemap_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url>\n"
        f"    <loc>{PAGES_URL}</loc>\n"
        "    <changefreq>weekly</changefreq>\n"
        "    <priority>1.0</priority>\n"
        "  </url>\n"
        "  <url>\n"
        f"    <loc>{FEED_URL}</loc>\n"
        "    <changefreq>weekly</changefreq>\n"
        "    <priority>0.6</priority>\n"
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
    expected_readme_zh = render_readme_zh(catalog)
    expected_skill = render_skill_md(catalog)
    expected_llms = render_llms_txt(catalog)
    expected_html = render_index_html(catalog)
    expected_feed = render_feed_xml(catalog)
    expected_sitemap = render_sitemap_xml()
    expected_robots = render_robots_txt()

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
            (README_ZH_PATH, expected_readme_zh, "README.zh-CN.md"),
            (SKILL_MD_PATH, expected_skill, "SKILL.md"),
            (PORTABLE_SKILL_MD_PATH, expected_skill, "skills/cli-for-agents/SKILL.md"),
            (PORTABLE_CATALOG_TXT_PATH, expected_llms, "skills/cli-for-agents/references/catalog.txt"),
            (LLMS_TXT_PATH, expected_llms, "llms.txt"),
            (DOCS_LLMS_TXT_PATH, expected_llms, "docs/llms.txt"),
            (INDEX_HTML_PATH, expected_html, "docs/index.html"),
            (FEED_XML_PATH, expected_feed, "docs/feed.xml"),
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
        print(
            f"Validation passed: {total} entries across {len(catalog['categories'])} categories "
            "(README + README.zh-CN + SKILL.md + llms.txt + Pages + Atom Feed)."
        )
        return 0

    if errors:
        print(f"Catalog validation failed with {len(errors)} issue(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    PORTABLE_SKILL_MD_PATH.parent.mkdir(parents=True, exist_ok=True)
    PORTABLE_CATALOG_TXT_PATH.parent.mkdir(parents=True, exist_ok=True)
    README_PATH.write_text(expected_readme, encoding="utf-8", newline="\n")
    README_ZH_PATH.write_text(expected_readme_zh, encoding="utf-8", newline="\n")
    SKILL_MD_PATH.write_text(expected_skill, encoding="utf-8", newline="\n")
    PORTABLE_SKILL_MD_PATH.write_text(expected_skill, encoding="utf-8", newline="\n")
    PORTABLE_CATALOG_TXT_PATH.write_text(expected_llms, encoding="utf-8", newline="\n")
    LLMS_TXT_PATH.write_text(expected_llms, encoding="utf-8", newline="\n")
    DOCS_LLMS_TXT_PATH.write_text(expected_llms, encoding="utf-8", newline="\n")
    INDEX_HTML_PATH.write_text(expected_html, encoding="utf-8", newline="\n")
    FEED_XML_PATH.write_text(expected_feed, encoding="utf-8", newline="\n")
    SITEMAP_PATH.write_text(expected_sitemap, encoding="utf-8", newline="\n")
    ROBOTS_PATH.write_text(expected_robots, encoding="utf-8", newline="\n")
    NOJEKYLL_PATH.write_text("", encoding="utf-8", newline="\n")
    total = sum(len(c["items"]) for c in catalog["categories"])
    print(f"Built README.md, README.zh-CN.md, SKILL.md, llms.txt, docs/index.html & feed.xml ({total} entries).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
