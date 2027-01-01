#!/usr/bin/env python3
"""Score catalog entries transparently against Rubric v1.3 without inventing runtime metrics.

Outputs:
  1. `EVALUATIONS.md` — human- and agent-readable 100-point evaluation report with
     Dimension A/B/C scores, C1/C2/C3 subscores, Trust Tiers, Watchlist, and Pruning Log.
  2. `data/scorecard.json` — unified machine-readable JSON scorecard joining live GitHub
     engineering health (A), calibrated agent ergonomics (B), and verified sandbox trials (C).

Usage:
  python3 scripts/score_catalog.py --raw audit_raw.json --evals data/evaluations.json \\
    --report EVALUATIONS.md --scorecard data/scorecard.json
"""

from __future__ import annotations

import argparse
from collections import Counter
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "data" / "catalog.json"
EVALS_PATH = ROOT / "data" / "evaluations.json"
REPORT_PATH = ROOT / "EVALUATIONS.md"
SCORECARD_PATH = ROOT / "data" / "scorecard.json"
PAGES_URL = "https://perrinyong.github.io/awesome-cli-for-agents/"
RUBRIC_VERSION = "1.3"

OSI_LICENSES = {
    "MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC",
    "MPL-2.0", "Unlicense", "CC0-1.0", "0BSD", "GPL-2.0", "GPL-3.0",
    "LGPL-2.1", "LGPL-3.0", "AGPL-3.0", "BSL-1.0", "Zlib",
}

DOC_LICENSES = {"CC-BY-4.0", "CC-BY-SA-4.0"}

# Manually verified licenses where GitHub's SPDX detector returned NOASSERTION/NONE
# (checked directly against upstream LICENSE/COPYING/package.json on 2027-01-01).
VERIFIED_LICENSE_OVERRIDES = {
    "Baku": ("GPL-3.0", "verified-license-file"),
    "Tokei": ("Apache-2.0 OR MIT", "verified-dual-license"),
    "jq": ("MIT", "verified-copying"),
    "qsv": ("MIT", "verified-copying"),
    "Firecrawl CLI": ("ISC", "pkg-json-only-no-LICENSE-file"),
    "Context Mode": ("ELv2", "source-available-ELv2"),
    "AOCI Code": ("FSL-1.1-MIT", "source-available-FSL-1.1"),
    "Miller (mlr)": ("BSD-2-Clause", "verified-license-file"),
    "Pyright": ("MIT", "verified-license-file"),
    "psqldef": ("MIT AND Apache-2.0", "verified-license-file"),
}

# Verified non-root test suites via recursive GitHub tree audit (2027-01-01).
# Avoids penalizing Rust/Go/TS monorepos whose tests live under crates/, cmd/, src/, etc.
VERIFIED_NESTED_TESTS = {
    "CLI Printing Press": 819,
    "ast-grep": 33,
    "code2prompt": 69,
    "ProjectAtlas": 29,
    "BrowserSkill": 353,
    "Firecrawl CLI": 63,
    "Moli": 2985,
    "Obscura": 204,
    "OpenSERP": 114,
    "Jujutsu (jj)": 187,
    "act": 303,
    "Cloudflare Wrangler": 1312,
    "kustomize": 343,
    "LogCLI (Loki)": 1230,
    "Stern": 25,
    "Atlas": 363,
    "Supabase CLI": 1394,
    "Baku": 445,
    "Bonedry": 24,
    "D2": 1658,
    "dyff": 10,
    "grpcurl": 9,
    "lychee": 7,
    "mermaid-cli": 2,
    "OrkasVideoStudio": 60,
    "actionlint": 128,
    "Biome": 34490,
    "Gitleaks": 19,
    "Hurl": 48,
    "jscpd": 80,
    "Ruff": 1181,
    "promtool": 322,
    "psqldef": 40,
    "shfmt": 36,
    "taplo": 4,
    "Tempo CLI": 522,
    "typos": 141,
}

REMOVED_ENTRIES = [
    ("Agentkit", "2027-01-01", "★0, 0 forks; proprietary customer-support chatbot workspace CLI requiring SaaS auth, off-scope for coding-agent inner loops."),
    ("Mergestorm CLI", "2027-01-01", "★2, 0 forks, no .github CI; paid-credit hosted AI review SaaS wrapper (1 credit / $0.04). Eligible for re-nomination once mature or self-hostable."),
    ("ProfileCraft", "2026-12-28", "Removed per maintainer scope cleanup (GitHub profile card generator, not a coding-agent inner-loop CLI)."),
]


def slugify_tool(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "tool"


def score_dimension_a_detailed(rec: dict, today: dt.date) -> tuple[int | None, dict | None, list[str]]:
    """Open-source code & maintenance health (0-35) with explicit subscores."""
    gh = rec.get("gh")
    if not gh:
        return None, None, ["no-github-repo"]
    sig = rec.get("code_signals", {})
    notes: list[str] = []

    # A1. License (0-8)
    name = rec.get("name", "")
    traits = set(rec.get("traits", []))
    raw_lic = gh.get("license", "NONE")
    lic = raw_lic
    if name in VERIFIED_LICENSE_OVERRIDES:
        lic, lic_note = VERIFIED_LICENSE_OVERRIDES[name]
        if lic_note not in ("verified-license-file", "verified-dual-license", "verified-copying"):
            notes.append(lic_note)
    if lic in OSI_LICENSES or lic in ("Apache-2.0 OR MIT", "MIT AND Apache-2.0"):
        s_lic = 8
    elif lic in DOC_LICENSES and "spec" in traits:
        s_lic = 8
    elif lic in ("NOASSERTION", "Other", "ELv2", "FSL-1.1-MIT"):
        s_lic = 3
        if not any(n.startswith("source-available") for n in notes):
            notes.append(f"lic:{lic}")
    else:
        s_lic = 0
        notes.append("lic:NONE")

    # A2. Maintenance cadence (0-8)
    if gh.get("archived") or gh.get("disabled"):
        s_maint = 0
        notes.append("ARCHIVED")
    else:
        pushed = gh.get("pushed", "")
        try:
            age_d = (today - dt.date.fromisoformat(pushed)).days
        except Exception:
            age_d = 9999
        if age_d <= 90:
            s_maint = 8
        elif age_d <= 180:
            s_maint = 6
        elif age_d <= 365:
            s_maint = 4
        else:
            s_maint = 1
            notes.append(f"stale:{age_d}d")

    # A3. Tests & CI (0-8)
    has_tests = bool(sig.get("has_tests_dir")) or (name in VERIFIED_NESTED_TESTS)
    s_eng = (4 if has_tests else 0) + (4 if sig.get("has_github_dir") else 0)
    if not has_tests:
        notes.append("no-top-level-tests-dir")
    if not sig.get("has_github_dir"):
        notes.append("no-.github")

    # A4. Release & docs discipline (0-6)
    s_doc = (
        (2 if sig.get("has_contributing_md") else 0)
        + (2 if sig.get("has_security_md") else 0)
        + (2 if sig.get("has_changelog") else 0)
    )

    # A5. Adoption signal (0-5)
    stars = int(gh.get("stars", 0))
    if stars >= 1000:
        s_pop = 5
    elif stars >= 200:
        s_pop = 4
    elif stars >= 50:
        s_pop = 3
    elif stars >= 15:
        s_pop = 2
    elif stars >= 5:
        s_pop = 1
    else:
        s_pop = 0
        notes.append(f"low-stars:{stars}")

    subs = {
        "license": s_lic,
        "maintenance": s_maint,
        "tests_ci": s_eng,
        "governance_docs": s_doc,
        "adoption": s_pop,
    }
    return sum(subs.values()), subs, notes


def score_dimension_a(rec: dict, today: dt.date) -> tuple[int | None, list[str]]:
    score, _subs, notes = score_dimension_a_detailed(rec, today)
    return score, notes


def score_dimension_b_detailed(rec: dict) -> tuple[int, dict, list[str]]:
    """Agent-first ergonomics, output discipline, rehearsal safety & scope fit (0-35, Rubric v1.3)."""
    traits = set(rec.get("traits", []))
    ev = rec.get("evidence", "link-checked")
    has_example = bool(str(rec.get("example", "")).strip())
    notes: list[str] = []

    if "spec" in traits:
        return 30, {"structured": 10, "noninteractive": 10, "discipline_safety": 5, "scope": 5}, ["spec-guide"]

    # B1. Structured output contract (0-10)
    s_struct = 10 if "json" in traits else (6 if "token-lean" in traits else 3)

    # B2. Non-interactive & headless safety (0-10)
    # Unverified link-checked entries without an upstream-checked example are capped at 8/10.
    if "non-interactive" in traits:
        s_ni = 10 if (ev != "link-checked" or has_example) else 8
    elif "headless" in traits:
        s_ni = 7
    else:
        s_ni = 3

    # B3. Output bounding, rehearsal safety & evidence rigor (0-10)
    pts_bound = 5 if ("token-lean" in traits or ev == "benchmarked") else 0
    pts_ev = 3 if (ev in ("benchmarked", "source-checked") and has_example) else (2 if ev != "link-checked" else 0)
    pts_safe = (3 if "dry-run" in traits else 0) + (2 if ("single-binary" in traits or "skill-md" in traits) else 0)
    s_bound = min(10, pts_bound + pts_ev + pts_safe)

    # B4. Inner-loop scope fit (0-5)
    desc_l = rec.get("description", "").lower()
    hosted_hit = (
        "account/credits required" in desc_l
        or bool(re.search(r"(?<!self-)hosted (?:api|service)", desc_l))
    )
    if hosted_hit:
        s_scope = 2
        notes.append("hosted-service")
    else:
        s_scope = 5

    subs = {
        "structured": s_struct,
        "noninteractive": s_ni,
        "discipline_safety": s_bound,
        "scope": s_scope,
    }
    return sum(subs.values()), subs, notes


def score_dimension_b(rec: dict) -> tuple[int, list[str]]:
    score, _subs, notes = score_dimension_b_detailed(rec)
    return score, notes


def classify_trust_tier(traits: list[str], total_score: int, score_c: int | None) -> str:
    if "spec" in traits:
        return "Spec"
    if score_c is None:
        return "Untested"
    if total_score >= 92 and score_c >= 28:
        return "Tier S"
    if total_score >= 82 and score_c >= 26:
        return "Tier A"
    return "Tier B"


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate EVALUATIONS.md and data/scorecard.json (Rubric v1.3).")
    parser.add_argument("--raw", required=True, help="Path to GitHub audit JSON.")
    parser.add_argument("--catalog", default=str(CATALOG_PATH), help="Path to data/catalog.json.")
    parser.add_argument("--evals", default=str(EVALS_PATH), help="Path to hands-on evaluations JSON.")
    parser.add_argument("--report", default=str(REPORT_PATH), help="Output markdown report path.")
    parser.add_argument("--scorecard", default=str(SCORECARD_PATH), help="Output machine-readable JSON scorecard path.")
    args = parser.parse_args()

    raw = json.loads(Path(args.raw).read_text(encoding="utf-8"))
    cat_data = json.loads(Path(args.catalog).read_text(encoding="utf-8")) if Path(args.catalog).exists() else {"categories": []}
    cat_lookup = {
        it["name"]: it
        for c in cat_data.get("categories", [])
        for it in c.get("items", [])
    }
    evals_path = Path(args.evals)
    evals = json.loads(evals_path.read_text(encoding="utf-8")) if evals_path.exists() else {}
    today = dt.date.today()

    rows = []
    watchlist = []
    scorecard_entries = []

    for rec in raw:
        name = rec["name"]
        if any(r[0] == name for r in REMOVED_ENTRIES):
            continue
        cat_item = cat_lookup.get(name, {})
        merged_rec = {**cat_item, **rec}
        if "example" not in merged_rec and "example" in cat_item:
            merged_rec["example"] = cat_item["example"]

        sa, sa_subs, na = score_dimension_a_detailed(merged_rec, today)
        sb, sb_subs, nb = score_dimension_b_detailed(merged_rec)
        trial = evals.get(name)
        sc = trial["score_c"] if trial else None
        sc_subs = trial.get("subscores") if trial else None
        pitfalls = trial.get("pitfalls", []) if trial else []
        gh = rec.get("gh") or {}
        stars = gh.get("stars")
        stars_disp = stars if stars is not None else "-"
        lic = VERIFIED_LICENSE_OVERRIDES[name][0] if name in VERIFIED_LICENSE_OVERRIDES else gh.get("license", "-")
        ab = (sa + sb) if sa is not None else sb
        tot = (ab + sc) if sc is not None else ab
        max_possible = (100 if sa is not None else 65) if sc is not None else (70 if sa is not None else 35)
        traits_list = list(merged_rec.get("traits", []))
        tier = classify_trust_tier(traits_list, tot, sc)
        flags = na + nb

        if sa is not None and (sa <= 16 or ab < 48 or "ARCHIVED" in flags or "lic:NONE" in flags or gh.get("stars", 999) < 10):
            wl_flags = list(flags)
            if gh.get("stars", 999) < 10 and not any(f.startswith("low-stars:") for f in wl_flags):
                wl_flags.append(f"stars:{gh['stars']}<10")
            if name == "JOps for Jenkins":
                wl_flags.append("maintainer's project")
            watchlist.append((ab, name, stars_disp, lic, sa, sb, wl_flags))

        rows.append((ab, name, rec["category_title"], stars_disp, lic, sa, sb, sc, sc_subs, tier, flags, trial))
        slug = slugify_tool(name)
        scorecard_entries.append({
            "name": name,
            "slug": slug,
            "category": rec["category_title"],
            "command": cat_item.get("command"),
            "url": merged_rec.get("url"),
            "deep_link": f"{PAGES_URL}#tool-{slug}",
            "language": cat_item.get("language"),
            "traits": traits_list,
            "evidence": merged_rec.get("evidence", "link-checked"),
            "stars": stars,
            "license": lic,
            "score_a": sa,
            "a_subscores": sa_subs,
            "score_b": sb,
            "b_subscores": sb_subs,
            "score_c": sc,
            "c_subscores": sc_subs,
            "total_score": tot,
            "max_possible": max_possible,
            "trust_tier": tier,
            "pitfalls": pitfalls,
            "flags": flags,
            "is_maintainer_project": cat_item.get("command") == "jops",
            "example": cat_item.get("example"),
            "trial_version": trial.get("version") if trial else None,
            "trial_date": trial.get("date") if trial else None,
            "trial_exit_code": trial.get("exit_code") if trial else None,
            "trial_summary": trial.get("summary") if trial else None,
        })

    rows.sort(key=lambda r: (r[7] is None, -(r[0] + (r[7] or 0)), -r[0], r[1].casefold()))
    watchlist.sort(key=lambda w: (w[0], w[1].casefold()))
    scorecard_entries.sort(
        key=lambda e: (e["score_c"] is None, -e["total_score"], -(e["score_c"] or 0), e["name"].casefold())
    )

    tested_count = sum(1 for r in rows if r[7] is not None)
    spec_count = sum(1 for e in scorecard_entries if e["trust_tier"] == "Spec")
    exec_cli_count = len(rows) - spec_count
    tier_counts = Counter(e["trust_tier"] for e in scorecard_entries)

    lines = [
        "# Catalog Quality Evaluations",
        "",
        f"Generated on `{today.isoformat()}` using **Rubric v{RUBRIC_VERSION}** ([`RUBRIC.md`](RUBRIC.md), [`evaluation/`](evaluation/README.md)) and `scripts/score_catalog.py`.",
        f"Machine-readable JSON scorecard: [`data/scorecard.json`](data/scorecard.json).",
        "",
        f"- **Entries audited**: `{len(rows)}` (`{exec_cli_count}` executable CLIs + `{spec_count}` specifications)",
        f"- **Hands-on local trials recorded (`C`)**: **`{tested_count} / {exec_cli_count}` (`{(tested_count / exec_cli_count * 100.0):.1f}%`)** *(untested tools remain `untested`, never guessed)*",
        f"- **Recommendation Trust Tiers**: `Tier S (Exemplar >=92)={tier_counts.get('Tier S', 0)}`, `Tier A (Verified >=82)={tier_counts.get('Tier A', 0)}`, `Tier B (Tested)={tier_counts.get('Tier B', 0)}`, `Untested={tier_counts.get('Untested', 0)}`, `Spec={tier_counts.get('Spec', 0)}`",
        f"- **Watchlist / Probation entries flagged**: `{len(watchlist)}`",
        "",
        "## Hands-On Evaluated Tools (Dimensions A + B + C / 100)",
        "",
        "*`C` subscores (`exec/fid/comp`, `0-10` each): Clean Execution & Exit Codes / Information Fidelity / `o200k_base` Compactness.*",
        "",
        "| Tool | Tier | Stars | License | A (35) | B (35) | C (`exec/fid/comp`) | Total | Trial Summary |",
        "| :--- | :--- | ---: | :--- | ---: | ---: | :--- | ---: | :--- |",
    ]
    for ab, name, _cat, stars, lic, sa, sb, sc, sc_subs, tier, flags, trial in rows:
        if sc is None:
            continue
        sa_s = str(sa) if sa is not None else "N/A"
        tot = (sa + sb + sc) if sa is not None else (sb + sc)
        c_detail = (
            f"**{sc}** (`{sc_subs['execution']}/{sc_subs['fidelity']}/{sc_subs['compactness']}`)"
            if sc_subs
            else f"**{sc}**"
        )
        summary = trial.get("summary", "").replace("|", "\\|")
        lines.append(f"| **{name}** | `{tier}` | {stars} | `{lic}` | {sa_s} | {sb} | {c_detail} | **{tot}** | {summary} |")

    lines.extend([
        "",
        "## Watchlist / Scrutinize (Low Score, Low Stars, Missing License, or Hosted Wrapper)",
        "",
        "| Tool | Stars | License | A (35) | B (35) | A+B (70) | Flags |",
        "| :--- | ---: | :--- | ---: | ---: | ---: | :--- |",
    ])
    for ab, name, stars, lic, sa, sb, flags in watchlist:
        fl_s = f"`{', '.join(flags)}`" if flags else "A+B<48"
        lines.append(f"| **{name}** | {stars} | `{lic}` | {sa} | {sb} | {ab} | {fl_s} |")

    lines.extend([
        "",
        "## Full Catalog Baseline Scores (A + B / 70)",
        "",
        "| Tool | Category | Tier | Stars | License | A (35) | B (35) | A+B (70) | C (30) | Flags |",
        "| :--- | :--- | :--- | ---: | :--- | ---: | ---: | ---: | :--- | :--- |",
    ])
    for ab, name, cat, stars, lic, sa, sb, sc, _sc_subs, tier, flags, _trial in rows:
        sa_s = str(sa) if sa is not None else "N/A"
        sc_s = str(sc) if sc is not None else "untested"
        fl_s = f"`{', '.join(flags)}`" if flags else "—"
        lines.append(f"| {name} | {cat.split(',')[0]} | `{tier}` | {stars} | `{lic}` | {sa_s} | {sb} | {ab} | {sc_s} | {fl_s} |")

    lines.extend([
        "",
        "## Removed / Pruned Entries Log",
        "",
        "Quality over volume: entries removed after objective review remain logged here transparently.",
        "",
        "| Removed Entry | Date | Reason |",
        "| :--- | :--- | :--- |",
    ])
    for rname, rdate, rreason in REMOVED_ENTRIES:
        lines.append(f"| ~~{rname}~~ | `{rdate}` | {rreason} |")

    lines.append("")
    Path(args.report).write_text("\n".join(lines), encoding="utf-8", newline="\n")

    if args.scorecard:
        scorecard_doc = {
            "rubric_version": RUBRIC_VERSION,
            "generated_on": today.isoformat(),
            "repository": "https://github.com/PerrinYong/awesome-cli-for-agents",
            "summary": {
                "total_entries": len(scorecard_entries),
                "executable_clis": exec_cli_count,
                "specifications": spec_count,
                "hands_on_tested": tested_count,
                "tested_pct_of_executable_clis": round((tested_count / exec_cli_count * 100.0), 1) if exec_cli_count else 0.0,
                "trust_tiers": dict(tier_counts),
                "watchlist_count": len(watchlist),
            },
            "entries": scorecard_entries,
        }
        sc_path = Path(args.scorecard)
        sc_path.parent.mkdir(parents=True, exist_ok=True)
        sc_path.write_text(json.dumps(scorecard_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    print(
        f"Wrote {args.report} & {args.scorecard} "
        f"({len(rows)} entries, {tested_count}/{exec_cli_count} hands-on tested, {len(watchlist)} flagged)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
