# Empirical Agent-CLI Pitfall Taxonomy & Evaluation Mechanism Changelog

Across 80+ isolated hands-on binary trials, we observed that many respected developer CLIs fail or waste thousands of context tokens when invoked by unattended AI coding agents. This document classifies those empirical failure modes and tracks how our evaluation mechanism evolves in response.

---

## 1. Eight-Class Agent-CLI Pitfall Taxonomy

| Class | Failure Mechanism in Unattended Agent Loops | Real Examples Discovered in Trials | Required Mitigation & Evaluation Check |
| :--- | :--- | :--- | :--- |
| **1. Open-Stdin Hangs** | Tool auto-detects non-TTY `stdin` and blocks forever waiting for piped request body when an agent harness leaves subprocess `stdin` open. | `xh` hangs on GET requests unless `--ignore-stdin` is passed. | Run all trials with `stdin=DEVNULL` *and* verify flag behavior; include `--ignore-stdin` in catalog `example`. |
| **2. Silent Exit-0 on Findings** | Security or static-analysis scanner prints HIGH/CRITICAL findings to stdout/stderr but exits `0` by default, fooling agent verification loops into treating checks as green. | `Semgrep` (needs `--error`), `Trivy` (needs `--exit-code 1`), `SkillSpector` (needs `--fail-on-findings`). | Mandatory Probe 2 (broken/vulnerable fixture) in every trial; document exact non-zero enforcement flag in `example` and `FOR_AGENTS.md`. |
| **3. Structured Output Token Explosion** | Raw `--json` or `--junitxml` embeds AST spans, empty maps, fix replacement matrices, or per-run timing arrays, consuming `2x` to `22x` more `o200k_base` tokens than human text. | `hyperfine 2.0.0 --export-json` (`3,102` vs `140 tok`, `22.2x`); `MCPorter --json` (`2,641` vs `190 tok` `--brief`, `13.9x`); `just --dump-format json` (`19.6x` vs `--list`); `Ruff --output-format json` (`+98.3%`); `ShellCheck -f json` (`+87.9%` vs `-f tty`, whereas `-f gcc` saves `-44.4%`). | Always measure `o200k_base` tokens across text, raw JSON, and projected/compact flags in [`scripts/trial_runner.py`](../scripts/trial_runner.py). Promote checked-in exemplars to `benchmarks/fixtures/`. |
| **4. Diagnostic Environment Leakage** | Health or `status` subcommands serialize the entire host process environment (`os.Environ()`) into JSON stdout, wasting `3k+` tokens and risking secret exposure in agent transcripts. | `otel-cli status` outputs `10,147 B / 3,247 tok` including a full `"env"` object of every process variable. | `scripts/trial_runner.py` scans stdout for multi-key host environment dumps (`env_leak_suspected`); warn visiting agents in `FOR_AGENTS.md`. |
| **5. Working-Tree Side-Effect Pollution** | Running a read-only analysis command silently creates untracked directories (`report/`, `.toolcache/`) in the current working directory, dirtying `git status`. | `jscpd` writes `./report/` into `cwd` unless `--output <tmp_dir>` is specified. | `scripts/trial_runner.py` snapshots workspace paths before and after each command (`stray_files_created`). |
| **6. Registry vs. Binary Name Mismatch** | PyPI or npm package name differs from the GitHub repo or executable name (or uses an `@scope/`), causing `uvx <cmd>` or `npx <cmd>` to fail with `404` or install the wrong package. | `Graphify` -> PyPI `graphifyy`; `KITE` -> PyPI `memoket-kite`; `fast-anything` -> npm `@el4cteo/fast-anything`; `TabRetake` -> npm `@gnawbit/tabretake`; `ast-grep` -> `npx --package @ast-grep/cli`. | Explicitly disclose `(PyPI: ...)` / `(npm: ...)` in `description` and `description_zh`, and use exact package flags in `example`. |
| **7. Breaking Flag & Schema Migrations** | Upstream major versions remove previously documented flags or restructure JSON output keys, breaking older LLM training priors. | `code2prompt v5.0` removed `--tokens` for `--token-map`; `Leviathan v0.3.0` rejects `-g`; `hyperfine v2.0.0` (`schema_version: 2`) moved `mean` to `summary.time_wall_clock.mean`; `Difftastic` gates JSON behind `DFT_UNSTABLE=yes`; `cargo-nextest` gates `libtest-json` behind `NEXTEST_EXPERIMENTAL_LIBTEST_JSON=1`; `shfmt -tojson` reads `stdin` only. | Record exact tested `version` in `data/evaluations.json` and update `example` + `FOR_AGENTS.md` to match current upstream releases. |
| **8. Cross-Platform Path, CRLF & Installer Quirks** | Binary name, path handling, or line-ending sensitivity differs on Windows vs Linux/macOS shells. | `ProjectAtlas` ships `projectatlas.exe` (vs `atlas`); `tflint --chdir` fails across Windows drive letters; `D2` ships `.msi` (`msiexec /a`); `lnav` retains `\r` in `log_body` on CRLF logs; `shfmt -d` flags CRLF files; `Promptfoo` keeps ANSI codes despite `NO_COLOR=1`. | `scripts/trial_runner.py` checks `ansi_in_stdout` under `NO_COLOR=1`; document platform-specific binary/flag notes transparently. |

---

## 2. How to Iterate the Evaluation Mechanism

Our evaluation standards and scripts are **living engineering assets**. Follow this 4-step protocol whenever you refine the rubric or discover a new class of agent-CLI behavior:

1. **Document the Rule in `evaluation/`**:
   - Update [`01-scoring-standards-and-rubric-deep-dive.md`](01-scoring-standards-and-rubric-deep-dive.md) if scoring weights, license overrides, or deduction rules change.
   - Add new runtime failure classes to Section 1 of this document and append an entry to the Changelog below.
2. **Automate Detection in `scripts/`**:
   - Encode repeatable checks into [`scripts/trial_runner.py`](../scripts/trial_runner.py) (sandbox runtime detectors), [`scripts/score_catalog.py`](../scripts/score_catalog.py) (rubric scorer), [`scripts/catalog_stats.py`](../scripts/catalog_stats.py) (coverage & pitfall telemetry), or [`scripts/build.py`](../scripts/build.py) (schema & sync gates).
   - Add regression unit tests in [`tests/test_evaluation_tools.py`](../tests/test_evaluation_tools.py) or [`benchmarks/test_measure_cli_compaction.py`](../benchmarks/test_measure_cli_compaction.py).
3. **Propagate Guidance to Visiting Agents**:
   - Update [`scripts/build.py`](../scripts/build.py) so [`FOR_AGENTS.md`](../FOR_AGENTS.md), [`SKILL.md`](../SKILL.md), and [`llms.txt`](../llms.txt) immediately expose high-impact pitfall mitigations and compaction recipes.
4. **Re-Score & Verify Zero Drift**:
   - Re-run `score_catalog.py`, `build.py --sort && --check`, `measure_cli_compaction.py`, `catalog_stats.py --verify-evals-sync`, all unit tests, and `uvx agnix .`.

---

## 3. Evaluation Mechanism Changelog

### `v1.3` (`2027-01-01`) — Calibrated Dimension B, Explicit C1/C2/C3 Sub-Scores, Unified `scorecard.json` & `recommend_cli.py`
- **Calibrated Dimension B (`0-35`)**: Eliminated the unverified `link-checked` 35/35 loophole by factoring evidence rigor (`source-checked` example / `benchmarked` fixture), safe mutation rehearsal (`dry-run`), and zero-install portability (`single-binary` / `skill-md`) directly into `B2` and `B3`.
- **Decomposed Dimension C (`0-30`) & Pitfall Tags**: Upgraded all `87` trial records in [`data/evaluations.json`](../data/evaluations.json) to record explicit `subscores` (`execution`, `fidelity`, `compactness`, CI-checked to sum to `score_c`) and canonical `pitfalls` tags from the 8-class taxonomy; [`scripts/trial_runner.py`](../scripts/trial_runner.py) now auto-drafts preliminary `subscores` and `pitfalls` from sandbox telemetry.
- **Unified JSON Scorecard & Trust Tiers**: [`scripts/score_catalog.py`](../scripts/score_catalog.py) now emits [`data/scorecard.json`](../data/scorecard.json) (also published at `/scorecard.json` on GitHub Pages) with objective Recommendation Trust Tiers (`Tier S`, `Tier A`, `Tier B`, `Untested`, `Spec`).
- **Agent Task Router & Stack Advisor**: Added zero-dependency [`scripts/recommend_cli.py`](../scripts/recommend_cli.py) supporting English/Chinese `--task` queries, automatic repository stack detection (`--for-repo`), and head-to-head tool disambiguation (`--compare`).
- **Crossed 70% Hands-On Coverage & 6 Checked-In Fixtures**: Admitted `taplo 0.10.0` and `kustomize v5.8.3`, evaluated `Atlas v1.4.10` and `Tokei 13.0.0-alpha.0` (`87 / 124 = 70.2%` executable CLIs tested), and checked in `typos 1.54.0` as the 6th `benchmarks/fixtures/` workload proving flat NDJSON beats human text by `-20.8%` tokens.

### `v1.2` (`2027-01-01`) — Dedicated `evaluation/` Engineering Suite, Reusable CLI Toolkit & 5 Checked-In Fixtures
- Established the dedicated [`evaluation/`](README.md) specification directory codifying calibration anchors, the 3-Probe Sandbox Protocol, and the 8-Class Agent-CLI Pitfall Taxonomy.
- Promoted and built reusable evaluation engineering CLIs in `scripts/`:
  - [`scripts/audit_github_metadata.py`](../scripts/audit_github_metadata.py) (batched GraphQL catalog & pre-admission candidate auditor with `--deep-tests` recursive test discovery);
  - [`scripts/trial_runner.py`](../scripts/trial_runner.py) (disposable `%TEMP%` sandbox runner measuring `o200k_base` token deltas and automatically detecting ANSI leaks, stray working-tree writes, and suspected process-env leaks);
  - [`scripts/catalog_stats.py`](../scripts/catalog_stats.py) (coverage, `score_c` distribution, pitfall telemetry, and `--verify-evals-sync` / `--min-tested-pct` quality gates), backed by [`tests/test_evaluation_tools.py`](../tests/test_evaluation_tools.py).
- Enforced `data/evaluations.json` <-> `data/catalog.json` schema and key synchronization inside `scripts/build.py --check`.
- Expanded checked-in real-tool compaction fixtures in `benchmarks/fixtures/` from `3` to `5` (adding `ShellCheck 0.12.0` `-f tty` vs `-f json` vs `-f gcc` and `hyperfine 2.0.0` `schema_version: 2` raw JSON vs projected wall-clock summary) and hands-on catalog coverage to `83 / 122` executable CLIs (`68.0%`).

### `v1.1` (`2027-01-01`) — 6-Gate Pre-Admission Pipeline, Monorepo Test Calibration & Visiting-Agent Briefing
- Introduced [`TESTING_PLAN.md`](../TESTING_PLAN.md) organizing remaining untested entries into Testability Lanes `A`–`E` and requiring pre-admission binary trials (`A + B >= 55`, `C >= 25`) for newly discovered tools.
- Added `VERIFIED_LICENSE_OVERRIDES` and `VERIFIED_NESTED_TESTS` in [`scripts/score_catalog.py`](../scripts/score_catalog.py) so dual-licensed repos and Go/Rust/TS monorepos are scored on verified upstream evidence rather than raw GitHub SPDX/root-folder heuristics.
- Added generated [`FOR_AGENTS.md`](../FOR_AGENTS.md) and `hands-on: XX/30` tags in `llms.txt` and `references/catalog.txt` for external visiting agents.

### `v1.0` (`2026-12-28` – `2027-01-01`) — Initial 100-Point Rubric & Three-Tier Evidence System
- Defined Dimensions A (`0-35`), B (`0-35`), and C (`0-30`) in [`RUBRIC.md`](../RUBRIC.md) with strict zero-invented-score rules and transparent pruning logs (`REMOVED_ENTRIES`).
- Established `link-checked`, `source-checked`, and `benchmarked` evidence tiers in [`data/catalog.json`](../data/catalog.json) plus initial `Ruff`, `pytest`, and `git log` `o200k_base` fixtures in `benchmarks/`.
