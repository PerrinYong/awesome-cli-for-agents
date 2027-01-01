#!/usr/bin/env python3
"""Catalog quality, hands-on evaluation coverage, pitfall telemetry & sync validator.

Computes repeatable metrics across `data/catalog.json` and `data/evaluations.json`:
  - category, language, trait, and evidence-tier coverage matrices
  - Dimension C (`score_c`) statistical distribution and top exemplars
  - empirical pitfall frequency mined from recorded sandbox trial summaries
  - strict schema & key synchronization checks (`--verify-evals-sync`, `--min-tested-pct`)

Zero external dependencies (Python 3.10+ standard library).
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CATALOG = ROOT / "data" / "catalog.json"
DEFAULT_EVALS = ROOT / "data" / "evaluations.json"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

ALLOWED_PITFALLS = {
    "open-stdin-hang",
    "exit-0-on-findings",
    "json-or-xml-bloat",
    "env-dump-risk",
    "cwd-side-effects",
    "package-name-mismatch",
    "flag-or-schema-change",
    "stderr-or-ansi-noise",
    "platform-or-crlf-quirk",
    "help-bloat-or-nonzero",
}

PITFALL_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("json_or_xml_bloat", re.compile(r"\bbloat\b|\bverbose\b|\d+(?:\.\d+)?x\b", re.IGNORECASE)),
    ("exit_code_caveat", re.compile(r"exits?\s+0\s+on|--error\b|--exit-code\b|--fail-on-findings\b|exits?\s+1\b.*--help", re.IGNORECASE)),
    ("stderr_or_ansi_noise", re.compile(r"\bansi\b|stderr|warning|nag\b", re.IGNORECASE)),
    ("package_or_binary_naming", re.compile(r"\bpypi\b|\bnpm\b|scoped|projectatlas\.exe|--package\b", re.IGNORECASE)),
    ("flag_or_schema_quirk", re.compile(r"removed\b|rejects\b|experimental|unstable|stdin\s+only|--ignore-stdin", re.IGNORECASE)),
    ("cwd_env_or_platform_quirk", re.compile(r"report/|cross-drive|crlf|process\s+env|\.msi\b|on\s+path\b", re.IGNORECASE)),
]


def validate_evaluations_sync(catalog: dict, evals: dict) -> list[str]:
    """Validate that every record in evaluations.json matches an executable CLI in catalog.json and obeys schema."""
    errors: list[str] = []
    cli_names: set[str] = set()
    spec_names: set[str] = set()
    for cat in catalog.get("categories", []):
        for item in cat.get("items", []):
            name = str(item.get("name", "")).strip()
            if "spec" in item.get("traits", []):
                spec_names.add(name)
            else:
                cli_names.add(name)

    for tool_name, rec in evals.items():
        if tool_name in spec_names:
            errors.append(f"[{tool_name}] Specification entry must not carry a runtime CLI trial record.")
        elif tool_name not in cli_names:
            errors.append(f"[{tool_name}] Orphan evaluation record: not found among executable CLIs in catalog.json.")
        if not isinstance(rec, dict):
            errors.append(f"[{tool_name}] Evaluation record must be a JSON object.")
            continue
        date_s = str(rec.get("date", "")).strip()
        if not DATE_RE.match(date_s):
            errors.append(f"[{tool_name}] Invalid trial 'date' '{date_s}' (expected YYYY-MM-DD).")
        for field in ("version", "command", "summary"):
            val = rec.get(field)
            if not isinstance(val, str) or not val.strip():
                errors.append(f"[{tool_name}] Missing or empty '{field}' string in evaluations.json.")
        exit_code = rec.get("exit_code")
        if isinstance(exit_code, bool) or not isinstance(exit_code, int):
            errors.append(f"[{tool_name}] 'exit_code' must be an integer, got {exit_code!r}.")
        score_c = rec.get("score_c")
        if isinstance(score_c, bool) or not isinstance(score_c, int) or not (0 <= score_c <= 30):
            errors.append(f"[{tool_name}] 'score_c' must be an integer in 0..30, got {score_c!r}.")
        subs = rec.get("subscores")
        if not isinstance(subs, dict):
            errors.append(f"[{tool_name}] Missing 'subscores' object ({{execution, fidelity, compactness}}).")
        else:
            sub_keys = ("execution", "fidelity", "compactness")
            if set(subs.keys()) != set(sub_keys):
                errors.append(f"[{tool_name}] 'subscores' must define exact keys {sub_keys}.")
            elif all(not isinstance(subs[k], bool) and isinstance(subs[k], int) and 0 <= subs[k] <= 10 for k in sub_keys):
                if isinstance(score_c, int) and sum(subs[k] for k in sub_keys) != score_c:
                    errors.append(f"[{tool_name}] 'subscores' sum {sum(subs.values())} != score_c {score_c}.")
            else:
                errors.append(f"[{tool_name}] Each subscore must be an integer in 0..10.")
        pitfalls = rec.get("pitfalls")
        if not isinstance(pitfalls, list) or any(not isinstance(p, str) or p not in ALLOWED_PITFALLS for p in pitfalls):
            errors.append(f"[{tool_name}] 'pitfalls' must be a list of canonical tags from ALLOWED_PITFALLS.")
    return errors


def compute_stats(catalog: dict, evals: dict) -> dict:
    categories = catalog["categories"]
    all_items = [item for cat in categories for item in cat["items"]]
    guides = [item for item in all_items if "spec" in item.get("traits", [])]
    clis = [item for item in all_items if "spec" not in item.get("traits", [])]
    tested_clis = [item for item in clis if item["name"] in evals]

    evidence_counts = Counter(str(item.get("evidence", "link-checked")) for item in all_items)
    trait_counts = Counter(t for item in all_items for t in item.get("traits", []))
    lang_counts = Counter(str(item.get("language", "Unknown")) for item in clis)

    scores = [int(evals[item["name"]]["score_c"]) for item in tested_clis]
    score_buckets = {
        "29-30 (exemplar)": sum(1 for s in scores if 29 <= s <= 30),
        "27-28 (strong)": sum(1 for s in scores if 27 <= s <= 28),
        "25-26 (admissible_with_caveat)": sum(1 for s in scores if 25 <= s <= 26),
        "0-24 (legacy_or_platform_quirk)": sum(1 for s in scores if s <= 24),
    }

    pitfall_hits: dict[str, int] = {}
    for label, pattern in PITFALL_PATTERNS:
        pitfall_hits[label] = sum(1 for item in tested_clis if pattern.search(evals[item["name"]].get("summary", "")))

    category_rows = []
    for cat in categories:
        c_items = cat["items"]
        c_clis = [it for it in c_items if "spec" not in it.get("traits", [])]
        c_tested = [it for it in c_clis if it["name"] in evals]
        c_scores = [int(evals[it["name"]]["score_c"]) for it in c_tested]
        c_untested = [it["name"] for it in c_clis if it["name"] not in evals]
        category_rows.append({
            "id": cat["id"],
            "title": cat["title"],
            "entries": len(c_items),
            "executable_clis": len(c_clis),
            "tested_clis": len(c_tested),
            "tested_pct": round((len(c_tested) / len(c_clis)) * 100.0, 1) if c_clis else None,
            "mean_score_c": round(statistics.mean(c_scores), 2) if c_scores else None,
            "untested_names": c_untested,
        })

    tested_pct = round((len(tested_clis) / len(clis)) * 100.0, 1) if clis else 0.0
    return {
        "summary": {
            "total_entries": len(all_items),
            "executable_clis": len(clis),
            "specifications_and_guides": len(guides),
            "entries_with_command_examples": sum(1 for it in all_items if it.get("example")),
            "hands_on_tested_clis": len(tested_clis),
            "untested_clis": len(clis) - len(tested_clis),
            "tested_pct_of_executable_clis": tested_pct,
            "tested_pct_of_all_entries": round((len(tested_clis) / len(all_items)) * 100.0, 1) if all_items else 0.0,
        },
        "evidence_tiers": dict(sorted(evidence_counts.items())),
        "score_c_distribution": {
            "count": len(scores),
            "min": min(scores) if scores else None,
            "median": statistics.median(scores) if scores else None,
            "mean": round(statistics.mean(scores), 2) if scores else None,
            "max": max(scores) if scores else None,
            "buckets": score_buckets,
        },
        "empirical_pitfall_mentions": pitfall_hits,
        "categories": category_rows,
        "traits": dict(trait_counts.most_common()),
        "languages": dict(lang_counts.most_common()),
    }


def render_markdown(stats: dict, sync_errors: list[str]) -> str:
    s = stats["summary"]
    dist = stats["score_c_distribution"]
    lines = [
        "# Catalog & Evaluation Engineering Telemetry",
        "",
        f"- **Total entries**: `{s['total_entries']}` (`{s['executable_clis']}` executable CLIs + `{s['specifications_and_guides']}` specifications/guides)",
        f"- **Verified starter commands**: `{s['entries_with_command_examples']}`",
        f"- **Hands-on sandbox-evaluated CLIs**: **`{s['hands_on_tested_clis']} / {s['executable_clis']}` (`{s['tested_pct_of_executable_clis']}%`)** · Remaining untested CLIs: `{s['untested_clis']}`",
        f"- **Evidence tiers**: `benchmarked={stats['evidence_tiers'].get('benchmarked', 0)}`, `source-checked={stats['evidence_tiers'].get('source-checked', 0)}`, `link-checked={stats['evidence_tiers'].get('link-checked', 0)}`",
        f"- **Dimension C (`score_c / 30`)**: min `{dist['min']}`, median `{dist['median']}`, mean `{dist['mean']}`, max `{dist['max']}`",
        f"- **Evaluation sync validation**: `{'PASS (0 errors)' if not sync_errors else f'FAIL ({len(sync_errors)} errors)'}`",
        "",
        "## 1. Coverage by Workflow Category",
        "",
        "| Category | CLIs | Tested | Coverage | Mean `C` (/30) | Remaining Untested |",
        "| :--- | ---: | ---: | ---: | ---: | :--- |",
    ]
    for row in stats["categories"]:
        if row["executable_clis"] == 0:
            lines.append(f"| {row['title']} | 0 (4 specs) | n/a | n/a | n/a | *(specifications)* |")
            continue
        rem = ", ".join(row["untested_names"][:5])
        if len(row["untested_names"]) > 5:
            rem += f" (+{len(row['untested_names']) - 5} more)"
        rem = rem or "100% complete"
        mean_s = f"{row['mean_score_c']:.2f}" if row["mean_score_c"] is not None else "-"
        lines.append(
            f"| {row['title']} | {row['executable_clis']} | {row['tested_clis']} | **{row['tested_pct']:.1f}%** | `{mean_s}` | {rem} |"
        )

    lines.extend([
        "",
        "## 2. Dimension C Score Distribution & Empirical Pitfall Detections",
        "",
        "| Score Band | Evaluated CLIs |",
        "| :--- | ---: |",
    ])
    for bucket, cnt in dist["buckets"].items():
        lines.append(f"| `{bucket}` | `{cnt}` |")

    lines.extend([
        "",
        "| Empirical Pitfall Signal (Mined from `evaluations.json`) | Trials Documenting Signal |",
        "| :--- | ---: |",
    ])
    for key, cnt in stats["empirical_pitfall_mentions"].items():
        lines.append(f"| `{key}` | `{cnt}` |")

    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Compute catalog quality statistics and validate evaluations.json sync.")
    ap.add_argument("--catalog", default=str(DEFAULT_CATALOG), help="Path to data/catalog.json.")
    ap.add_argument("--evals", default=str(DEFAULT_EVALS), help="Path to data/evaluations.json.")
    ap.add_argument("--format", choices=("markdown", "json"), default="markdown", help="Output format.")
    ap.add_argument("--out", help="Optional output file path.")
    ap.add_argument("--verify-evals-sync", action="store_true", help="Fail non-zero if evaluations.json has orphan or malformed entries.")
    ap.add_argument("--min-tested-pct", type=float, default=None, help="Fail non-zero if hands-on tested % of executable CLIs is below threshold.")
    args = ap.parse_args()

    catalog = json.loads(Path(args.catalog).read_text(encoding="utf-8"))
    evals = json.loads(Path(args.evals).read_text(encoding="utf-8"))
    sync_errors = validate_evaluations_sync(catalog, evals)
    stats = compute_stats(catalog, evals)
    stats["sync_errors"] = sync_errors

    rendered = (
        json.dumps(stats, indent=2, ensure_ascii=False) + "\n"
        if args.format == "json"
        else render_markdown(stats, sync_errors)
    )
    if args.out:
        Path(args.out).write_text(rendered, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(rendered)

    if args.verify_evals_sync and sync_errors:
        for err in sync_errors:
            print(f"SYNC ERROR: {err}", file=sys.stderr)
        return 1

    actual_pct = stats["summary"]["tested_pct_of_executable_clis"]
    if args.min_tested_pct is not None and actual_pct < args.min_tested_pct:
        print(
            f"COVERAGE GATE FAILED: tested executable CLIs {actual_pct:.1f}% < required {args.min_tested_pct:.1f}%",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
