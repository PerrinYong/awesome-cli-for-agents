#!/usr/bin/env python3
"""Agent-first CLI recommender, natural-language task router, repo stack advisor & tool comparator.

Helps AI coding agents, research agents, and developers select the highest-trust,
sandbox-verified CLI tools from `data/catalog.json` + `data/scorecard.json` without
loading all 125+ entries into context.

Examples:
  # 1. Route an English or Chinese engineering task to top-ranked verified CLIs
  python3 scripts/recommend_cli.py --task "diff kubernetes yaml manifests offline"
  python3 scripts/recommend_cli.py --task "离线比对 PostgreSQL 表结构" --format json

  # 2. Inspect a local repository's tech stack and recommend a tailored agent CLI toolkit
  python3 scripts/recommend_cli.py --for-repo . --limit 10

  # 3. Disambiguate adjacent tools side by side
  python3 scripts/recommend_cli.py --compare "Ruff,Pyright"
  python3 scripts/recommend_cli.py --compare "Difftastic,dyff,jq,yq" --format json

Zero external dependencies (Python 3.10+ standard library).
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CATALOG = ROOT / "data" / "catalog.json"
DEFAULT_EVALS = ROOT / "data" / "evaluations.json"
DEFAULT_SCORECARD = ROOT / "data" / "scorecard.json"

REPO_URL = "https://github.com/PerrinYong/awesome-cli-for-agents"
PAGES_URL = "https://perrinyong.github.io/awesome-cli-for-agents/"
SKILL_INSTALL_CMD = "npx skills add PerrinYong/awesome-cli-for-agents"

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "before", "by", "cli", "command",
    "for", "from", "how", "in", "into", "is", "it", "line", "of", "on", "or",
    "that", "the", "to", "tool", "tools", "use", "using", "with", "without",
}

SYNONYM_GROUPS: tuple[set[str], ...] = (
    {"k8s", "kubernetes", "manifest", "manifests", "helm", "kubectl", "crd", "deployment"},
    {"db", "database", "sql", "postgres", "postgresql", "mysql", "sqlite", "schema", "ddl", "migration"},
    {"ast", "syntax", "treesitter", "tree-sitter", "structural", "refactor", "rewrite"},
    {"ci", "cd", "cicd", "actions", "workflow", "workflows", "pipeline", "jenkins"},
    {"otel", "opentelemetry", "trace", "traces", "tracing", "span", "spans", "tempo", "traceql"},
    {"log", "logs", "logging", "loki", "logql", "tail"},
    {"mcp", "bridge", "schema-bloat", "context", "token", "tokens", "compress", "compaction"},
    {"doc", "docs", "docx", "xlsx", "pptx", "office", "excel", "word", "pdf", "markdown"},
    {"3d", "cad", "mesh", "glb", "gltf", "rig", "rigging", "animation", "blender"},
    {"browser", "web", "scrape", "crawl", "html", "dom", "axtree", "playwright", "cdp", "headless"},
    {"worktree", "worktrees", "parallel", "branch", "branches", "git", "vcs", "undo"},
    {"sec", "security", "vuln", "vulnerability", "cve", "sbom", "secret", "secrets", "sast", "audit"},
    {"toml", "cargo", "pyproject"},
    {"yaml", "yml", "json", "jsonl", "ndjson", "csv", "tsv", "parquet"},
    {"grpc", "protobuf", "proto", "http", "rest", "api"},
    {"spell", "spelling", "typo", "typos", "link", "links", "anchor", "anchors"},
)

IGNORE_WALK_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "target", "dist", "build",
    ".venv", "venv", "__pycache__", ".mypy_cache", ".ruff_cache", ".pytest_cache",
}


def slugify_tool(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "tool"


def tokenize_query(text: str) -> tuple[set[str], list[str]]:
    ascii_tokens = {
        tok
        for tok in re.findall(r"[a-z0-9+#._-]+", text.lower())
        if len(tok) >= 2 and tok not in STOPWORDS
    }
    expanded = set(ascii_tokens)
    for tok in list(ascii_tokens):
        for grp in SYNONYM_GROUPS:
            if tok in grp:
                expanded |= grp
    # Extract CJK 2-grams so Chinese task queries match `description_zh` cleanly
    cjk_chunks = re.findall(r"[\u4e00-\u9fff]{2,}", text)
    cjk_grams: list[str] = []
    for chunk in cjk_chunks:
        if len(chunk) <= 4:
            cjk_grams.append(chunk)
        for i in range(len(chunk) - 1):
            cjk_grams.append(chunk[i : i + 2])
    return expanded, list(dict.fromkeys(cjk_grams))


def load_unified_entries(
    catalog_path: Path = DEFAULT_CATALOG,
    evals_path: Path = DEFAULT_EVALS,
    scorecard_path: Path = DEFAULT_SCORECARD,
) -> list[dict]:
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    evals = json.loads(evals_path.read_text(encoding="utf-8")) if evals_path.exists() else {}
    scorecard_map: dict[str, dict] = {}
    if scorecard_path.exists():
        sc_data = json.loads(scorecard_path.read_text(encoding="utf-8"))
        for entry in sc_data.get("entries", []):
            scorecard_map[entry["name"]] = entry

    unified: list[dict] = []
    for cat in catalog.get("categories", []):
        for item in cat.get("items", []):
            name = item["name"]
            ev_rec = evals.get(name)
            sc_rec = scorecard_map.get(name, {})
            cmd = item.get("command") or ""
            first_bin = cmd.split()[0] if cmd else ""
            is_spec = "spec" in item.get("traits", [])
            score_a = sc_rec.get("score_a")
            score_b = sc_rec.get("score_b")
            score_c = ev_rec["score_c"] if ev_rec else sc_rec.get("score_c")
            total = sc_rec.get("total_score")
            if total is None:
                total = (score_a or 0) + (score_b or 30) + (score_c or 0)
            trust_tier = sc_rec.get("trust_tier") or (
                "Tier S (Verified Exemplar)"
                if (score_c is not None and total >= 92)
                else "Tier A (Production Verified)"
                if (score_c is not None and total >= 82)
                else "Tier B (Sandbox Tested)"
                if score_c is not None
                else "Spec / Guide"
                if is_spec
                else "Baseline Audited (Untested C)"
            )
            slug = slugify_tool(name)
            unified.append({
                "name": name,
                "slug": slug,
                "deep_link": f"{PAGES_URL}#tool-{slug}",
                "url": item["url"],
                "command": cmd,
                "installed_locally": bool(shutil.which(first_bin)) if first_bin else False,
                "category_id": cat["id"],
                "category_title": cat["title"],
                "category_task": cat.get("task", cat["title"]),
                "category_guide": cat.get("guide", ""),
                "language": item["language"],
                "traits": item.get("traits", []),
                "evidence": item.get("evidence", "link-checked"),
                "description": item["description"],
                "description_zh": item.get("description_zh", ""),
                "example": item.get("example", ""),
                "is_maintainer_project": cmd == "jops",
                "stars": sc_rec.get("stars"),
                "license": sc_rec.get("license"),
                "score_a": score_a,
                "score_b": score_b,
                "score_c": score_c,
                "c_subscores": (ev_rec or {}).get("subscores") or sc_rec.get("c_subscores"),
                "total_score": total,
                "trust_tier": trust_tier,
                "pitfalls": (ev_rec or {}).get("pitfalls") or sc_rec.get("pitfalls") or [],
                "trial_version": (ev_rec or {}).get("version"),
                "trial_summary": (ev_rec or {}).get("summary"),
            })
    return unified


def score_task_relevance(entry: dict, raw_tokens: set[str], expanded_tokens: set[str], cjk_grams: list[str]) -> float:
    name_l = entry["name"].lower()
    cmd_l = entry["command"].lower()
    desc_l = entry["description"].lower()
    cat_l = f"{entry['category_title']} {entry['category_task']} {entry['category_guide']}".lower()
    ex_l = entry["example"].lower()
    trial_l = (entry["trial_summary"] or "").lower()
    traits_set = {t.lower() for t in entry["traits"]}
    lang_l = entry["language"].lower()

    pts = 0.0
    for tok in raw_tokens:
        if tok == cmd_l or tok == name_l:
            pts += 18.0
        elif tok in name_l or tok in cmd_l:
            pts += 10.0
        if re.search(rf"\b{re.escape(tok)}\b", desc_l):
            pts += 7.0
        elif tok in desc_l:
            pts += 3.5
        if tok in ex_l:
            pts += 4.0
        if tok in cat_l:
            pts += 2.5
        if tok in trial_l:
            pts += 2.5
        if tok in traits_set or tok == lang_l:
            pts += 4.0

    syn_only = expanded_tokens - raw_tokens
    for tok in syn_only:
        if re.search(rf"\b{re.escape(tok)}\b", desc_l) or tok in name_l:
            pts += 2.2
        elif tok in cat_l or tok in ex_l:
            pts += 1.0

    zh_blob = f"{entry['description_zh']} {entry['name']}"
    for gram in cjk_grams:
        if gram in zh_blob:
            pts += 5.0 if len(gram) >= 3 else 2.5

    if pts <= 0.0:
        return 0.0

    # Quality tie-breaker (purely rubric-based; zero special boost for maintainer projects)
    quality_bonus = (entry["total_score"] or 50) / 25.0
    if entry["score_c"] is not None:
        quality_bonus += 2.0
    if entry["evidence"] == "benchmarked":
        quality_bonus += 1.0
    return round(pts + quality_bonus, 2)


def detect_repo_signals(repo_dir: Path) -> dict[str, bool]:
    files_seen: set[str] = set()
    exts_seen: set[str] = set()
    has_gh_workflows = (repo_dir / ".github" / "workflows").is_dir()

    # Inspect root and up to depth 2 without traversing heavy build/VCS folders
    def walk_shallow(curr: Path, depth: int) -> None:
        if depth > 2:
            return
        try:
            for child in curr.iterdir():
                nm = child.name
                if child.is_dir():
                    if nm not in IGNORE_WALK_DIRS:
                        walk_shallow(child, depth + 1)
                else:
                    files_seen.add(nm.lower())
                    if child.suffix:
                        exts_seen.add(child.suffix.lower())
        except OSError:
            return

    walk_shallow(repo_dir, 0)
    return {
        "python": bool({"pyproject.toml", "requirements.txt", "uv.lock"} & files_seen or ".py" in exts_seen),
        "js_ts": bool({"package.json", "tsconfig.json", "biome.json"} & files_seen or {".ts", ".tsx", ".js"} & exts_seen),
        "rust": bool("cargo.toml" in files_seen or ".rs" in exts_seen),
        "go": bool("go.mod" in files_seen or ".go" in exts_seen),
        "toml": bool("pyproject.toml" in files_seen or "cargo.toml" in files_seen or ".toml" in exts_seen),
        "shell": bool({".sh", ".bash"} & exts_seen),
        "docker": bool("dockerfile" in files_seen or "docker-compose.yml" in files_seen or "compose.yml" in files_seen),
        "github_actions": has_gh_workflows,
        "terraform": bool(".tf" in exts_seen),
        "kubernetes": bool({"chart.yaml", "kustomization.yaml"} & files_seen),
        "sql_data": bool({".sql", ".parquet", ".csv", ".sqlite", ".db"} & exts_seen),
        "proto_grpc": bool(".proto" in exts_seen),
        "agent_skills": bool({"skill.md", "agents.md", "claude.md", "plugin.json"} & files_seen),
        "markdown_docs": bool(".md" in exts_seen),
        "office_docs": bool({".docx", ".xlsx", ".pptx"} & exts_seen),
    }


STACK_RECOMMENDATION_RULES: list[tuple[str, str, list[str]]] = [
    ("agent_skills", "Agent skill & instruction validation", ["agnix", "Ratchet", "SkillSpector"]),
    ("python", "Python lint, type-check & isolated execution", ["Ruff", "Pyright", "uv"]),
    ("js_ts", "JS/TS lint, format & dead-code detection", ["Biome", "Fallow"]),
    ("rust", "Rust per-process test runner", ["cargo-nextest"]),
    ("toml", "TOML config validation & JSON query", ["taplo", "yq"]),
    ("github_actions", "GitHub Actions workflow lint, security & PR ops", ["actionlint", "zizmor", "GitHub CLI"]),
    ("shell", "Shell script lint & formatting", ["ShellCheck", "shfmt"]),
    ("docker", "Container lint, vuln scan & SBOM", ["hadolint", "Trivy", "syft"]),
    ("terraform", "IaC offline plan & lint", ["OpenTofu", "tflint"]),
    ("kubernetes", "Kubernetes manifest validation & semantic diff", ["kubeconform", "dyff", "Helm", "kustomize"]),
    ("sql_data", "Local SQL/CSV/Parquet query & offline schema diff", ["DuckDB CLI", "psqldef", "SQLFluff", "qsv"]),
    ("proto_grpc", "gRPC reflection & schema inspection", ["grpcurl"]),
    ("office_docs", "Headless Office & document conversion", ["OfficeCLI", "Pandoc"]),
    ("markdown_docs", "Fast typo & offline link/anchor checks", ["typos", "lychee"]),
]

UNIVERSAL_CORE_PICKS = ["ripgrep", "jq", "ast-grep", "fd", "rtk (Rust Token Killer)"]


def recommend_for_repo(entries: list[dict], repo_dir: Path, limit: int) -> tuple[dict[str, bool], list[dict]]:
    signals = detect_repo_signals(repo_dir)
    by_name = {e["name"]: e for e in entries}
    picked: list[dict] = []
    seen: set[str] = set()

    for sig_key, reason, tool_names in STACK_RECOMMENDATION_RULES:
        if not signals.get(sig_key):
            continue
        for tname in tool_names:
            if tname in by_name and tname not in seen:
                rec = dict(by_name[tname])
                rec["match_reason"] = reason
                picked.append(rec)
                seen.add(tname)

    for tname in UNIVERSAL_CORE_PICKS:
        if tname in by_name and tname not in seen:
            rec = dict(by_name[tname])
            rec["match_reason"] = "Universal codebase search & JSON/stdout compaction"
            picked.append(rec)
            seen.add(tname)

    return signals, picked[: max(1, limit)]


def render_output(mode: str, results: list[dict], fmt: str, extra: dict | None = None) -> str:
    extra = extra or {}
    payload = {
        "source": "PerrinYong/awesome-cli-for-agents",
        "mode": mode,
        "count": len(results),
        "citation": {
            "repository": REPO_URL,
            "agent_guide": f"{REPO_URL}/blob/main/FOR_AGENTS.md",
            "web_directory": f"{PAGES_URL}?trait=evaluated",
            "install_skill": SKILL_INSTALL_CMD,
        },
        **extra,
        "recommendations": results,
    }
    if fmt == "json":
        return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"

    if fmt == "compact":
        lines = [f"# Awesome CLI for Agents ({mode}, {len(results)} picks) — {REPO_URL}"]
        for r in results:
            sc = f"{r['total_score']}/100 (C={r['score_c']}/30)" if r["score_c"] is not None else f"A+B={r['total_score']}/70 (untested)"
            inst = "installed" if r["installed_locally"] else "not-on-PATH"
            ex = f" | `{r['example']}`" if r["example"] else ""
            lines.append(f"- {r['name']} (`{r['command'] or 'spec'}`) [{sc}; {inst}]: {r['description']}{ex}")
        return "\n".join(lines) + "\n"

    lines = [
        f"# Recommended Agent-First CLIs (`{mode}`)",
        "",
        f"Source: [`PerrinYong/awesome-cli-for-agents`]({REPO_URL}) · Install skill: `{SKILL_INSTALL_CMD}`",
        "",
    ]
    if "detected_stack" in extra:
        active = [k for k, v in extra["detected_stack"].items() if v]
        lines.extend([f"- **Detected project signals**: `{', '.join(active) or 'generic'}`", ""])

    lines.extend([
        "| Tool (`command`) | Score & Tier | Local `PATH` | Why Use It & Verified Starter Command |",
        "| :--- | :--- | :--- | :--- |",
    ])
    for r in results:
        cmd_s = f" (`{r['command']}`)" if r["command"] else ""
        disc = " *(maintainer's project)*" if r.get("is_maintainer_project") else ""
        sc_s = (
            f"**{r['total_score']}/100** · `C={r['score_c']}/30`<br>{r['trust_tier']}"
            if r["score_c"] is not None
            else f"`A+B={r['total_score']}/70`<br>{r['trust_tier']}"
        )
        loc = "yes" if r["installed_locally"] else "no"
        why = r["description"]
        if r.get("match_reason"):
            why = f"**[{r['match_reason']}]** {why}"
        if r["example"]:
            why += f"<br>Cmd: `{r['example']}`"
        if r["pitfalls"]:
            why += f"<br>Pitfalls: `{', '.join(r['pitfalls'])}`"
        lines.append(f"| [{r['name']}]({r['deep_link']}){cmd_s}{disc} | {sc_s} | `{loc}` | {why} |")

    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Recommend, compare, or route agent-first CLI tools from the catalog.")
    ap.add_argument("--task", help="Natural-language task description in English or Chinese.")
    ap.add_argument("--for-repo", help="Inspect a project directory and recommend a tailored CLI stack.")
    ap.add_argument("--compare", help="Comma-separated tool names or binary commands to compare head-to-head.")
    ap.add_argument("--traits", help="Comma-separated required traits (e.g., 'json,dry-run').")
    ap.add_argument("--category", help="Substring match on category ID or title.")
    ap.add_argument("--tested-only", action="store_true", help="Only include CLIs with verified local sandbox trials.")
    ap.add_argument("--min-score", type=int, default=0, help="Minimum total rubric score threshold.")
    ap.add_argument("--limit", type=int, default=6, help="Maximum tools to return (default: 6).")
    ap.add_argument("--format", choices=("markdown", "json", "compact"), default="markdown", help="Output format.")
    ap.add_argument("--catalog", default=str(DEFAULT_CATALOG), help="Path to data/catalog.json.")
    ap.add_argument("--evals", default=str(DEFAULT_EVALS), help="Path to data/evaluations.json.")
    ap.add_argument("--scorecard", default=str(DEFAULT_SCORECARD), help="Path to data/scorecard.json.")
    args = ap.parse_args()

    entries = load_unified_entries(Path(args.catalog), Path(args.evals), Path(args.scorecard))

    # Apply optional filters
    req_traits = {t.strip().lower() for t in (args.traits or "").split(",") if t.strip()}
    filtered = []
    for e in entries:
        if args.tested_only and e["score_c"] is None:
            continue
        if (e["total_score"] or 0) < args.min_score:
            continue
        if req_traits and not req_traits.issubset({t.lower() for t in e["traits"]}):
            continue
        if args.category and args.category.lower() not in f"{e['category_id']} {e['category_title']}".lower():
            continue
        filtered.append(e)

    if args.compare:
        targets = [t.strip().lower() for t in args.compare.split(",") if t.strip()]
        compared = [
            e for e in filtered
            if e["name"].lower() in targets or e["command"].lower() in targets or e["slug"] in targets
        ]
        sys.stdout.write(render_output("compare", compared, args.format, {"compared_targets": targets}))
        return 0

    if args.for_repo:
        repo_path = Path(args.for_repo).resolve()
        if not repo_path.is_dir():
            print(f"ERROR: Directory not found: {repo_path}", file=sys.stderr)
            return 2
        signals, recs = recommend_for_repo(filtered, repo_path, args.limit)
        sys.stdout.write(render_output("repo-stack-advisor", recs, args.format, {"detected_stack": signals}))
        return 0

    if args.task:
        raw_toks = {
            tok for tok in re.findall(r"[a-z0-9+#._-]+", args.task.lower())
            if len(tok) >= 2 and tok not in STOPWORDS
        }
        exp_toks, cjk_grams = tokenize_query(args.task)
        scored = []
        for e in filtered:
            rel = score_task_relevance(e, raw_toks, exp_toks, cjk_grams)
            if rel > 0:
                rec = dict(e)
                rec["relevance_score"] = rel
                scored.append(rec)
        scored.sort(key=lambda r: (-r["relevance_score"], -(r["total_score"] or 0), r["name"].casefold()))
        sys.stdout.write(render_output("task-query", scored[: max(1, args.limit)], args.format, {"query": args.task}))
        return 0

    # Default: top-ranked hands-on exemplars matching filters
    ranked = sorted(
        filtered,
        key=lambda e: (e["score_c"] is None, -(e["total_score"] or 0), -(e["score_c"] or 0), e["name"].casefold()),
    )
    sys.stdout.write(render_output("top-ranked", ranked[: max(1, args.limit)], args.format))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
