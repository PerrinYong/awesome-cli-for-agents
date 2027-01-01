#!/usr/bin/env python3
"""Score catalog entries transparently against RUBRIC.md without inventing runtime metrics.

Usage:
  python3 scripts/score_catalog.py --raw audit_raw.json --evals data/evaluations.json --report EVALUATIONS.md

Exit codes:
  0 — Scoring completed cleanly.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "data" / "catalog.json"
EVALS_PATH = ROOT / "data" / "evaluations.json"
REPORT_PATH = ROOT / "EVALUATIONS.md"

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
    "Tempo CLI": 522,
    "typos": 141,
}

REMOVED_ENTRIES = [
    ("Agentkit", "2027-01-01", "★0, 0 forks; proprietary customer-support chatbot workspace CLI requiring SaaS auth, off-scope for coding-agent inner loops."),
    ("Mergestorm CLI", "2027-01-01", "★2, 0 forks, no .github CI; paid-credit hosted AI review SaaS wrapper (1 credit / $0.04). Eligible for re-nomination once mature or self-hostable."),
    ("ProfileCraft", "2026-12-28", "Removed per maintainer scope cleanup (GitHub profile card generator, not a coding-agent inner-loop CLI)."),
]


def score_dimension_a(rec: dict, today: dt.date) -> tuple[int | None, list[str]]:
    """Open-source code & maintenance health (0-35)."""
    gh = rec.get("gh")
    if not gh:
        return None, ["no-github-repo"]
    sig = rec.get("code_signals", {})
    notes: list[str] = []

    # 1. License (0-8)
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

    # 2. Maintenance cadence (0-8)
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

    # 3. Tests & CI (0-8)
    has_tests = bool(sig.get("has_tests_dir")) or (name in VERIFIED_NESTED_TESTS)
    s_eng = (4 if has_tests else 0) + (4 if sig.get("has_github_dir") else 0)
    if not has_tests:
        notes.append("no-top-level-tests-dir")
    if not sig.get("has_github_dir"):
        notes.append("no-.github")

    # 4. Release & docs discipline (0-6)
    s_doc = (
        (2 if sig.get("has_contributing_md") else 0)
        + (2 if sig.get("has_security_md") else 0)
        + (2 if sig.get("has_changelog") else 0)
    )

    # 5. Adoption signal (0-5)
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

    return s_lic + s_maint + s_eng + s_doc + s_pop, notes


def score_dimension_b(rec: dict) -> tuple[int, list[str]]:
    """Agent-first ergonomics & scope fit (0-35)."""
    traits = set(rec.get("traits", []))
    ev = rec.get("evidence", "link-checked")
    notes: list[str] = []

    if "spec" in traits:
        return 30, ["spec-guide"]

    s_struct = 10 if "json" in traits else (5 if "token-lean" in traits else 2)
    s_ni = 10 if "non-interactive" in traits else (6 if "headless" in traits else 3)
    s_bound = 10 if "token-lean" in traits else (6 if ev in ("benchmarked", "source-checked") else 3)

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
    return s_struct + s_ni + s_bound + s_scope, notes


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate EVALUATIONS.md from live audit + hands-on trials.")
    parser.add_argument("--raw", required=True, help="Path to GitHub audit JSON.")
    parser.add_argument("--evals", default=str(EVALS_PATH), help="Path to hands-on evaluations JSON.")
    parser.add_argument("--report", default=str(REPORT_PATH), help="Output markdown report path.")
    args = parser.parse_args()

    raw = json.loads(Path(args.raw).read_text(encoding="utf-8"))
    evals_path = Path(args.evals)
    evals = json.loads(evals_path.read_text(encoding="utf-8")) if evals_path.exists() else {}
    today = dt.date.today()

    rows = []
    watchlist = []
    for rec in raw:
        name = rec["name"]
        if any(r[0] == name for r in REMOVED_ENTRIES):
            continue
        sa, na = score_dimension_a(rec, today)
        sb, nb = score_dimension_b(rec)
        trial = evals.get(name)
        sc = trial["score_c"] if trial else None
        gh = rec.get("gh") or {}
        stars = gh.get("stars", "-")
        lic = VERIFIED_LICENSE_OVERRIDES[name][0] if name in VERIFIED_LICENSE_OVERRIDES else gh.get("license", "-")
        ab = (sa + sb) if sa is not None else sb
        flags = na + nb
        if sa is not None and (sa <= 16 or ab < 48 or "ARCHIVED" in flags or "lic:NONE" in flags or gh.get("stars", 999) < 10):
            wl_flags = list(flags)
            if gh.get("stars", 999) < 10 and not any(f.startswith("low-stars:") for f in wl_flags):
                wl_flags.append(f"stars:{gh['stars']}<10")
            if name == "JOps for Jenkins":
                wl_flags.append("maintainer's project")
            watchlist.append((ab, name, stars, lic, sa, sb, wl_flags))
        rows.append((ab, name, rec["category_title"], stars, lic, sa, sb, sc, flags, trial))

    rows.sort(key=lambda r: (r[7] is None, -(r[0] + (r[7] or 0)), -r[0], r[1].casefold()))
    watchlist.sort(key=lambda w: (w[0], w[1].casefold()))

    tested_count = sum(1 for r in rows if r[7] is not None)
    lines = [
        "# Catalog Quality Evaluations",
        "",
        f"Generated on `{today.isoformat()}` using [`RUBRIC.md`](RUBRIC.md) and `scripts/score_catalog.py`.",
        "",
        f"- **Entries audited**: {len(rows)}",
        f"- **Hands-on local trials recorded (`C`)**: {tested_count} *(untested tools are marked `untested`, never guessed)*",
        f"- **Watchlist / Probation entries flagged**: {len(watchlist)}",
        "",
        "## Hands-On Evaluated Tools (Dimensions A + B + C / 100)",
        "",
        "| Tool | Stars | License | A: Code (35) | B: Ergonomics (35) | C: Trial (30) | Total | Trial Summary |",
        "| :--- | ---: | :--- | ---: | ---: | ---: | ---: | :--- |",
    ]
    for ab, name, _cat, stars, lic, sa, sb, sc, flags, trial in rows:
        if sc is None:
            continue
        sa_s = str(sa) if sa is not None else "N/A"
        tot = (sa + sb + sc) if sa is not None else (sb + sc)
        summary = trial.get("summary", "").replace("|", "\\|")
        lines.append(f"| **{name}** | {stars} | `{lic}` | {sa_s} | {sb} | {sc} | **{tot}** | {summary} |")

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
        "| Tool | Category | Stars | License | A (35) | B (35) | A+B (70) | C (30) | Flags |",
        "| :--- | :--- | ---: | :--- | ---: | ---: | ---: | :--- | :--- |",
    ])
    for ab, name, cat, stars, lic, sa, sb, sc, flags, _trial in rows:
        sa_s = str(sa) if sa is not None else "N/A"
        sc_s = str(sc) if sc is not None else "untested"
        fl_s = f"`{', '.join(flags)}`" if flags else "—"
        lines.append(f"| {name} | {cat.split(',')[0]} | {stars} | `{lic}` | {sa_s} | {sb} | {ab} | {sc_s} | {fl_s} |")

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
    print(f"Wrote {args.report} ({len(rows)} entries, {tested_count} hands-on tested, {len(watchlist)} flagged).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
