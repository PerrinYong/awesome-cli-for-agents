# Catalog Quality Evaluations

Generated on `2027-01-01` using [`RUBRIC.md`](RUBRIC.md) and `scripts/score_catalog.py`.

- **Entries audited**: 116
- **Hands-on local trials recorded (`C`)**: 59 *(untested tools are marked `untested`, never guessed)*
- **Watchlist / Probation entries flagged**: 4

## Hands-On Evaluated Tools (Dimensions A + B + C / 100)

| Tool | Stars | License | A: Code (35) | B: Ergonomics (35) | C: Trial (30) | Total | Trial Summary |
| :--- | ---: | :--- | ---: | ---: | ---: | ---: | :--- |
| **code-review-graph** | 33348 | `MIT` | 35 | 35 | 29 | **99** | Exit 0/0 in 1.3 s building schema v15 graph + FTS index (4 nodes, 4 edges). Crisp status output: 133 B/55 tok. |
| **qsv** | 3942 | `MIT` | 35 | 35 | 28 | **98** | Exit 0/0 in 167 ms. Clean CSV stats (1,156 B/484 tok) and JSON Schema inference (1,349 B/403 tok) with zero extra noise. |
| **jq** | 36589 | `MIT` | 33 | 35 | 30 | **98** | Exit 0 in 82 ms. Projected 71,827 B/17,619 tok catalog.json down to 216 B/53 tok (-99.7% tok) with exact field preservation. |
| **DuckDB CLI** | 44726 | `MIT` | 33 | 35 | 29 | **97** | Exit 0 in 159 ms. -json: 136 B/59 tok vs ASCII table 477 B/124 tok (-52.4% tok). Caveat: SUM(stars) HUGEINT serializes as a JSON string. |
| **Miller (mlr)** | 10083 | `BSD-2-Clause` | 33 | 35 | 29 | **97** | Exit 0 in 81 ms. Filtered CSV to typed JSON (115 B/51 tok; numeric fields stay integers, not strings) with zero noise. |
| **ripgrep** | 71465 | `Unlicense` | 33 | 35 | 29 | **97** | Exit 0 in 127 ms. Bounded text: 966 B/279 tok vs --json: 3,233 B/950 tok (3.4x bloat). Prefer plain bounded text unless parsing events. |
| **yq** | 16523 | `MIT` | 33 | 35 | 29 | **97** | Exit 0 in 119 ms. Clean JSON slice (123 B/46 tok) and exact scalar extraction ('echo $FOO', 5 tok) with zero extra noise. |
| **OpenTofu** | 31392 | `MPL-2.0` | 35 | 31 | 29 | **95** | Exit 1 in 177 ms catching HCL syntax error offline (no cloud creds needed). Clean structured diagnostics: 733 B/207 tok. |
| **Pandoc** | 47469 | `GPL-2.0` | 35 | 31 | 29 | **95** | Exit 0/0 in 328 ms. HTML->GFM Markdown: 45 B/15 tok vs JSON AST: 370 B/138 tok (9.2x larger; prefer -t gfm for reading). |
| **jc (JSON Convert)** | 8728 | `MIT` | 33 | 35 | 26 | **94** | Exit 0; accurate typed numeric JSON (2/2 rows). Adds +25% tokens on tiny 2-row table (246 B/79 tok vs 166 B/63 tok raw), worth it for parsing safety. |
| **uv** | 94154 | `Apache-2.0` | 35 | 30 | 29 | **94** | Exit 0/0 in 355 ms. Fast isolated Python execution with clean stdout and predictable non-interactive behavior. |
| **roam-code** | 519 | `Apache-2.0` | 32 | 35 | 26 | **93** | Exit 0/0 in 516 ms with fresh index metadata. Caveat: verbose JSON (4,966 B/1,537 tok even on 2 tiny Python files). |
| **Biome** | 26633 | `Apache-2.0` | 35 | 31 | 27 | **93** | Exit 1 on lint error with valid structured JSON stdout (524 B/156 tok) and separate stderr diagnostics. |
| **Difftastic** | 26438 | `MIT` | 31 | 35 | 27 | **93** | Exit 0 in 350 ms. Inline text: 180 B/67 tok vs JSON: 706 B/215 tok (3.2x bloat). Caveat: JSON output requires DFT_UNSTABLE=yes. |
| **Semgrep** | 18621 | `LGPL-2.1` | 35 | 31 | 27 | **93** | Exit 0 in 2.7 s catching 1 real bug (1,822 B/584 tok JSON). Caveat: pass --error so CI/agents get non-zero exit on findings. |
| **Trivy** | 41532 | `Apache-2.0` | 35 | 31 | 27 | **93** | Exit 0 in 8.4 s catching 4 misconfigs (5,586 B/1,439 tok JSON). Caveat: pass --exit-code 1 if CI should fail on findings. |
| **fd** | 45703 | `Apache-2.0` | 35 | 30 | 28 | **93** | Exit 0 in 155 ms. Exact path listing (4 .py files, 674 B/205 tok; 7 root .md files) with zero banner or color noise. |
| **rtk (Rust Token Killer)** | 91998 | `Apache-2.0` | 35 | 30 | 28 | **93** | Exit 0 in 508 ms. Compact output: 49 B/12 tok vs git status 100 B/23 tok (-47.8% tok). Caveat: prints 'No hook installed' nag on stderr. |
| **GitHub CLI** | 47952 | `MIT` | 29 | 35 | 29 | **93** | Exit 0/0/0. Default TSV: 605 B/244 tok; 6-field JSON: 1,453 B/487 tok (2x bloat); --jq projected lines: 238 B/82 tok (-66.4% vs TSV, -83.2% vs JSON). |
| **just** | 37268 | `CC0-1.0` | 33 | 31 | 29 | **93** | Exit 0/0 in 213 ms. --list: 61 B/16 tok vs --dump-format json: 1,199 B/313 tok (19.6x smaller for discovery). |
| **Leviathan** | 891 | `Apache-2.0` | 34 | 30 | 29 | **93** | Exit 0/0 in 38 ms. Ranked citation output (180 B/61 tok) with built-in 'next:' follow-up hint. Note: v0.3.0 rejects -g flag. |
| **Ruff** | 52375 | `MIT` | 33 | 31 | 29 | **93** | Exit 1/1 on 3 findings. Text: 655 B/249 tok; raw JSON: 1,900 B/604 tok; 3-field projected JSON: 180 B/57 tok (-77.1% vs text, -90.6% vs raw JSON). |
| **Fallow** | 5619 | `MIT` | 35 | 31 | 26 | **92** | Exit 0 in 290 ms with versioned JSON schema and gate_outcomes. Caveat: verbose (7,283 B/1,967 tok even on 2 tiny files); filter before context. |
| **agnix** | 537 | `Apache-2.0` | 34 | 31 | 27 | **92** | Exit 1; dogfooding caught real SKILL.md parent-dir name mismatch in this repo (2,753 B/777 tok readable diagnostics). |
| **AOCI Code** | 3443 | `FSL-1.1-MIT` | 30 | 35 | 27 | **92** | Exit 3 in 122 ms on uninitialized repo with clean versioned JSON error contract (250 B/68 tok, error_code='config'). |
| **GitIngest** | 16468 | `MIT` | 35 | 30 | 27 | **92** | Exit 0; clean 2-file digest (395 B/68 tok), matching its own 'Estimated tokens: 68' count. Minor caveat: INFO/JSON logs emitted on stderr. |
| **ast-grep** | 17314 | `MIT` | 33 | 31 | 28 | **92** | Exit 0, 2/2 exact AST matches. Raw --json: 2,267 B/713 tok; projected {line,text}: 67 B/28 tok (-96.1% tok). Note: npx needs --package. |
| **Hurl** | 19496 | `Apache-2.0` | 33 | 31 | 28 | **92** | Exit 0/0 in 155 ms against local HTTP server (4/4 assertions pass). --json dumps full headers (1,065 B/360 tok); plain --test is a 1-line summary. |
| **sqlite-utils** | 2296 | `Apache-2.0` | 29 | 35 | 28 | **92** | Exit 0/0/0 across JSONL ingest, schema count, and SQL query. Clean minimal JSON output (102 B/40 tok for 3 rows). |
| **syft** | 10161 | `Apache-2.0` | 33 | 31 | 28 | **92** | Exit 0 in 2.4 s emitting valid CycloneDX JSON SBOM (474 B/170 tok) with 0 B stderr noise. |
| **xh** | 8342 | `MIT` | 33 | 31 | 28 | **92** | Exit 0 (200) / Exit 4 (404) in 178 ms, 24 B/11 tok. Gotcha: pass --ignore-stdin to avoid hanging on unclosed subprocess stdin. |
| **Trafilatura** | 7416 | `Apache-2.0` | 31 | 35 | 25 | **91** | Exit 0; valid JSON (137 B/32 tok, -50% vs raw HTML 236 B/64 tok). Caveat: tiny <nav> snippet kept nav text inside extracted body. |
| **actionlint** | 4522 | `MIT` | 31 | 31 | 29 | **91** | Exit 1 in 226 ms catching real invalid checkout input. Text: 530 B/158 tok vs JSON: 646 B/175 tok (+10.8% tok, unusually compact JSON). |
| **ShellCheck** | 40685 | `GPL-3.0` | 31 | 31 | 29 | **91** | Exit 1 on 8 findings. Raw -f json: 2,388 B/760 tok (~1.9x gcc 1,142 B/399 tok); projected {l,c,m}: 634 B/203 tok (-73.3% vs json, -49.1% vs gcc). |
| **Worktrunk** | 13219 | `Apache-2.0` | 31 | 31 | 29 | **91** | Exit 0/0 in 550 ms. Schema-v2 JSON: 1,116 B/350 tok vs plain wt list: 183 B/46 tok (7.6x smaller for quick checks). |
| **SQLFluff** | 10088 | `MIT` | 33 | 31 | 26 | **90** | Exit 1 in 14.4 s (cold install) catching SQL lint bugs. Caveat: verbose JSON (4,973 B/2,095 tok for 1 line); project fields first. |
| **TokenJuice** | 561 | `MIT` | 34 | 30 | 26 | **90** | Exit 0 in 6.5 s compacting git status (204 B/52 tok -> 169 B/41 tok, -21.2%). Minor caveat: keeps git hint line + compaction footer. |
| **hyperfine** | 29587 | `Apache-2.0` | 31 | 31 | 28 | **90** | Exit 0 in 224 ms. Stdout summary: 175 B/59 tok; --export-json: 2,696 B/791 tok (13.4x bloat due to raw run arrays; summarize before context). |
| **Gitleaks** | 32292 | `MIT` | 33 | 31 | 25 | **89** | Exit 0 in 389 ms (10.6 ms scan). Note: AWS doc example key was allowlisted (0 findings); ANSI colors still emitted on stderr. |
| **jscpd** | 6769 | `MIT` | 33 | 31 | 25 | **89** | Exit 0; compact stdout summary (146 B/40 tok) finding 1 real clone. Caveat: writes report/ dir into cwd unless --output specifies tmp. |
| **llm** | 13011 | `Apache-2.0` | 29 | 35 | 25 | **89** | Exit 0; clean plain-text list (1,056 B/441 tok). Read-only subcommand only (no API completion tested); heavy 30-pkg cold install via uvx. |
| **Repomix** | 30249 | `MIT` | 33 | 30 | 26 | **89** | Exit 0; clean XML pack (7,238 B/1,644 tok) with built-in secret scan. Minor caveat: ANSI colors & web promo footer on stdout. |
| **hadolint** | 12633 | `GPL-3.0` | 29 | 31 | 29 | **89** | Exit 1 in 303 ms catching 4 Dockerfile bugs. -f json: 918 B/278 tok vs text 697 B/245 tok (+13.5% tok, unusually compact JSON). |
| **OfficeCLI** | 34417 | `Apache-2.0` | 29 | 31 | 29 | **89** | Exit 0/0/0 in 2.1 s creating, editing, and querying a real .xlsx cell as clean JSON (306 B/92 tok, 0 B stderr). |
| **Pyright** | 15796 | `MIT` | 29 | 31 | 28 | **88** | Exit 1 catching real Python type error (int + str) with compact JSON diagnostics (806 B/209 tok). Cold uvx install ~17.8 s. |
| **ProjectAtlas** | 518 | `MIT` | 32 | 28 | 27 | **87** | Exit 0/0 in 449 ms with 0 B stderr. Caveat: verbose repo map (2,018 B/939 tok even on 2 files); Windows exe is projectatlas.exe. |
| **tflint** | 5878 | `MPL-2.0` | 31 | 31 | 24 | **86** | Exit 1 in 89 ms emitting valid JSON error (283 B/82 tok). Real Windows caveat: cross-drive --chdir fails (use cwd instead). |
| **code2prompt** | 7804 | `MIT` | 29 | 30 | 27 | **86** | Exit 0 in 547 ms (200 B/69 tok pack + stderr token-share bar chart). Caveat: v5 removed --tokens in favor of --token-map. |
| **promtool** | 68621 | `Apache-2.0` | 35 | 23 | 28 | **86** | Exit 0 (valid) / Exit 1 (bad PromQL) in 137 ms with concise 97-tok line/col error. Note: no --json flag on check rules. |
| **zizmor** | 7412 | `MIT` | 27 | 31 | 27 | **85** | Exit 14 in 557 ms catching 4 real Actions security issues (pull_request_target, write-all, injection). Caveat: verbose JSON (10,961 B/2,554 tok). |
| **kubeconform** | 3301 | `Apache-2.0` | 25 | 31 | 29 | **85** | Exit 1 in 756 ms catching invalid replicas string offline (no cluster needed). Compact JSON diagnostics: 665 B/175 tok. |
| **Ratchet** | 620 | `MIT` | 34 | 23 | 27 | **84** | Exit 0 in 297 ms on this repo with terse stdout (65 B/18 tok: '0 rules, 0 examples run, 0 stale references.'). |
| **gron** | 14552 | `MIT` | 20 | 35 | 29 | **84** | Exit 0 in 248 ms. Flattened nested JSON into 219 B/62 tok grep-able lines and cleanly reconstructed minimal valid JSON via --ungron. |
| **Typst** | 58206 | `Apache-2.0` | 31 | 23 | 29 | **83** | Exit 0 in 1,387 ms; produced valid 9,180 B PDF with 0 B stdout and 0 B stderr (clean silent-success ergonomics). |
| **skills (Vercel Labs)** | 45960 | `MIT` | 29 | 30 | 23 | **82** | Exit 0 on --help only (no install tested). Caveat: verbose top-level help (8,564 B/1,849 tok) dumps full usage into context. |
| **Jujutsu (jj)** | 33075 | `Apache-2.0` | 33 | 20 | 28 | **81** | Exit 0/0 in 148 ms. Compact status (48 tok) and undo-ready op log (85 tok) with zero pager hangs. |
| **D2** | 26336 | `MPL-2.0` | 29 | 23 | 29 | **81** | Exit 0/0 in 129 ms validating syntax and rendering a 6,560 B SVG cleanly. Note: Windows release ships .msi (msiexec /a extracts cleanly). |
| **act** | 73083 | `MIT` | 33 | 20 | 26 | **79** | Exit 0 in 922 ms listing this repo's workflows (980 B/161 tok). Dry listing only (no Docker job run); Docker socket log on stderr. |
| **sd** | 7564 | `MIT` | 23 | 23 | 29 | **75** | Exit 0 in 91 ms. Clean non-mutating replacement preview (24 B/12 tok) with standard regex syntax. |

## Watchlist / Scrutinize (Low Score, Low Stars, Missing License, or Hosted Wrapper)

| Tool | Stars | License | A (35) | B (35) | A+B (70) | Flags |
| :--- | ---: | :--- | ---: | ---: | ---: | :--- |
| **sd** | 7564 | `MIT` | 23 | 23 | 46 | `no-top-level-tests-dir` |
| **Baku** | 1832 | `GPL-3.0` | 31 | 16 | 47 | A+B<48 |
| **Command Line Interface Guidelines (clig.dev)** | 3957 | `CC-BY-SA-4.0` | 17 | 30 | 47 | `no-top-level-tests-dir, no-.github, spec-guide` |
| **JOps for Jenkins** | 6 | `Apache-2.0` | 27 | 31 | 58 | `stars:6<10, maintainer's project` |

## Full Catalog Baseline Scores (A + B / 70)

| Tool | Category | Stars | License | A (35) | B (35) | A+B (70) | C (30) | Flags |
| :--- | :--- | ---: | :--- | ---: | ---: | ---: | :--- | :--- |
| code-review-graph | Codebase Packing | 33348 | `MIT` | 35 | 35 | 70 | 29 | — |
| qsv | Databases | 3942 | `MIT` | 35 | 35 | 70 | 28 | — |
| jq | Databases | 36589 | `MIT` | 33 | 35 | 68 | 30 | — |
| DuckDB CLI | Databases | 44726 | `MIT` | 33 | 35 | 68 | 29 | — |
| Miller (mlr) | Databases | 10083 | `BSD-2-Clause` | 33 | 35 | 68 | 29 | — |
| ripgrep | Codebase Packing | 71465 | `Unlicense` | 33 | 35 | 68 | 29 | — |
| yq | Databases | 16523 | `MIT` | 33 | 35 | 68 | 29 | — |
| OpenTofu | CI/CD | 31392 | `MPL-2.0` | 35 | 31 | 66 | 29 | — |
| Pandoc | Databases | 47469 | `GPL-2.0` | 35 | 31 | 66 | 29 | — |
| jc (JSON Convert) | Output Compression | 8728 | `MIT` | 33 | 35 | 68 | 26 | — |
| uv | CI/CD | 94154 | `Apache-2.0` | 35 | 30 | 65 | 29 | — |
| roam-code | Codebase Packing | 519 | `Apache-2.0` | 32 | 35 | 67 | 26 | — |
| Biome | Verification | 26633 | `Apache-2.0` | 35 | 31 | 66 | 27 | — |
| Difftastic | Git | 26438 | `MIT` | 31 | 35 | 66 | 27 | — |
| Semgrep | Verification | 18621 | `LGPL-2.1` | 35 | 31 | 66 | 27 | — |
| Trivy | Verification | 41532 | `Apache-2.0` | 35 | 31 | 66 | 27 | — |
| fd | Codebase Packing | 45703 | `Apache-2.0` | 35 | 30 | 65 | 28 | — |
| rtk (Rust Token Killer) | Output Compression | 91998 | `Apache-2.0` | 35 | 30 | 65 | 28 | — |
| GitHub CLI | Git | 47952 | `MIT` | 29 | 35 | 64 | 29 | — |
| just | CI/CD | 37268 | `CC0-1.0` | 33 | 31 | 64 | 29 | — |
| Leviathan | Databases | 891 | `Apache-2.0` | 34 | 30 | 64 | 29 | — |
| Ruff | Verification | 52375 | `MIT` | 33 | 31 | 64 | 29 | — |
| Fallow | Verification | 5619 | `MIT` | 35 | 31 | 66 | 26 | — |
| agnix | Output Compression | 537 | `Apache-2.0` | 34 | 31 | 65 | 27 | — |
| AOCI Code | Codebase Packing | 3443 | `FSL-1.1-MIT` | 30 | 35 | 65 | 27 | `source-available-FSL-1.1` |
| GitIngest | Codebase Packing | 16468 | `MIT` | 35 | 30 | 65 | 27 | — |
| ast-grep | Codebase Packing | 17314 | `MIT` | 33 | 31 | 64 | 28 | — |
| Hurl | Verification | 19496 | `Apache-2.0` | 33 | 31 | 64 | 28 | — |
| sqlite-utils | Databases | 2296 | `Apache-2.0` | 29 | 35 | 64 | 28 | — |
| syft | Verification | 10161 | `Apache-2.0` | 33 | 31 | 64 | 28 | — |
| xh | Headless Browsers | 8342 | `MIT` | 33 | 31 | 64 | 28 | — |
| Trafilatura | Headless Browsers | 7416 | `Apache-2.0` | 31 | 35 | 66 | 25 | — |
| actionlint | Verification | 4522 | `MIT` | 31 | 31 | 62 | 29 | — |
| ShellCheck | Verification | 40685 | `GPL-3.0` | 31 | 31 | 62 | 29 | — |
| Worktrunk | Git | 13219 | `Apache-2.0` | 31 | 31 | 62 | 29 | — |
| SQLFluff | Verification | 10088 | `MIT` | 33 | 31 | 64 | 26 | — |
| TokenJuice | Output Compression | 561 | `MIT` | 34 | 30 | 64 | 26 | — |
| hyperfine | Verification | 29587 | `Apache-2.0` | 31 | 31 | 62 | 28 | — |
| Gitleaks | Verification | 32292 | `MIT` | 33 | 31 | 64 | 25 | — |
| jscpd | Verification | 6769 | `MIT` | 33 | 31 | 64 | 25 | — |
| llm | Output Compression | 13011 | `Apache-2.0` | 29 | 35 | 64 | 25 | — |
| Repomix | Codebase Packing | 30249 | `MIT` | 33 | 30 | 63 | 26 | — |
| hadolint | Verification | 12633 | `GPL-3.0` | 29 | 31 | 60 | 29 | — |
| OfficeCLI | Databases | 34417 | `Apache-2.0` | 29 | 31 | 60 | 29 | `no-top-level-tests-dir` |
| Pyright | Verification | 15796 | `MIT` | 29 | 31 | 60 | 28 | `no-top-level-tests-dir` |
| ProjectAtlas | Codebase Packing | 518 | `MIT` | 32 | 28 | 60 | 27 | — |
| tflint | Verification | 5878 | `MPL-2.0` | 31 | 31 | 62 | 24 | `no-top-level-tests-dir` |
| code2prompt | Codebase Packing | 7804 | `MIT` | 29 | 30 | 59 | 27 | — |
| promtool | CI/CD | 68621 | `Apache-2.0` | 35 | 23 | 58 | 28 | — |
| zizmor | Verification | 7412 | `MIT` | 27 | 31 | 58 | 27 | `no-top-level-tests-dir` |
| kubeconform | CI/CD | 3301 | `Apache-2.0` | 25 | 31 | 56 | 29 | `no-top-level-tests-dir` |
| Ratchet | Output Compression | 620 | `MIT` | 34 | 23 | 57 | 27 | — |
| gron | Databases | 14552 | `MIT` | 20 | 35 | 55 | 29 | `stale:580d, no-top-level-tests-dir` |
| Typst | Headless 3D | 58206 | `Apache-2.0` | 31 | 23 | 54 | 29 | — |
| skills (Vercel Labs) | Output Compression | 45960 | `MIT` | 29 | 30 | 59 | 23 | — |
| Jujutsu (jj) | Git | 33075 | `Apache-2.0` | 33 | 20 | 53 | 28 | — |
| D2 | Headless 3D | 26336 | `MPL-2.0` | 29 | 23 | 52 | 29 | — |
| act | CI/CD | 73083 | `MIT` | 33 | 20 | 53 | 26 | — |
| sd | Codebase Packing | 7564 | `MIT` | 23 | 23 | 46 | 29 | `no-top-level-tests-dir` |
| CLI Printing Press | Output Compression | 5173 | `MIT` | 35 | 35 | 70 | untested | — |
| Graphify | Codebase Packing | 167544 | `Apache-2.0` | 35 | 35 | 70 | untested | — |
| ripwire | Codebase Packing | 2663 | `Apache-2.0` | 35 | 35 | 70 | untested | — |
| KITE | Output Compression | 367 | `Apache-2.0` | 34 | 35 | 69 | untested | — |
| CocoIndex Code | Codebase Packing | 3030 | `Apache-2.0` | 33 | 35 | 68 | untested | — |
| LogCLI (Loki) | CI/CD | 29696 | `AGPL-3.0` | 33 | 35 | 68 | untested | — |
| Stern | CI/CD | 4950 | `Apache-2.0` | 33 | 35 | 68 | untested | — |
| Keenable CLI | Headless Browsers | 15 | `MIT` | 32 | 35 | 67 | untested | — |
| agent-desktop | Headless Browsers | 29794 | `Apache-2.0` | 35 | 31 | 66 | untested | — |
| Agent-Reach | Headless Browsers | 131748 | `MIT` | 35 | 31 | 66 | untested | — |
| MCPorter | Output Compression | 5199 | `MIT` | 31 | 35 | 66 | untested | — |
| OpenCLI | Headless Browsers | 33999 | `Apache-2.0` | 35 | 31 | 66 | untested | — |
| Promptfoo | Verification | 29095 | `MIT` | 35 | 31 | 66 | untested | — |
| SkillSpector | Verification | 31373 | `Apache-2.0` | 35 | 31 | 66 | untested | — |
| Helm | CI/CD | 30832 | `Apache-2.0` | 33 | 31 | 64 | untested | — |
| Obscura | Headless Browsers | 47268 | `Apache-2.0` | 33 | 31 | 64 | untested | — |
| Supabase CLI | Databases | 2490 | `MIT` | 33 | 31 | 64 | untested | — |
| TabRetake | Headless 3D | 195 | `MIT` | 33 | 31 | 64 | untested | — |
| Firecrawl CLI | Headless Browsers | 730 | `ISC` | 28 | 35 | 63 | untested | `pkg-json-only-no-LICENSE-file` |
| OpenWiki | Codebase Packing | 18517 | `MIT` | 33 | 30 | 63 | untested | — |
| agent-browser | Headless Browsers | 57158 | `Apache-2.0` | 31 | 31 | 62 | untested | — |
| BrowserSkill | Headless Browsers | 11299 | `MIT` | 31 | 31 | 62 | untested | — |
| fast-anything | Verification | 8757 | `Apache-2.0` | 31 | 31 | 62 | untested | — |
| flyctl | CI/CD | 1736 | `Apache-2.0` | 31 | 31 | 62 | untested | — |
| x-cmd | Output Compression | 4787 | `Apache-2.0` | 27 | 35 | 62 | untested | `no-top-level-tests-dir` |
| Cloudflare Wrangler | CI/CD | 4875 | `Apache-2.0` | 33 | 28 | 61 | untested | — |
| Dagger | CI/CD | 16891 | `Apache-2.0` | 33 | 28 | 61 | untested | — |
| llms.txt Specification | Specifications & Agent-First CLI Design Guides | 2761 | `Apache-2.0` | 31 | 30 | 61 | untested | `spec-guide` |
| OrkasVideoStudio | Headless 3D | 908 | `MIT` | 30 | 31 | 61 | untested | — |
| Railway CLI | CI/CD | 641 | `MIT` | 30 | 31 | 61 | untested | — |
| Atlas | Databases | 8889 | `Apache-2.0` | 29 | 31 | 60 | untested | — |
| Google Workspace CLI | Databases | 32987 | `Apache-2.0` | 29 | 31 | 60 | untested | `no-top-level-tests-dir` |
| Sculta | Headless 3D | 43069 | `MIT` | 33 | 27 | 60 | untested | — |
| Vercel CLI | CI/CD | 16835 | `Apache-2.0` | 29 | 31 | 60 | untested | — |
| Lightpanda | Headless Browsers | 44145 | `AGPL-3.0` | 33 | 26 | 59 | untested | — |
| Tokei | Codebase Packing | 15279 | `Apache-2.0 OR MIT` | 31 | 28 | 59 | untested | — |
| JOps for Jenkins | CI/CD | 6 | `Apache-2.0` | 27 | 31 | 58 | untested | — |
| Multiplane | Headless 3D | 177 | `Apache-2.0` | 27 | 31 | 58 | untested | — |
| Neon CLI | Databases | 123 | `Apache-2.0` | 27 | 31 | 58 | untested | — |
| shot-scraper | Headless Browsers | 2650 | `Apache-2.0` | 29 | 28 | 57 | untested | — |
| browser-control | Headless Browsers | 3169 | `MIT` | 29 | 27 | 56 | untested | — |
| Context Mode | Output Compression | 45460 | `ELv2` | 26 | 30 | 56 | untested | `source-available-ELv2` |
| OpenSERP | Headless Browsers | 1721 | `MIT` | 29 | 27 | 56 | untested | — |
| XcodeGen | CI/CD | 9073 | `MIT` | 33 | 23 | 56 | untested | — |
| Moli | Headless Browsers | 25762 | `Apache-2.0` | 29 | 26 | 55 | untested | — |
| Revyl CLI | CI/CD | 527 | `MIT` | 28 | 27 | 55 | untested | — |
| mermaid-cli | Headless 3D | 5241 | `MIT` | 31 | 23 | 54 | untested | — |
| Maestro | Verification | 16918 | `Apache-2.0` | 33 | 20 | 53 | untested | — |
| wtp (Worktree Plus) | Git | 641 | `MIT` | 30 | 23 | 53 | untested | — |
| Bonedry | Headless 3D | 279 | `MIT` | 28 | 23 | 51 | untested | — |
| AGENTS.md Specification | Specifications & Agent-First CLI Design Guides | 26310 | `MIT` | 19 | 30 | 49 | untested | `no-top-level-tests-dir, no-.github, spec-guide` |
| otel-cli | CI/CD | 727 | `Apache-2.0` | 26 | 23 | 49 | untested | `no-top-level-tests-dir` |
| Baku | Headless 3D | 1832 | `GPL-3.0` | 31 | 16 | 47 | untested | — |
| Command Line Interface Guidelines (clig.dev) | Specifications & Agent-First CLI Design Guides | 3957 | `CC-BY-SA-4.0` | 17 | 30 | 47 | untested | `no-top-level-tests-dir, no-.github, spec-guide` |
| GitLab CLI | Git | - | `-` | N/A | 31 | 31 | untested | `no-github-repo` |
| Zipline CLI | CI/CD | - | `-` | N/A | 31 | 31 | untested | `no-github-repo` |
| Agent Skills Specification (SKILL.md) | Specifications & Agent-First CLI Design Guides | - | `-` | N/A | 30 | 30 | untested | `no-github-repo, spec-guide` |

## Removed / Pruned Entries Log

Quality over volume: entries removed after objective review remain logged here transparently.

| Removed Entry | Date | Reason |
| :--- | :--- | :--- |
| ~~Agentkit~~ | `2027-01-01` | ★0, 0 forks; proprietary customer-support chatbot workspace CLI requiring SaaS auth, off-scope for coding-agent inner loops. |
| ~~Mergestorm CLI~~ | `2027-01-01` | ★2, 0 forks, no .github CI; paid-credit hosted AI review SaaS wrapper (1 credit / $0.04). Eligible for re-nomination once mature or self-hostable. |
| ~~ProfileCraft~~ | `2026-12-28` | Removed per maintainer scope cleanup (GitHub profile card generator, not a coding-agent inner-loop CLI). |
