# 6-Gate Pre-Admission Mechanism, Sandbox Trial Protocol & Curation Lifecycle

This document specifies the operational workflow used to admit new CLI tools, evaluate existing untested catalog entries, and prune low-signal entries over time.

---

## 1. The 6-Gate Pre-Admission Pipeline

No newly discovered CLI enters [`data/catalog.json`](../data/catalog.json) on link inspection alone. Every candidate passes six sequential gates:

### Gate 1 — Signal-Driven Discovery
Source candidates from real agent pain points rather than indiscriminate scraping:
- Open `[Wanted CLIs]` workflow gaps (Issues `#1` Kubernetes drift, `#2` mobile/build diagnostics, `#3` DB branching & offline SQL diffs, `#6` OpenTelemetry & structured log/trace slicing);
- Community submissions via the Issue Auto-PR form or direct PRs;
- Active open-source releases solving recurring context-window or GUI-bottleneck problems.

### Gate 2 — Hard Scope Boundary
Immediately reject any candidate falling into our six out-of-scope categories:
1. **CLI coding-agent runtimes themselves** (`Claude Code`, `Codex CLI`, `OpenCode`, `Aider`, `Goose`, etc.) — this catalog curates the *tools those agents invoke*;
2. **Anti-bot, CAPTCHA, or access-control bypass utilities**;
3. **Interactive-only TUIs** that lack headless/non-interactive flags or machine-parsable stdout;
4. **Archived, disabled, dead-link, or unlicensed repositories**;
5. **Thin single-vendor SaaS, chatbot-admin, or paid-credit wrappers** with minimal adoption and no standalone local utility;
6. **Pure language libraries** without an ergonomic standalone CLI binary.

### Gate 3 — Scenario Deduplication
Compare the candidate against existing entries in the target workflow category:
- Ask: *"What concrete engineering scenario does this solve that an already-listed, higher-scoring tool cannot?"*
- Examples of **valid scenario differentiation**:
  - `Ruff` (Python lint/format) vs `Pyright` (static type checking);
  - `ShellCheck` (shell bug linting) vs `shfmt` (shebang discovery, deterministic formatting diff, and shell AST JSON);
  - `actionlint` (GitHub Actions syntax/type check) vs `zizmor` (workflow injection & permissions security audit);
  - `Difftastic` (source-code syntax-tree diff) vs `dyff` (key-path YAML/JSON/Kubernetes structural diff);
  - `xh` (REST/HTTP client) vs `grpcurl` (gRPC reflection & `.proto` client).
- Examples of **deferred overlap** (logged in [`TESTING_PLAN.md`](../TESTING_PLAN.md)):
  - `dasel` (deferred due to direct overlap with `jq` `98/100` + `yq` `97/100`);
  - `checkov` (deferred due to heavy install overlapping `Trivy` + `tflint` + `hadolint`).

### Gate 4 — Live Repository & Code Engineering Audit
Run [`scripts/audit_github_metadata.py`](../scripts/audit_github_metadata.py) with `--deep-tests`:
```bash
python3 scripts/audit_github_metadata.py --repo <owner/name> --deep-tests
```
Verify:
- Not archived/disabled and pushed within 12 months;
- Actual `LICENSE` / `COPYING` files inspected directly if GitHub SPDX returns `NOASSERTION`;
- Automated tests (top-level or nested) and CI workflows verified;
- Preliminary **`A + B >= 55 / 70`**.

### Gate 5 — Isolated Sandbox Binary Trial (Mandatory)
Download the official release binary (or invoke via isolated `uvx` / `npx` / temporary `GOBIN`) inside `%TEMP%` and execute the **3-Probe Sandbox Protocol** (Section 2 below) using [`scripts/trial_runner.py`](../scripts/trial_runner.py) or a dedicated trial script.
- Require **`C >= 25 / 30`** (and **`A + B >= 55 / 70`**).
- Document rare platform-specific exceptions transparently in [`TESTING_PLAN.md`](../TESTING_PLAN.md).

### Gate 6 — Scenario-First Bilingual Write-Up & Full Verification
1. Add the entry to [`data/catalog.json`](../data/catalog.json) with scenario-first English `description` (`55-230` chars, trailing period, no `!`, no `—`, no promotional buzzwords) and Chinese `description_zh`, honest `traits` (`1-4` tags), and a verified read-only `example` (`<= 180` chars).
2. Update the category's bilingual `guide` / `guide_zh` sub-scenario routing line.
3. Record the real trial in [`data/evaluations.json`](../data/evaluations.json) and log the gate decision in [`TESTING_PLAN.md`](../TESTING_PLAN.md).
4. Run the full verification pipeline (`score_catalog.py`, `build.py --sort`, `measure_cli_compaction.py`, `build.py --check`, unit tests, `uvx agnix .`).

---

## 2. Standardized 3-Probe Sandbox Trial Protocol

Every hands-on trial — whether executed via [`scripts/trial_runner.py`](../scripts/trial_runner.py) or a custom harness for local servers (like `Tempo CLI`, `otel-cli`, `Hurl`, or `grpcurl`) — must enforce five environmental invariants and three functional probes:

### Environmental Invariants
1. **Disposable Directory Isolation**: Run inside a fresh subdirectory under the OS temporary folder (`%TEMP%` / `/tmp`). Never leave binaries, caches, `.wtp.yml`, `report/`, or scratch files inside the repository working tree.
2. **Host Toolchain Hygiene**: Never mutate persistent user `PATH` or global Python/Node/Go/Cargo state. Redirect `GOBIN`/`GOPATH`/`GOMODCACHE`/`CARGO_TARGET_DIR` into the temp sandbox and clean up afterward.
3. **Closed Standard Input**: Always pass `stdin=subprocess.DEVNULL` (except when explicitly testing a stdin-only filter like `jc` or `shfmt -tojson`) to immediately expose open-stdin hangs.
4. **Non-Interactive Environment Variables**: Set `CI=1`, `NO_COLOR=1`, and `GIT_PAGER=cat`.
5. **Zero Secrets or Local Path Leaks**: Use synthetic fixtures and relative filenames so recorded summaries and checked-in benchmark fixtures never contain API keys, private URLs, or local usernames.

### Three Mandatory Functional Probes
1. **Probe 1 — Realistic Happy-Path Task**: Execute a representative engineering task (linting a multi-bug script, diffing two reordered YAML manifests, querying a local DB branch, compiling a parametric `.sculta` model to `.glb`, or calling a local reflection server). Verify output correctness and exit code.
2. **Probe 2 — Failure / Invalid-Input Contract**: Feed broken syntax, missing fields, or failing assertions to confirm deterministic non-zero exit status (`1`, `2`, `69`, `100`, etc.) and actionable diagnostics rather than silent exit `0` or stack-trace panics.
3. **Probe 3 — Output-Format & Hygiene Comparison**: Measure wall-clock latency (`ms`), stdout/stderr byte counts, and `o200k_base` token counts across default human output vs `--json` vs compact/projected modes (`--brief`, `-f gcc`, `jq -c`). Check for:
   - residual ANSI escape codes despite `NO_COLOR=1`;
   - untracked files/folders created in `cwd`;
   - unexpected environment dumps on stdout;
   - scoped package names (`@scope/pkg`) or subcommand flag quirks.

---

## 3. Existing-Catalog Testability Lanes (`A`–`E`)

To close the remaining untested gap systematically without ever faking cloud or hardware trials, untested entries in [`TESTING_PLAN.md`](../TESTING_PLAN.md) are grouped into five lanes:

- **Lane A (Local Offline Sandbox)**: Zero external credentials, cluster, or browser runtime required. Highest weekly sweep priority.
- **Lane B (Container / Headless Browser / Media Runtime)**: Requires Docker, Playwright/Chromium, or FFmpeg. Offline schema/config validation subcommands (e.g., `TabRetake validate --json`) may be tested early with clear scope notes.
- **Lane C (Cloud Account, Live Cluster, or Remote API)**: Requires authenticated SaaS/cloud state (`flyctl`, `Vercel CLI`, `Stern`, `LogCLI`). Offline chart/manifest subcommands (e.g., `Helm lint` & `template`) are evaluated honestly on their offline surface; pure cloud-bound tools wait for real sandbox accounts.
- **Lane D (Platform-Specific or Specialized Host Engine)**: Requires macOS (`XcodeGen`), Blender (`Baku`), or mobile emulators (`Maestro`).
- **Lane E (Open Specifications & Design Guides)**: Audited on link health, license clarity, and upstream specification freshness (`Dimension C = N/A`).

---

## 4. Ongoing Health, Watchlist & Transparent Pruning

1. **Automated Link & Archive Sweeps**: Run [`scripts/check_catalog_health.py`](../scripts/check_catalog_health.py) regularly to detect HTTP `404`s, permanent `301`/`308` repo renames, newly archived repositories, and `>365d` inactivity.
2. **Watchlist / Probation Triggers**: [`scripts/score_catalog.py`](../scripts/score_catalog.py) automatically surfaces any entry with `A <= 16`, `A + B < 48`, `stars < 10`, `ARCHIVED`, or `lic:NONE` in the Watchlist table of [`EVALUATIONS.md`](../EVALUATIONS.md).
3. **Transparent Removal Log**: When an entry fails re-audit (archived upstream, license removed, or thin credit-gated SaaS wrapper), remove it from `data/catalog.json` and append a permanent, factual row to `REMOVED_ENTRIES` in `scripts/score_catalog.py` so [`EVALUATIONS.md`](../EVALUATIONS.md) preserves an auditable pruning history.
