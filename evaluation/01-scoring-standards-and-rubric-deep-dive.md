# 100-Point Scoring Standards, Calibration Anchors & Edge-Case Rules

This specification defines the detailed natural-language rules behind [`RUBRIC.md`](../RUBRIC.md) and [`scripts/score_catalog.py`](../scripts/score_catalog.py). Its goal is **reviewer reproducibility**: any human maintainer or coding agent auditing the same tool on the same commit should arrive at the same Dimension A and B score and within `±1` point on Dimension C.

---

## 1. Non-Negotiable Integrity Rules

1. **Strict Dimensional Separation**:
   - **Dimension A (`0-35`)** measures open-source repository engineering, license clarity, maintenance recency, test/CI discipline, and adoption signal.
   - **Dimension B (`0-35`)** measures agent-first CLI interface design (`--json`, closed-stdin non-interactive safety, output bounding, and inner-loop scope fit).
   - **Dimension C (`0-30`)** measures empirical runtime behavior observed during an **actual local execution** of the standalone CLI binary on a concrete input.
2. **Zero Estimated Runtime Scores**:
   - If a CLI has not been executed locally on a real task, Dimension C **must remain `untested`**. Never extrapolate `C` from README screenshots, stars, or `--help` text.
   - Executing `--version` or `--help` alone does **not** qualify for a full task evaluation; if recorded historically as a syntax probe, it must state `--help only` explicitly and cannot score above `23/30`.
   - Importing a Python/Node library API in code does **not** count as testing the standalone CLI executable.

---

## 2. Dimension A — Open-Source Code & Maintenance Health (`0–35` pts)

### A1. License Clarity (`0–8` pts)
- **`8` pts**: Clear OSI-approved open-source license (`MIT`, `Apache-2.0`, `BSD-2-Clause`, `BSD-3-Clause`, `ISC`, `MPL-2.0`, `GPL-2.0`, `GPL-3.0`, `LGPL-2.1`, `LGPL-3.0`, `AGPL-3.0`, `0BSD`, `Unlicense`, `CC0-1.0`, `Zlib`, `BSL-1.0`), or `CC-BY-4.0` / `CC-BY-SA-4.0` for specification entries (`spec` trait).
- **`3` pts**: Source-available non-OSI licenses (`ELv2`, `FSL-1.1-MIT`, `BUSL-1.1`), custom non-standard terms, or `package.json`-only license metadata without a repository `LICENSE` file.
- **`0` pts**: No license (`NONE` / all rights reserved without redistribution or public CLI terms). Triggers probation or removal.

> **Upstream Inspection Rule (Never Trust Raw GitHub SPDX Blindly):**
> GitHub's license detector frequently returns `NOASSERTION` on dual-licensed Rust repositories (`LICENSE-APACHE` + `LICENSE-MIT`, e.g., `Tokei`, `sqldef`), custom `COPYING` files describing MIT terms (`jq`, `qsv`), or monorepo subdirectories. Always inspect the actual root license files before assigning `3` or `0`, and record verified overrides transparently in `VERIFIED_LICENSE_OVERRIDES` inside [`scripts/score_catalog.py`](../scripts/score_catalog.py).

### A2. Maintenance Cadence (`0–8` pts)
- **`8` pts**: Repository active (not archived or disabled) and pushed within the last **90 days**.
- **`6` pts**: Active and pushed within **91–180 days**.
- **`4` pts**: Active and pushed within **181–365 days**.
- **`1` pt**: Active but no push for **> 365 days** (`stale:<days>d` flag).
- **`0` pts**: Archived, disabled, or HTTP `404` (`ARCHIVED` flag -> immediate removal review unless preserved purely as an unreplaceable historical standard, which our scope normally rejects).

### A3. Automated Tests & CI Workflows (`0–8` pts)
- **`+4` pts**: Automated test suite present in the repository.
- **`+4` pts**: `.github/` CI workflow directory present.

> **Monorepo & Language-Idiomatic Test Discovery Rule:**
> Go (`*_test.go` colocated in `cmd/` or `pkg/`), Rust (`#[cfg(test)]` or `crates/*/tests/`), and TypeScript monorepos (`packages/*/test/`) frequently omit a top-level `tests/` folder. Before penalizing a repository with `no-top-level-tests-dir`, run `python3 scripts/audit_github_metadata.py --repo <owner/name> --deep-tests` to count nested test files and record verified counts in `VERIFIED_NESTED_TESTS`.

### A4. Release & Governance Documentation (`0–6` pts)
- **`+2` pts**: `CONTRIBUTING.md` present at root.
- **`+2` pts**: `SECURITY.md` present at root.
- **`+2` pts**: `CHANGELOG.md` / `CHANGES.md` / `HISTORY.md` present at root.

### A5. Community Adoption Signal (`0–5` pts)
- **`5` pts**: `>= 1,000` GitHub stars
- **`4` pts**: `200–999` stars
- **`3` pts**: `50–199` stars
- **`2` pts**: `15–49` stars
- **`1` pt**: `5–14` stars
- **`0` pts**: `< 5` stars (`low-stars:<n>` watchlist flag)

*Design rationale*: Capping stars at `5/100` ensures focused, high-craft agent CLIs (such as `KITE`, `agnix`, or `Sculta`) compete on engineering merit and runtime quality rather than hype, while still flagging brand-new zero-adoption wrappers for scrutiny.

---

## 3. Dimension B — Agent-First Ergonomics & Trait Honesty (`0–35` pts)

Specification entries (`spec` trait) receive a fixed baseline of `30/35`. Executable CLIs are scored across four structural traits verified against `--help`, source code, or trial output:

| Sub-Criterion | Points | Scoring Rule & Honesty Contract (`Rubric v1.3`) |
| :--- | ---: | :--- |
| **B1. Structured Output** | `0–10` | `10` if `json` trait is verified (emits valid JSON, NDJSON, JSONL, or SARIF on stdout); `6` if no JSON mode exists but stdout follows a deterministic `token-lean` grammar (e.g., `dyff -o brief`, `psqldef --check`, `rtk`); `3` otherwise. **Never add the `json` trait to a tool that lacks machine-parsable JSON/NDJSON/SARIF output.** |
| **B2. Non-Interactive Safety** | `0–10` | `10` if `non-interactive` with an upstream-verified or benchmarked command; `8` if `non-interactive` is claimed on a `link-checked` entry not yet verified with an example; `7` if `headless` engine; `3` otherwise. |
| **B3. Output Discipline, Rehearsal Safety & Evidence** | `0–10` | Capped at `10`, summing: `+5` if `token-lean` or `benchmarked` (checked-in compaction fixture); `+3` if `source-checked`/`benchmarked` with a verified starter `example` (`+0` if `link-checked`); `+3` if `dry-run` (safe mutation preview/rollback); `+2` if `single-binary` or `skill-md` (zero-friction packaging). |
| **B4. Inner-Loop Scope Fit** | `0–5` | `5` for local/self-hostable engineering CLIs invoked directly by coding agents; `2` if dependent on a hosted account or paid-credit SaaS API (`hosted-service` flag); `0` (reject) if off-scope. |

---

## 4. Dimension C — Hands-On Trial Calibration & Deduction Schedule (`0–30` pts)

Dimension C is scored across three explicit `0–10` sub-axes stored in [`data/evaluations.json`](../data/evaluations.json) under `subscores: {execution, fidelity, compactness}` (CI enforces `execution + fidelity + compactness == score_c`) alongside canonical `pitfalls` tags, and joined into [`data/scorecard.json`](../data/scorecard.json) with objective **Recommendation Trust Tiers** (`Tier S` `>= 92` & `C >= 28`; `Tier A` `>= 82` & `C >= 26`; `Tier B` tested; `Untested`; `Spec`):

### C1. Clean Execution & Deterministic Exit Codes (`0–10` pts)
- **`10` pts**: Installs/runs cleanly as documented; returns `0` on clean/valid input and distinct non-zero codes on findings or invalid input (e.g., `psqldef --check` `0`/`2`/`1`, `typos` `0`/`2`, `ShellCheck` `0`/`1`, `grpcurl` `0`/`69`), with `0 B` extraneous stderr noise on happy path.
- **`8–9` pts**: Works reliably, but requires a non-default flag to return non-zero on findings (`Semgrep --error`, `Trivy --exit-code 1`, `SkillSpector --fail-on-findings`), emits minor runtime warnings on stderr (`MCPorter` Node SQLite experimental notice, `rtk` hook hint), or returns exit `1` on `--help` (`Bonedry`, `TabRetake validate --help`).
- **`6–7` pts**: Platform-specific path bugs (`tflint` cross-drive `--chdir` failure on Windows), requires undocumented environment gates for advertised JSON (`DFT_UNSTABLE=yes`, `NEXTEST_EXPERIMENTAL_LIBTEST_JSON=1`), or hangs if `--ignore-stdin` is omitted (`xh`).
- **`<= 5` pts**: Crashes, fails core advertised offline task, or requires interactive TTY despite flags.

### C2. Information Fidelity & Actionability (`0–10` pts)
- **`10` pts**: Output preserves exact file paths, line/column spans, rule codes, symbol names, or numeric metrics needed for an agent's next edit without hallucination-inducing ambiguity.
- **`8–9` pts**: Accurate core findings, with minor edge imperfections (e.g., `Trafilatura` retaining tiny `<nav>` text on minimal HTML fragments, `DuckDB` serializing `HUGEINT` sums as JSON strings, `lnav` keeping trailing `\r` on Windows CRLF logs).
- **`<= 7` pts**: Drops critical context, truncates mid-token without notice, or writes side-effect directories (`report/`) into the working tree unless overridden (`jscpd`).

### C3. Measured `o200k_base` Output Compactness (`0–10` pts)
- **`10` pts**: Output is naturally compact (`< 250` `o200k_base` tokens on representative tasks, `0 B` silent success like `Typst`, or structured NDJSON smaller than human text like `typos --format json` `-23.3%` and `jq -c` `-99.7%`).
- **`8–9` pts**: Moderate structured overhead (`1.1x–3.5x` vs plain text, e.g., `actionlint` `+10.8%`, `hadolint` `+13.5%`, `lychee` `2.9x`, `Ruff` `2.0x`) that compacts cleanly via field selectors (`--brief`, `-f gcc`, `jq`).
- **`6–7` pts**: Heavy unfiltered JSON bloat (`> 4x` or `> 1,500` tokens on a 1–2 file input, e.g., `Fallow` `1,967 tok`, `SQLFluff` `2,095 tok`, `zizmor` `2,554 tok`, `SkillSpector` `4,172 tok`), OR diagnostic subcommands that dump large unintended payloads (e.g., `otel-cli status` dumping `3,247 tok` of full process `env`).

### Standard Target Bands
- **`29–30 / 30` (Exemplar)**: Zero-friction execution, exact exit codes, `0 B` stderr noise, and elite `o200k_base` token efficiency (`jq`, `Ruff`, `ShellCheck`, `Dolt`, `psqldef`, `Tempo CLI`, `Sculta`, `typos`, `dyff`, `grpcurl`, `lychee`, `Helm`).
- **`27–28 / 30` (Strong Production Ready)**: Reliable execution with one documented flag caveat or moderate JSON verbosity easily solved by a 1-line projection (`ast-grep`, `hyperfine`, `Pyright`, `cargo-nextest`, `shfmt`, `Bonedry`, `otel-cli`, `TabRetake`, `wtp`).
- **`25–26 / 30` (Admissible with Documented Caveat)**: Solves a real agent problem cleanly, but carries noticeable cold-start latency, verbose JSON requiring mandatory `jq` slicing, or working-tree directory quirks (`Fallow`, `SQLFluff`, `roam-code`, `jscpd`, `TokenJuice`).
- **`< 25 / 30` (Below Pre-Admission Bar)**: New candidates scoring `< 25` on Dimension C (or `< 55` on `A + B`) are **deferred or rejected** until upstream ergonomics mature. Rare existing catalog entries scoring `23–24` (e.g., platform-specific `--chdir` bugs) stay documented transparently with exact workarounds.
