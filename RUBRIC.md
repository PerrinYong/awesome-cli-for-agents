# Tool Evaluation & Quality Rubric

> **Evaluation Engineering Docs (`evaluation/`, Rubric v1.3):** This file is the quick-reference summary of our 100-point rubric. For the full natural-language scoring calibration rules, 3-probe sandbox trial protocol, empirical 8-class CLI pitfall taxonomy, machine-readable unified scorecard ([`data/scorecard.json`](data/scorecard.json)), and reusable evaluation/recommendation scripts (`audit_github_metadata.py`, `trial_runner.py`, `score_catalog.py`, `catalog_stats.py`, `recommend_cli.py`), see **[`evaluation/README.md`](evaluation/README.md)**.

`awesome-cli-for-agents` optimizes for **signal over volume**. A shorter catalog of reliable, well-engineered tools is more useful to developers and coding agents than a bloated directory of unmaintained wrappers.

Every entry is evaluated on three strictly separated dimensions (100 points total). **Unknown dimensions are never estimated or fabricated** — until a tool has been executed locally on a realistic input, its Hands-On score stays `untested`.

## Dimension A — Open-Source Code & Maintenance Health (0–35 pts)

Verifiable from repository metadata and top-level structure (`scripts/score_catalog.py`):

| Signal | Points | Criteria |
| :--- | ---: | :--- |
| **OSI / Clear License** | 0–8 | OSI-approved license (`MIT`, `Apache-2.0`, `BSD-*`, `ISC`, `MPL-2.0`, `GPL-*`, `LGPL-*`, `AGPL-*`, `Unlicense`, `CC0-1.0`) = 8; `NOASSERTION` / custom = 3; `NONE` = 0 |
| **Maintenance Cadence** | 0–8 | Not archived/disabled + push within 90d = 8; 180d = 6; 365d = 4; >365d = 1; archived/disabled/404 = 0 (removal candidate) |
| **Test & CI Engineering** | 0–8 | Top-level test dir (`tests/`, `test/`, `spec/`, etc.) = +4; `.github/` workflows = +4 |
| **Release & Docs Discipline** | 0–6 | `CONTRIBUTING.md` = +2; `SECURITY.md` = +2; `CHANGELOG` = +2 |
| **Adoption Signal** | 0–5 | `>=1000` stars = 5; `>=200` = 4; `>=50` = 3; `>=15` = 2; `>=5` = 1; `<5` = 0 *(intentionally capped at 5 pts so niche high-craft tools are not buried, while tiny brand-new wrappers still get scrutinized)* |

*(Hosted/spec entries without a public CLI repo are scored transparently under their own rule and marked `N/A` where repo signals do not apply.)*

## Dimension B — Agent-First Ergonomics & Output Discipline (0–35 pts)

Verified from source code, `--help`, or official upstream documentation:

| Signal | Points | Criteria |
| :--- | ---: | :--- |
| **Structured Output** | 0–10 | `--json`, `NDJSON`/`--jsonl`, `SARIF`, typed YAML, or compact deterministic grammar |
| **Non-Interactive Safety** | 0–10 | Runs cleanly with stdin closed / no TTY prompts / no blocking pager; deterministic exit codes |
| **Output Bounding / Token Lean** | 0–10 | Field projection (`--select`, `--fields`, `--jq`), row/byte caps (`--limit`, `--max-bytes`), or proven compaction |
| **Inner-Loop Scope Fit** | 0–5 | Tool invoked *by* coding agents for local/engineering tasks (5); hosted credit-gated wrapper (2); off-scope / chat / crypto / GUI-only (0 -> reject) |

## Dimension C — Hands-On Trial & Output Quality (0–30 pts)

**Only populated after actually running the CLI locally** on a concrete, recorded task (`data/evaluations.json`):

| Signal | Points | Criteria |
| :--- | ---: | :--- |
| **Runs Cleanly & Exit Codes** | 0–10 | Executes without undocumented errors; honors pass/fail exit codes (`0` vs non-zero) |
| **Result Accuracy & Completeness** | 0–10 | Preserves required identifiers, file/line locations, error messages, or facts without silent loss |
| **Output Compactness (`o200k_base`)** | 0–10 | Actual measured token efficiency and readability vs naive baseline |

## Quality Gates & Curation Actions

- **Keep (`>= 60` combined A+B, or `>= 75` with hands-on C)**: Solid, trustworthy listing.
- **Scrutinize / Probation (`A+B < 50`, or `stars < 10` AND hosted/credits wrapper, or missing license, or stale >18 months)**: Flag for manual code review and hands-on test before keeping.
- **Remove / Reject**:
  - Archived, disabled, `404`, or dead domain
  - Missing open-source license without clear public distribution
  - Pure thin SaaS/paid-credit wrapper with weak engineering depth or minimal adoption
  - Off-scope (coding agent runtime itself, crypto/trading, chat/social network, anti-bot/CAPTCHA bypass, interactive-only TUI)
  - Duplicate niche overlap where a clearly stronger, better-maintained tool already solves the same task better

## Evaluation Principles

1. **Zero invented scores**: Unrun tools are marked `trial: untested`, never guessed.
2. **Code inspection matters**: Before pruning or promoting a borderline tool, inspect its actual source layout, error handling, tests, and CLI parser.
3. **Every removal is logged transparently** with commit history and factual reason (no silent edits).

See [`TESTING_PLAN.md`](TESTING_PLAN.md) for the full lane-by-lane testing roadmap of untested entries and the 6-gate new-tool admission pipeline.
