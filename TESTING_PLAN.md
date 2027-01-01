# Hands-On Testing & Candidate Admission Plan

Updated: `2027-01-01` · Catalog: **128 entries** (`124` CLIs + `4` guides) · Hands-on evaluated (`data/evaluations.json`): **87 (68.0% of catalog, 70.2% of executable CLIs)** · Remaining untested: **41**

This document tracks two repeatable pipelines so `awesome-cli-for-agents` stays **signal over volume**:
1. **Existing-Catalog Evaluation Sweep** (closing the gap from `87` to full coverage across testability lanes A–E);
2. **New-Tool Discovery, Pre-Admission Trial & Pruning Gate** (testing candidates *before* they enter `data/catalog.json`).

> **Full Evaluation Engineering Playbook & Reusable CLIs:** See **[`evaluation/README.md`](evaluation/README.md)** for our living natural-language specifications ([scoring calibration](evaluation/01-scoring-standards-and-rubric-deep-dive.md), [3-probe sandbox protocol](evaluation/02-admission-lifecycle-and-sandbox-protocol.md), [8-class pitfall taxonomy](evaluation/03-pitfall-taxonomy-and-criteria-changelog.md)), unified JSON scorecard ([`data/scorecard.json`](data/scorecard.json)), and reusable scripts (`scripts/audit_github_metadata.py`, `scripts/trial_runner.py`, `scripts/catalog_stats.py`, `scripts/recommend_cli.py`).

## 1. Testability Lanes for Remaining Untested Entries (41)

Every untested tool stays marked `untested` in [`EVALUATIONS.md`](EVALUATIONS.md) until a real, recorded command is executed. We split them by the environment required so weekly sweeps stay fast and honest.

### Lane A — Local Offline Sandbox (`4` tools · Priority 1)

Runnable via official release binary, `uvx`, or `npx` in an isolated temp directory with **no cloud credentials, no cluster, and no Docker**:

| Tool | Binary | Runtime | Category |
| :--- | :--- | :--- | :--- |
| CocoIndex Code | `ccc` | Python | Codebase Packing |
| Context Mode | `context-mode` | JavaScript | Output Compression |
| OpenWiki | `openwiki` | TypeScript | Codebase Packing |
| x-cmd | `x` | POSIX/Awk | Output Compression |

*Weekly cadence*: test **5–8 Lane A tools per sweep** on a tiny deterministic fixture; record exit code, latency, `o200k_base` byte/token counts (raw vs projected/text), and any gotchas (stderr noise, breaking flags, cross-platform issues).

*Verified sweep notes*:
- `CocoIndex Code`: requires `cocoindex-code[embeddings-local]` (local SentenceTransformers download) or a LiteLLM embedding provider.
- `Context Mode v2.2.26`: requires Node `>=24.15.0` and builds as an MCP/agent plugin bundle rather than a standalone root `bin`.
- `OpenWiki v0.11.0`: requires a live LLM provider credential (`OPENAI_API_KEY` / `ANTHROPIC_API_KEY`) for DeepAgents doc generation.
- `x-cmd`: POSIX shell bootstrap (`sh`/`bash` sandbox needed on Windows).

### Lane B — Local Container / Headless Browser / Media Runtime (`13` tools · Priority 2)

Requires Docker, Chromium/Playwright, Node native addons, or FFmpeg in a dedicated runner:

| Tool | Binary | Runtime | Category |
| :--- | :--- | :--- | :--- |
| agent-browser | `agent-browser` | Rust | Headless Browsers |
| agent-desktop | `agent-desktop` | Rust | Headless Browsers |
| browser-control | `browser-control` | Rust | Headless Browsers |
| BrowserSkill | `bsk` | TypeScript | Headless Browsers |
| Dagger | `dagger` | Go | CI/CD |
| Lightpanda | `lightpanda` | Zig | Headless Browsers |
| mermaid-cli | `mmdc` | JavaScript | Headless 3D |
| Moli | `moli` | Rust | Headless Browsers |
| Multiplane | `multiplane` | JavaScript | Headless 3D |
| Obscura | `obscura` | Rust | Headless Browsers |
| OrkasVideoStudio | `ovs` | TypeScript | Headless 3D |
| shot-scraper | `shot-scraper` | Python | Headless Browsers |
| Supabase CLI | `supabase` | Go | Databases |

*Cadence*: run monthly (or via contributor PR with CI/container fixture) verifying cold-start time, memory footprint, exit codes, and JSON/AXTree compactness.

### Lane C — External Auth, Cloud Account, Cluster, or Live API (`17` tools)

Requires live cloud credentials, a Kubernetes cluster, a running Loki/Jenkins server, or paid search/crawl quotas. **Never fabricate mock results as real trials.**

| Tool | Binary | Runtime | Category |
| :--- | :--- | :--- | :--- |
| Agent-Reach | `agent-reach` | Python | Headless Browsers |
| Cloudflare Wrangler | `wrangler` | TypeScript | CI/CD |
| Firecrawl CLI | `firecrawl` | TypeScript | Headless Browsers |
| flyctl | `fly` | Go | CI/CD |
| GitLab CLI | `glab` | Go | Git |
| Google Workspace CLI | `gws` | Rust | Databases |
| JOps for Jenkins | `jops` | Go | CI/CD |
| Keenable CLI | `keenable` | Rust | Headless Browsers |
| LogCLI (Loki) | `logcli` | Go | CI/CD |
| Neon CLI | `neonctl` | TypeScript | Databases |
| OpenCLI | `opencli` | JavaScript | Headless Browsers |
| OpenSERP | `openserp` | Go | Headless Browsers |
| Railway CLI | `railway` | Rust | CI/CD |
| Revyl CLI | `revyl` | Go | CI/CD |
| Stern | `stern` | Go | CI/CD |
| Vercel CLI | `vercel` | TypeScript | CI/CD |
| Zipline CLI | `zipline` | Rust | CI/CD |

*Verification path*: test read-only commands (`--dry-run`, `status`, `list`, `--help`) using maintainer/contributor opt-in sandboxes or local emulators (e.g., `kind` for `Stern`), noting exactly what was and was not executed.

### Lane D — Platform-Specific or Specialized Engine (`3` tools)

Requires macOS (`XcodeGen`), Blender (`Baku`), or mobile simulator/emulator (`Maestro`):

| Tool | Binary | Runtime | Category |
| :--- | :--- | :--- | :--- |
| Baku | `ba` | Rust | Headless 3D |
| Maestro | `maestro` | Kotlin | Verification |
| XcodeGen | `xcodegen` | Swift | CI/CD |

### Lane E — Specifications & Design Guides (`4` entries)

Document specs rather than executable CLIs. Audited via link health, license clarity, and upstream revision freshness instead of runtime score `C`:

| Tool | Binary | Runtime | Category |
| :--- | :--- | :--- | :--- |
| Agent Skills Specification (SKILL.md) | `-` | Spec | Specifications & Agent-First CLI Design Guides |
| AGENTS.md Specification | `-` | Spec | Specifications & Agent-First CLI Design Guides |
| Command Line Interface Guidelines (clig.dev) | `-` | Spec | Specifications & Agent-First CLI Design Guides |
| llms.txt Specification | `-` | Spec | Specifications & Agent-First CLI Design Guides |

---

## 2. New-Tool Discovery & Pre-Admission Pipeline

Every candidate goes through **6 sequential gates *before* admission** (no README-only additions for new discoveries):

1. **Discover** from open `[Wanted CLIs]` issues (`#1`, `#2`, `#3`, `#6`), GitHub trending / release notes, Hacker News, Mastodon/Bluesky/X builder threads, and community PRs.
2. **Scope Check**: must be invoked *by* coding agents for inner-loop engineering tasks (reject coding-agent runtimes themselves, anti-bot/CAPTCHA bypasses, interactive-only TUIs, and thin paid-credit SaaS/chatbot admin wrappers).
3. **Deduplication Check**: confirm it fills a *distinct* user scenario rather than duplicating a stronger, better-maintained entry already listed.
4. **Metadata & Code Audit**: verify live GitHub API health (not archived, active push within 12 months, clear OSI or documented license, CI/test suite depth, release artifacts).
5. **Hands-On Pre-Admission Trial**: execute the real binary/package in an isolated temp dir on a realistic input; capture exit code, latency, `o200k_base` token count, and real caveats. Require **`A + B >= 55`** and **`C >= 25`** (or documented exception for rare platform-only essentials like `XcodeGen` / `otel-cli`).
6. **Scenario-First Write-Up & Admission**: write both `description` and `description_zh` from the **user scenario perspective** (*"when you need X, do Y"*), record the trial in `data/evaluations.json`, run `scripts/score_catalog.py`, `scripts/build.py --sort && --check`, and `uvx agnix .` (`0 errors, 0 warnings`).

### Recent Candidate Gate Decisions (`2027-01-01`)

| Candidate | Decision | Real Evidence & Rationale |
| :--- | :--- | :--- |
| **kustomize** (`kubernetes-sigs/kustomize`) | **Admitted** | `★12.2k`, Apache-2.0, pushed `2026-12-27`. Trial `v5.8.3` (`C=29`): rendered production K8s overlay offline in `68 ms` (`162 B / 52 tok`, `0 B` stderr; missing base exits `1`, fills `#1`). |
| **taplo** (`tamasfe/taplo`) | **Admitted** | `★2.5k`, MIT, pushed `2026-07-28`. Trial `0.10.0` (`C=27`): extracted TOML keys as JSON in `18 ms` (`43 tok`, `0 B` stderr) and caught broken TOML (`exit 1`). Caveat: pass `--colors never` on `fmt --diff`. |
| **typos** (`crate-ci/typos`) | **Admitted** | `★4.3k`, Apache-2.0, pushed `2027-01-01`. Trial `1.54.0` (`C=29`): caught 3 source/comment typos in `24 ms` (`exit 2`); NDJSON (`330 B / 102 tok`) is `-23.3%` smaller than text (`133 tok`), `--diff` is `78 tok`, clean exits `0` (`0 B`). |
| **lychee** (`lycheeverse/lychee`) | **Admitted** | `★4.3k`, Apache-2.0, pushed `2026-12-31`. Trial `0.25.0` (`C=29`): offline link + `#anchor` check caught missing file & broken fragment in `18 ms` (`exit 2`, `139 tok` text vs `402 tok` JSON). |
| **dyff** (`homeport/dyff`) | **Admitted** | `★1.9k`, MIT, pushed `2026-12-31`. Trial `1.13.1` (`C=29`): ignored YAML key reordering in K8s Deployment diff (`141 B / 54 tok` human, `10 tok` `-o brief`, `--set-exit-code` `0`/`1`, fills `#1`). |
| **grpcurl** (`fullstorydev/grpcurl`) | **Admitted** | `★12.9k`, MIT, pushed `2026-12-30`. Trial `v1.9.4` (`C=29`): verified both live local Go gRPC reflection server (`26 ms`, `26 B / 10 tok` JSON, `NotFound` exits `69`) and offline `-proto` describe (`50 tok`). |
| **cargo-nextest** (`nextest-rs/nextest`) | **Admitted** | `★3.5k`, Apache-2.0, pushed `2027-01-01`. Trial `0.9.155` (`C=28`): per-test process runner (`exit 100` on failure in `245 ms`), `--status-level fail` (`311 tok`) and `libtest-json` NDJSON (`300 tok`). |
| **shfmt** (`mvdan/sh`) | **Admitted** | `★9.3k`, BSD-3-Clause, pushed `2026-12-28`. Trial `v3.15.0` (`C=28`): `-d` diff (`15 ms`, `82 tok`), `-f` shebang discovery (`7 tok`), and stdin `-tojson` shell AST. Complements `ShellCheck` (format/AST vs lint). |
| **Tempo CLI** (`grafana/tempo`) | **Admitted** | `★5.6k`, AGPL-3.0, pushed `2027-01-01`. Trial `v3.1.2` (`C=29`): matched injected OTLP error span via TraceQL in `226 ms` (`694 B / 203 tok` JSON) while omitting control OK span (fills `#6`). |
| **Dolt** (`dolthub/dolt`) | **Admitted** | `★25.3k`, Apache-2.0, pushed `2026-12-31`. Trial `v2.9.1` (`C=29`): isolated `review` vs `main` schema branches locally in `109 ms` (`130 B / 63 tok` `-r json`, fills `#3`). |
| **lnav** (`tstack/lnav`) | **Admitted** | `★10.9k`, BSD-2-Clause, pushed `2027-01-01`. Trial `v0.14.1` (`C=28`): headless `-n` SQL grouped 60-line log (`1,368 tok`) down to 2 JSON error rows (`54 tok`, `-96.1%`, fills `#6`). |
| **psqldef** (`sqldef/sqldef`) | **Admitted** | `★3.2k`, MIT AND Apache-2.0, pushed `2026-12-30`. Trial `v3.12.0` (`C=29`): zero-server Postgres DDL `--check` in `17 ms` (`0` identical, `2` planned/skipped DDL, `1` syntax error, fills `#3`). |
| **promtool** (`prometheus/prometheus`) | **Admitted** | `★68.6k`, Apache-2.0, pushed `2027-01-01`. Trial `v3.17.0` (`C=28`): offline `check rules` exits `0`/`1` in `137 ms` with crisp `97-tok` line/col error (fills `#6` observability). |
| **Pyright** (`microsoft/pyright`) | **Admitted** | `★15.8k`, MIT, pushed `2026-12-31`. Trial `1.1.414` (`C=28`): caught real `int + str` error with compact `806 B / 209 tok` `--outputjson`. Distinct from Ruff (lint vs type check). |
| **syft** (`anchore/syft`) | **Admitted** | `★10.2k`, Apache-2.0, pushed `2026-12-31`. Trial `v1.58.0` (`C=28`): clean CycloneDX JSON SBOM (`474 B / 170 tok`, `0 B` stderr). Distinct from Trivy (SBOM vs vuln scan). |
| **zizmor** (`zizmorcore/zizmor`) | **Admitted** | `★7.4k`, MIT, pushed `2026-12-29`. Trial `v1.34.0` (`C=27`): exit `14` catching 4 real Actions security risks. Distinct from actionlint (security vs syntax). |
| **dasel** (`TomWright/dasel`) | **Deferred (overlap)** | `★8.2k`, MIT, `v3.12.1` works (`110 ms`), but overlaps heavily with `jq` (`98/100`) and `yq` (`97/100`). Keeping catalog lean. |
| **checkov** (`bridgecrewio/checkov`) | **Deferred (overlap)** | Heavy Python install overlapping `Trivy` (`93/100`) + `tflint` (`86/100`) + `hadolint` (`89/100`). |
| **popeye** (`derailed/popeye`) | **Deferred (stale)** | Last pushed `2025-12-08` (>12 months inactive); `kubeconform` + `dyff` + `Stern` + `Helm` cover current K8s needs. |
| **xcbeautify** (`cpisciotta/xcbeautify`) | **Deferred (macOS-only)** | `★1.6k`, MIT; useful for raw `xcodebuild` log formatting, queued for next macOS contributor test (`#2`). |

### Priority Exploration Backlog (Next Discovery Cycle)

- **Issue `#1` (Kubernetes drift & diagnostics)**: `kubescape`, `kubectl-slice`
- **Issue `#2` (Xcode & Android build diagnostics)**: `xcbeautify` (macOS), `adb logcat` structured wrappers, Gradle `--scan`/JSON error parsers
- **Issue `#3` (Local DB branching & safe SQL previews)**: `pgslice`, `dblab` (Database Lab Engine)
- **Issue `#6` (OpenTelemetry & structured trace queries)**: `jaeger` CLI query tools
- **Developer workflow staples**: `bats-core` (`bats-core/bats-core`), `watchexec` (`watchexec/watchexec`)

---

## 3. How Contributors Can Submit a Trial Result

1. Run the tool on a small, reproducible, credential-free fixture (never include secrets or internal data).
2. Measure stdout size in bytes and `o200k_base` tokens (compare raw JSON vs plain/projected output when applicable).
3. Open a PR adding your entry to [`data/evaluations.json`](data/evaluations.json) using the existing schema (`date`, `version`, `command`, `exit_code`, `score_c`, `summary`) and score strictly against [`RUBRIC.md`](RUBRIC.md).
