# CLI Evaluation Engineering System

`awesome-cli-for-agents` is designed not merely as a static directory of links, but as a **continuously iterated CLI evaluation engineering project**.

Every tool listed in [`data/catalog.json`](../data/catalog.json) is governed by two coupled engineering assets that evolve together as we test more tools and uncover new failure modes in real AI coding-agent workflows:

1. **Natural-Language Standards, Rules & Mechanisms (`evaluation/`)** — human- and agent-readable specifications defining how tools are discovered, scoped, sandbox-tested, scored on a 100-point rubric, and pruned when quality regresses.
2. **Reusable Evaluation, Trial & Analytics CLIs (`scripts/` & `benchmarks/`)** — deterministic command-line tools that audit upstream GitHub repositories, execute candidate binaries in isolated sandboxes, measure `o200k_base` token overhead, detect unattended-agent pitfalls, and compute catalog-wide quality telemetry.

---

## 1. Closed-Loop Evaluation Architecture

```mermaid
flowchart LR
    D["1. Candidate Discovery<br/>Issues #1-#6, PRs, Releases"] --> A["2. Metadata & Code Audit<br/>scripts/audit_github_metadata.py"]
    A --> T["3. Isolated Sandbox Trial<br/>scripts/trial_runner.py"]
    T --> S["4. 100-Pt Rubric Scoring<br/>scripts/score_catalog.py"]
    S --> C["5. Coverage & Pitfall Analytics<br/>scripts/catalog_stats.py"]
    C --> E["6. Criteria & Agent-Doc Iteration<br/>evaluation/ + FOR_AGENTS.md + SKILL.md"]
    E --> D
```

Whenever a hands-on trial uncovers a new failure pattern (for example, a `status` command leaking full process environment variables, or a v2 `--export-json` schema expanding output by `22x`), we feed that empirical lesson back into:
- the natural-language standards in [`01-scoring-standards-and-rubric-deep-dive.md`](01-scoring-standards-and-rubric-deep-dive.md) and [`03-pitfall-taxonomy-and-criteria-changelog.md`](03-pitfall-taxonomy-and-criteria-changelog.md);
- automated hygiene detectors in [`scripts/trial_runner.py`](../scripts/trial_runner.py) and [`scripts/catalog_stats.py`](../scripts/catalog_stats.py);
- pitfall-hardened starter commands in [`FOR_AGENTS.md`](../FOR_AGENTS.md) and [`SKILL.md`](../SKILL.md).

---

## 2. Directory of Natural-Language Evaluation Specifications

| Document | Scope & Purpose |
| :--- | :--- |
| **[`01-scoring-standards-and-rubric-deep-dive.md`](01-scoring-standards-and-rubric-deep-dive.md)** | Detailed calibration anchors for Dimension A (`0-35` code & maintenance health), Dimension B (`0-35` agent ergonomics & trait honesty), and Dimension C (`0-30` hands-on trial & `o200k_base` token discipline), including license/monorepo edge-case rules and explicit point deductions. |
| **[`02-admission-lifecycle-and-sandbox-protocol.md`](02-admission-lifecycle-and-sandbox-protocol.md)** | Operational specification for the 6-gate pre-admission pipeline, disposable `%TEMP%` 3-probe sandbox execution protocol, testability lanes (`A`-`E`), watchlist probation, and transparent pruning/deferral logs. |
| **[`03-pitfall-taxonomy-and-criteria-changelog.md`](03-pitfall-taxonomy-and-criteria-changelog.md)** | Empirical 8-class taxonomy of real CLI pitfalls discovered across 80+ sandbox trials, guidelines for evolving the rubric when new failure modes appear, and the versioned evaluation mechanism changelog. |
| **[`../RUBRIC.md`](../RUBRIC.md)** | Quick-reference 100-point rubric summary table at repository root. |
| **[`../TESTING_PLAN.md`](../TESTING_PLAN.md)** | Live lane-by-lane backlog of remaining untested entries and recent candidate gate decisions. |
| **[`../EVALUATIONS.md`](../EVALUATIONS.md)** | Generated catalog-wide evaluation report combining Dimensions A, B, and verified hands-on C scores. |

---

## 3. Reusable Evaluation & Maintenance Tooling (`scripts/`)

All evaluation scripts run on Python 3.10+ using the standard library (automatically upgrading token measurements to exact `o200k_base` counts whenever `tiktoken` is installed) and support machine-readable `--json` / `--format json` flags so maintainers and AI agents can invoke them non-interactively.

| Script | Role in the Evaluation Pipeline | Example Invocation |
| :--- | :--- | :--- |
| **[`scripts/audit_github_metadata.py`](../scripts/audit_github_metadata.py)** | Batch-audits GitHub stars, SPDX licenses, archive status, push recency, root governance docs, and recursive monorepo test suites (`--deep-tests`) for the full catalog or pre-admission candidates. | `python3 scripts/audit_github_metadata.py --repo crate-ci/typos homeport/dyff --deep-tests` |
| **[`scripts/trial_runner.py`](../scripts/trial_runner.py)** | Executes CLI commands in a disposable `%TEMP%` sandbox (`stdin` closed, `CI=1`, `NO_COLOR=1`), measuring exit codes, median latency, `o200k_base` token deltas across output formats, ANSI leaks, stray working-tree writes, and suspected env dumps. | `python3 scripts/trial_runner.py --name "ShellCheck" --fixture-dir benchmarks/fixtures/shellcheck-diagnostics --cmd "tty=shellcheck -f tty --color=never deploy.sh" --cmd "gcc=shellcheck -f gcc deploy.sh" --cmd "json=shellcheck -f json deploy.sh" --expect-nonzero` |
| **[`scripts/score_catalog.py`](../scripts/score_catalog.py)** | Combines live GitHub metadata audit JSON with [`data/evaluations.json`](../data/evaluations.json) to score Dimensions A, B, and C without inventing untested metrics, writing [`EVALUATIONS.md`](../EVALUATIONS.md). | `python3 scripts/score_catalog.py --raw /tmp/audit.json --evals data/evaluations.json --report EVALUATIONS.md` |
| **[`scripts/catalog_stats.py`](../scripts/catalog_stats.py)** | Computes catalog coverage, category/language/trait matrices, `score_c` distributions, empirical pitfall frequencies, and sync/coverage CI quality gates. | `python3 scripts/catalog_stats.py --verify-evals-sync --min-tested-pct 70` |
| **[`scripts/recommend_cli.py`](../scripts/recommend_cli.py)** | Routes English/Chinese natural-language tasks, inspects local repo tech stacks (`--for-repo`), or compares adjacent tools (`--compare`) against [`data/scorecard.json`](../data/scorecard.json). | `python3 scripts/recommend_cli.py --for-repo . --limit 10` |
| **[`scripts/check_catalog_health.py`](../scripts/check_catalog_health.py)** | Audits live HTTP status codes, permanent redirects (`301`/`308`), archived repositories, and prolonged inactivity across all catalog URLs. | `python3 scripts/check_catalog_health.py --report /tmp/health.md` |
| **[`benchmarks/measure_cli_compaction.py`](../benchmarks/measure_cli_compaction.py)** | Recomputes byte and `o200k_base` compaction tables across checked-in real-tool fixtures (`benchmarks/fixtures/`) and writes [`benchmarks/RESULTS.md`](../benchmarks/RESULTS.md). | `python3 benchmarks/measure_cli_compaction.py` |

---

## 4. Standard End-to-End Maintainer Workflow

```bash
# 1. Pre-audit a new candidate's repository health & nested test suite (Gate 4)
python3 scripts/audit_github_metadata.py --repo owner/tool --deep-tests

# 2. Run an isolated multi-format sandbox trial & inspect token/hygiene metrics (Gate 5)
python3 scripts/trial_runner.py --name "tool" --version-cmd "tool --version" \
  --write "sample.txt=hello world" \
  --cmd "text=tool sample.txt" \
  --cmd "json=tool --json sample.txt" \
  --fail-cmd "bad=tool nonexistent.txt"

# 3. Refresh full-catalog GitHub audit & regenerate EVALUATIONS.md + data/scorecard.json
python3 scripts/audit_github_metadata.py --catalog data/catalog.json --out /tmp/audit.json
python3 scripts/score_catalog.py --raw /tmp/audit.json --evals data/evaluations.json --report EVALUATIONS.md --scorecard data/scorecard.json

# 4. Inspect statistical coverage, pitfall telemetry & query task recommendations
python3 scripts/catalog_stats.py --verify-evals-sync --min-tested-pct 70
python3 scripts/recommend_cli.py --for-repo . --format compact

# 5. Rebuild all generated artifacts, regenerate benchmarks, and run all validation suites
python3 scripts/build.py --sort
python3 benchmarks/measure_cli_compaction.py
python3 scripts/build.py --check
python3 -m unittest discover -s benchmarks -v
python3 -m unittest discover -s tests -v
uvx agnix .
```
