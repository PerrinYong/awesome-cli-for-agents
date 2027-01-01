# Catalog Quality Evaluations

Generated on `2027-01-01` using [`RUBRIC.md`](RUBRIC.md) and `scripts/score_catalog.py`.

- **Entries audited**: 126
- **Hands-on local trials recorded (`C`)**: 83 *(untested tools are marked `untested`, never guessed)*
- **Watchlist / Probation entries flagged**: 4

## Hands-On Evaluated Tools (Dimensions A + B + C / 100)

| Tool | Stars | License | A: Code (35) | B: Ergonomics (35) | C: Trial (30) | Total | Trial Summary |
| :--- | ---: | :--- | ---: | ---: | ---: | ---: | :--- |
| **CLI Printing Press** | 5176 | `MIT` | 35 | 35 | 29 | **99** | Exit 0 in 66 ms (--dry-run JSON: 206 B/71 tok); full generate emitted a 191-file Go CLI + SKILL.md in 2.7 s (59 tok JSON stdout) and warned on cursorless pagination. |
| **code-review-graph** | 33352 | `MIT` | 35 | 35 | 29 | **99** | Exit 0/0 in 1.3 s building schema v15 graph + FTS index (4 nodes, 4 edges). Crisp status output: 133 B/55 tok. |
| **ripwire** | 2666 | `Apache-2.0` | 35 | 35 | 29 | **99** | Exit 0 in 32 ms. --json callers: 338 B/120 tok vs XML 1,017 B/306 tok (-60.8% tok). Caveat: bare --help dumps 24,015 B/5,794 tok; query --help=--FLAG instead. |
| **Graphify** | 167796 | `Apache-2.0` | 35 | 35 | 28 | **98** | Exit 0/0 offline (no LLM key): update built 5-node/6-edge code+Markdown graph; explain returned 309 B/101 tok neighbors in 592 ms (0 B stderr). Note: PyPI pkg is graphifyy. |
| **qsv** | 3941 | `MIT` | 35 | 35 | 28 | **98** | Exit 0/0 in 167 ms. Clean CSV stats (1,156 B/484 tok) and JSON Schema inference (1,349 B/403 tok) with zero extra noise. |
| **KITE** | 372 | `Apache-2.0` | 34 | 35 | 29 | **98** | Exit 0/0/0 across remember (11 tok), recall (41 tok), and receipts (table 184 B/71 tok vs --json 472 B/165 tok JSONL with policy rules, 0 B stderr). PyPI pkg is memoket-kite. |
| **jq** | 36607 | `MIT` | 33 | 35 | 30 | **98** | Exit 0 in 82 ms. Projected 71,827 B/17,619 tok catalog.json down to 216 B/53 tok (-99.7% tok) with exact field preservation. |
| **DuckDB CLI** | 44750 | `MIT` | 33 | 35 | 29 | **97** | Exit 0 in 159 ms. -json: 136 B/59 tok vs ASCII table 477 B/124 tok (-52.4% tok). Caveat: SUM(stars) HUGEINT serializes as a JSON string. |
| **Miller (mlr)** | 10083 | `BSD-2-Clause` | 33 | 35 | 29 | **97** | Exit 0 in 81 ms. Filtered CSV to typed JSON (115 B/51 tok; numeric fields stay integers, not strings) with zero noise. |
| **ripgrep** | 71497 | `Unlicense` | 33 | 35 | 29 | **97** | Exit 0 in 127 ms. Bounded text: 966 B/279 tok vs --json: 3,233 B/950 tok (3.4x bloat). Prefer plain bounded text unless parsing events. |
| **Tempo CLI** | 5644 | `AGPL-3.0` | 33 | 35 | 29 | **97** | Exit 0 in 226 ms against local Tempo server, matching only the injected error trace (694 B/203 tok JSON, 0 B stderr) and omitting control OK trace; bad TraceQL exits 1. |
| **typos** | 4266 | `Apache-2.0` | 33 | 35 | 29 | **97** | Exit 2 in 24 ms catching 3 typos (clean file exits 0 with 0 B stdout). --format json NDJSON: 330 B/102 tok (-23.3% smaller than default text 480 B/133 tok); --diff: 290 B/78 tok. |
| **yq** | 16524 | `MIT` | 33 | 35 | 29 | **97** | Exit 0 in 119 ms. Clean JSON slice (123 B/46 tok) and exact scalar extraction ('echo $FOO', 5 tok) with zero extra noise. |
| **cargo-nextest** | 3494 | `Apache-2.0` | 33 | 35 | 28 | **96** | Exit 100 in 245 ms on 1/3 failing Rust test (--status-level fail: 1,032 B/311 tok stderr). Caveat: --message-format libtest-json (992 B/300 tok NDJSON) needs NEXTEST_EXPERIMENTAL_LIBTEST_JSON=1. |
| **Dolt** | 25256 | `Apache-2.0` | 31 | 35 | 29 | **95** | Exit 0 in 109 ms (bad SQL exits 1 in 76 ms). -r json: 130 B/63 tok vs ASCII table 277 B/80 tok (-21.3% tok). Verified table isolation across review vs main branches. |
| **OpenTofu** | 31393 | `MPL-2.0` | 35 | 31 | 29 | **95** | Exit 1 in 177 ms catching HCL syntax error offline (no cloud creds needed). Clean structured diagnostics: 733 B/207 tok. |
| **Pandoc** | 47467 | `GPL-2.0` | 35 | 31 | 29 | **95** | Exit 0/0 in 328 ms. HTML->GFM Markdown: 45 B/15 tok vs JSON AST: 370 B/138 tok (9.2x larger; prefer -t gfm for reading). |
| **jc (JSON Convert)** | 8729 | `MIT` | 33 | 35 | 26 | **94** | Exit 0; accurate typed numeric JSON (2/2 rows). Adds +25% tokens on tiny 2-row table (246 B/79 tok vs 166 B/63 tok raw), worth it for parsing safety. |
| **MCPorter** | 5199 | `MIT` | 31 | 35 | 28 | **94** | Exit 0; --brief (762 B/190 tok) is 13.9x smaller than --json (11,794 B/2,641 tok, -92.8% tok). Minor caveat: Node 24 emits ExperimentalWarning: SQLite on stderr (170 B). |
| **uv** | 94162 | `Apache-2.0` | 35 | 30 | 29 | **94** | Exit 0/0 in 355 ms. Fast isolated Python execution with clean stdout and predictable non-interactive behavior. |
| **Trafilatura** | 7421 | `Apache-2.0` | 33 | 35 | 25 | **93** | Exit 0; valid JSON (137 B/32 tok, -50% vs raw HTML 236 B/64 tok). Caveat: tiny <nav> snippet kept nav text inside extracted body. |
| **roam-code** | 519 | `Apache-2.0` | 32 | 35 | 26 | **93** | Exit 0/0 in 516 ms with fresh index metadata. Caveat: verbose JSON (4,966 B/1,537 tok even on 2 tiny Python files). |
| **Biome** | 26642 | `Apache-2.0` | 35 | 31 | 27 | **93** | Exit 1 on lint error with valid structured JSON stdout (524 B/156 tok) and separate stderr diagnostics. |
| **Difftastic** | 26440 | `MIT` | 31 | 35 | 27 | **93** | Exit 0 in 350 ms. Inline text: 180 B/67 tok vs JSON: 706 B/215 tok (3.2x bloat). Caveat: JSON output requires DFT_UNSTABLE=yes. |
| **Promptfoo** | 29113 | `MIT` | 35 | 31 | 27 | **93** | Exit 100 in 4.2 s on 1/2 failing echo-provider assertion. Caveats: stdout table (2,657 B/491 tok) keeps ANSI codes under NO_COLOR=1; out.json is 10,869 B/2,880 tok (5.9x). |
| **Semgrep** | 18628 | `LGPL-2.1` | 35 | 31 | 27 | **93** | Exit 0 in 2.7 s catching 1 real bug (1,822 B/584 tok JSON). Caveat: pass --error so CI/agents get non-zero exit on findings. |
| **SkillSpector** | 31445 | `Apache-2.0` | 35 | 31 | 27 | **93** | Caught SSH key & curl exfiltration offline in 2.6 s. Caveats: exits 0 on HIGH findings unless --fail-on-findings; --format json is 15,543 B/4,172 tok vs 806-tok text (5.2x). |
| **Trivy** | 41539 | `Apache-2.0` | 35 | 31 | 27 | **93** | Exit 0 in 8.4 s catching 4 misconfigs (5,586 B/1,439 tok JSON). Caveat: pass --exit-code 1 if CI should fail on findings. |
| **fd** | 45710 | `Apache-2.0` | 35 | 30 | 28 | **93** | Exit 0 in 155 ms. Exact path listing (4 .py files, 674 B/205 tok; 7 root .md files) with zero banner or color noise. |
| **rtk (Rust Token Killer)** | 92052 | `Apache-2.0` | 35 | 30 | 28 | **93** | Exit 0 in 508 ms. Compact output: 49 B/12 tok vs git status 100 B/23 tok (-47.8% tok). Caveat: prints 'No hook installed' nag on stderr. |
| **GitHub CLI** | 47966 | `MIT` | 29 | 35 | 29 | **93** | Exit 0/0/0. Default TSV: 605 B/244 tok; 6-field JSON: 1,453 B/487 tok (2x bloat); --jq projected lines: 238 B/82 tok (-66.4% vs TSV, -83.2% vs JSON). |
| **Helm** | 30833 | `Apache-2.0` | 33 | 31 | 29 | **93** | Offline chart verification without cluster: lint exits 0 on valid chart (94 B/31 tok) and 1 on broken Chart.yaml in 102 ms (368 B/100 tok); template renders manifest YAML (2,519 B/684 tok). |
| **just** | 37269 | `CC0-1.0` | 33 | 31 | 29 | **93** | Exit 0/0 in 213 ms. --list: 61 B/16 tok vs --dump-format json: 1,199 B/313 tok (19.6x smaller for discovery). |
| **Leviathan** | 891 | `Apache-2.0` | 34 | 30 | 29 | **93** | Exit 0/0 in 38 ms. Ranked citation output (180 B/61 tok) with built-in 'next:' follow-up hint. Note: v0.3.0 rejects -g flag. |
| **Ruff** | 52403 | `MIT` | 33 | 31 | 29 | **93** | Exit 1/1 on 3 findings. Text: 655 B/249 tok; raw JSON: 1,900 B/604 tok; 3-field projected JSON: 180 B/57 tok (-77.1% vs text, -90.6% vs raw JSON). |
| **Fallow** | 5620 | `MIT` | 35 | 31 | 26 | **92** | Exit 0 in 290 ms with versioned JSON schema and gate_outcomes. Caveat: verbose (7,283 B/1,967 tok even on 2 tiny files); filter before context. |
| **agnix** | 540 | `Apache-2.0` | 34 | 31 | 27 | **92** | Exit 1; dogfooding caught real SKILL.md parent-dir name mismatch in this repo (2,753 B/777 tok readable diagnostics). |
| **AOCI Code** | 3444 | `FSL-1.1-MIT` | 30 | 35 | 27 | **92** | Exit 3 in 122 ms on uninitialized repo with clean versioned JSON error contract (250 B/68 tok, error_code='config'). |
| **GitIngest** | 16470 | `MIT` | 35 | 30 | 27 | **92** | Exit 0; clean 2-file digest (395 B/68 tok), matching its own 'Estimated tokens: 68' count. Minor caveat: INFO/JSON logs emitted on stderr. |
| **ast-grep** | 17336 | `MIT` | 33 | 31 | 28 | **92** | Exit 0, 2/2 exact AST matches. Raw --json: 2,267 B/713 tok; projected {line,text}: 67 B/28 tok (-96.1% tok). Note: npx needs --package. |
| **Hurl** | 19497 | `Apache-2.0` | 33 | 31 | 28 | **92** | Exit 0/0 in 155 ms against local HTTP server (4/4 assertions pass). --json dumps full headers (1,065 B/360 tok); plain --test is a 1-line summary. |
| **lnav** | 10874 | `BSD-2-Clause` | 29 | 35 | 28 | **92** | Exit 0 in 615 ms grouping 60-line noisy log (3,892 B/1,368 tok) down to 2 JSON error rows (193 B/54 tok, -96.1% tok). Windows caveat: CRLF logs keep trailing \r in log_body. |
| **sqlite-utils** | 2296 | `Apache-2.0` | 29 | 35 | 28 | **92** | Exit 0/0/0 across JSONL ingest, schema count, and SQL query. Clean minimal JSON output (102 B/40 tok for 3 rows). |
| **syft** | 10160 | `Apache-2.0` | 33 | 31 | 28 | **92** | Exit 0 in 2.4 s emitting valid CycloneDX JSON SBOM (474 B/170 tok) with 0 B stderr noise. |
| **xh** | 8343 | `MIT` | 33 | 31 | 28 | **92** | Exit 0 (200) / Exit 4 (404) in 178 ms, 24 B/11 tok. Gotcha: pass --ignore-stdin to avoid hanging on unclosed subprocess stdin. |
| **TabRetake** | 195 | `MIT` | 33 | 31 | 27 | **91** | Offline JSON validation exits 0 on valid walkthrough (75 B/25 tok) and 1 on bad schema (401 B/96 tok with JSON Pointer paths, 0 B stderr). Caveats: scoped npm pkg @gnawbit/tabretake; validate --help exits 1. |
| **actionlint** | 4523 | `MIT` | 31 | 31 | 29 | **91** | Exit 1 in 226 ms catching real invalid checkout input. Text: 530 B/158 tok vs JSON: 646 B/175 tok (+10.8% tok, unusually compact JSON). |
| **lychee** | 4259 | `Apache-2.0` | 31 | 31 | 29 | **91** | Exit 2 in 18 ms catching missing file + broken #anchor offline (clean file exits 0 in 17 ms, 0 B stderr). Compact text: 421 B/139 tok vs --format json: 1,310 B/402 tok (2.9x). |
| **ShellCheck** | 40692 | `GPL-3.0` | 31 | 31 | 29 | **91** | Exit 1 on 8 findings. Raw -f json: 2,388 B/760 tok (~1.9x gcc 1,142 B/399 tok); projected {l,c,m}: 634 B/203 tok (-73.3% vs json, -49.1% vs gcc). |
| **Worktrunk** | 13229 | `Apache-2.0` | 31 | 31 | 29 | **91** | Exit 0/0 in 550 ms. Schema-v2 JSON: 1,116 B/350 tok vs plain wt list: 183 B/46 tok (7.6x smaller for quick checks). |
| **SQLFluff** | 10088 | `MIT` | 33 | 31 | 26 | **90** | Exit 1 in 14.4 s (cold install) catching SQL lint bugs. Caveat: verbose JSON (4,973 B/2,095 tok for 1 line); project fields first. |
| **TokenJuice** | 561 | `MIT` | 34 | 30 | 26 | **90** | Exit 0 in 6.5 s compacting git status (204 B/52 tok -> 169 B/41 tok, -21.2%). Minor caveat: keeps git hint line + compaction footer. |
| **hyperfine** | 29588 | `Apache-2.0` | 31 | 31 | 28 | **90** | Exit 0 in 224 ms. Stdout summary: 175 B/59 tok; --export-json: 2,696 B/791 tok (13.4x bloat due to raw run arrays; summarize before context). |
| **shfmt** | 9311 | `BSD-3-Clause` | 31 | 31 | 28 | **90** | Exit 1 on unformatted script (15 ms, 205 B/82 tok diff), exit 0 on clean LF script (0 B); -f finds shebang files (7 tok). Caveats: -tojson reads stdin only (875 tok for 18 B) and -d flags CRLF. |
| **psqldef** | 3208 | `MIT AND Apache-2.0` | 31 | 30 | 29 | **90** | Offline Postgres DDL diff in 17 ms: exit 0 identical (26 B/5 tok), exit 2 planned ADD (74 B/21 tok) or safe Skipped DROP (70 B/18 tok), exit 1 syntax error. |
| **Gitleaks** | 32300 | `MIT` | 33 | 31 | 25 | **89** | Exit 0 in 389 ms (10.6 ms scan). Note: AWS doc example key was allowlisted (0 findings); ANSI colors still emitted on stderr. |
| **jscpd** | 6771 | `MIT` | 33 | 31 | 25 | **89** | Exit 0; compact stdout summary (146 B/40 tok) finding 1 real clone. Caveat: writes report/ dir into cwd unless --output specifies tmp. |
| **llm** | 13011 | `Apache-2.0` | 29 | 35 | 25 | **89** | Exit 0; clean plain-text list (1,056 B/441 tok). Read-only subcommand only (no API completion tested); heavy 30-pkg cold install via uvx. |
| **Repomix** | 30261 | `MIT` | 33 | 30 | 26 | **89** | Exit 0; clean XML pack (7,238 B/1,644 tok) with built-in secret scan. Minor caveat: ANSI colors & web promo footer on stdout. |
| **fast-anything** | 8789 | `Apache-2.0` | 31 | 31 | 27 | **89** | Exit 0 in 1.6 s checking 20 runtimes/compilers with 0 B stderr. Text doctor: 1,510 B/464 tok vs --json: 3,348 B/1,055 tok (2.3x). Note: npm pkg is @el4cteo/fast-anything. |
| **grpcurl** | 12914 | `MIT` | 29 | 31 | 29 | **89** | Verified live local gRPC reflection (list: 23 tok; Check: 26 ms, 26 B/10 tok JSON; NotFound exits 69, 14 tok stderr) plus offline -proto -msg-template describe (27 ms, 179 B/50 tok). |
| **hadolint** | 12634 | `GPL-3.0` | 29 | 31 | 29 | **89** | Exit 1 in 303 ms catching 4 Dockerfile bugs. -f json: 918 B/278 tok vs text 697 B/245 tok (+13.5% tok, unusually compact JSON). |
| **OfficeCLI** | 34429 | `Apache-2.0` | 29 | 31 | 29 | **89** | Exit 0/0/0 in 2.1 s creating, editing, and querying a real .xlsx cell as clean JSON (306 B/92 tok, 0 B stderr). |
| **Sculta** | 43392 | `MIT` | 33 | 27 | 29 | **89** | Exit 0 in 137 ms (1.45 ms kernel) compiling parametric bracket + 2 bores to watertight 10.9 KB GLB (879 B/358 tok JSON invariants, 0 B stderr); bad primitive exits 1 in 12 ms with JSON error. |
| **code2prompt** | 7805 | `MIT` | 31 | 30 | 27 | **88** | Exit 0 in 547 ms (200 B/69 tok pack + stderr token-share bar chart). Caveat: v5 removed --tokens in favor of --token-map. |
| **Pyright** | 15797 | `MIT` | 29 | 31 | 28 | **88** | Exit 1 catching real Python type error (int + str) with compact JSON diagnostics (806 B/209 tok). Cold uvx install ~17.8 s. |
| **dyff** | 1929 | `MIT` | 29 | 30 | 29 | **88** | Exit 1 in 140-240 ms reporting 2 real YAML value edits (141 B/54 tok; -o brief: 59 B/10 tok) while ignoring key reordering; identical files exit 0 (1 tok, 0 B stderr). No -o json. |
| **ProjectAtlas** | 518 | `MIT` | 32 | 28 | 27 | **87** | Exit 0/0 in 449 ms with 0 B stderr. Caveat: verbose repo map (2,018 B/939 tok even on 2 files); Windows exe is projectatlas.exe. |
| **Bonedry** | 284 | `MIT` | 28 | 31 | 28 | **87** | Exit 0 in 65 ms compiling 2-link hinge rig + 31-frame animation to 7.8 KB GLB with crisp JSON summary (195 B/84 tok, 0 B stderr); invalid op exits 1 in 12 ms (13 tok). Minor: --help exits 1. |
| **tflint** | 5878 | `MPL-2.0` | 31 | 31 | 24 | **86** | Exit 1 in 89 ms emitting valid JSON error (283 B/82 tok). Real Windows caveat: cross-drive --chdir fails (use cwd instead). |
| **promtool** | 68627 | `Apache-2.0` | 35 | 23 | 28 | **86** | Exit 0 (valid) / Exit 1 (bad PromQL) in 137 ms with concise 97-tok line/col error. Note: no --json flag on check rules. |
| **zizmor** | 7412 | `MIT` | 27 | 31 | 27 | **85** | Exit 14 in 557 ms catching 4 real Actions security issues (pull_request_target, write-all, injection). Caveat: verbose JSON (10,961 B/2,554 tok). |
| **kubeconform** | 3302 | `Apache-2.0` | 25 | 31 | 29 | **85** | Exit 1 in 756 ms catching invalid replicas string offline (no cluster needed). Compact JSON diagnostics: 665 B/175 tok. |
| **Ratchet** | 620 | `MIT` | 34 | 23 | 27 | **84** | Exit 0 in 297 ms on this repo with terse stdout (65 B/18 tok: '0 rules, 0 examples run, 0 stale references.'). |
| **Jujutsu (jj)** | 33078 | `Apache-2.0` | 33 | 23 | 28 | **84** | Exit 0/0 in 148 ms. Compact status (48 tok) and undo-ready op log (85 tok) with zero pager hangs. |
| **gron** | 14552 | `MIT` | 20 | 35 | 29 | **84** | Exit 0 in 248 ms. Flattened nested JSON into 219 B/62 tok grep-able lines and cleanly reconstructed minimal valid JSON via --ungron. |
| **Typst** | 58210 | `Apache-2.0` | 31 | 23 | 29 | **83** | Exit 0 in 1,387 ms; produced valid 9,180 B PDF with 0 B stdout and 0 B stderr (clean silent-success ergonomics). |
| **skills (Vercel Labs)** | 46018 | `MIT` | 29 | 30 | 23 | **82** | Exit 0 on --help only (no install tested). Caveat: verbose top-level help (8,564 B/1,849 tok) dumps full usage into context. |
| **act** | 73084 | `MIT` | 33 | 23 | 26 | **82** | Exit 0 in 922 ms listing this repo's workflows (980 B/161 tok). Dry listing only (no Docker job run); Docker socket log on stderr. |
| **D2** | 26335 | `MPL-2.0` | 29 | 23 | 29 | **81** | Exit 0/0 in 129 ms validating syntax and rendering a 6,560 B SVG cleanly. Note: Windows release ships .msi (msiexec /a extracts cleanly). |
| **wtp (Worktree Plus)** | 641 | `MIT` | 30 | 23 | 27 | **80** | Exit 0/0/0 in 40-187 ms creating .wtp.yml, spinning up isolated worktree, and listing managed branches (164 B/41 tok; wtp cd: 27 tok). Caveats: no --json on list; default post-create hook expects wtp on PATH. |
| **otel-cli** | 727 | `Apache-2.0` | 26 | 23 | 27 | **76** | Exit 0 in 82 ms delivering 329 B OTLP http/protobuf span to local collector (0 B stdout/stderr). Caveats: no version subcommand, and otel-cli status dumps full process env (10,147 B/3,247 tok). |
| **sd** | 7565 | `MIT` | 23 | 23 | 29 | **75** | Exit 0 in 91 ms. Clean non-mutating replacement preview (24 B/12 tok) with standard regex syntax. |

## Watchlist / Scrutinize (Low Score, Low Stars, Missing License, or Hosted Wrapper)

| Tool | Stars | License | A (35) | B (35) | A+B (70) | Flags |
| :--- | ---: | :--- | ---: | ---: | ---: | :--- |
| **sd** | 7565 | `MIT` | 23 | 23 | 46 | `no-top-level-tests-dir` |
| **Baku** | 1855 | `GPL-3.0` | 31 | 16 | 47 | A+B<48 |
| **Command Line Interface Guidelines (clig.dev)** | 3958 | `CC-BY-SA-4.0` | 17 | 30 | 47 | `no-top-level-tests-dir, no-.github, spec-guide` |
| **JOps for Jenkins** | 6 | `Apache-2.0` | 27 | 31 | 58 | `stars:6<10, maintainer's project` |

## Full Catalog Baseline Scores (A + B / 70)

| Tool | Category | Stars | License | A (35) | B (35) | A+B (70) | C (30) | Flags |
| :--- | :--- | ---: | :--- | ---: | ---: | ---: | :--- | :--- |
| CLI Printing Press | Output Compression | 5176 | `MIT` | 35 | 35 | 70 | 29 | — |
| code-review-graph | Codebase Packing | 33352 | `MIT` | 35 | 35 | 70 | 29 | — |
| ripwire | Codebase Packing | 2666 | `Apache-2.0` | 35 | 35 | 70 | 29 | — |
| Graphify | Codebase Packing | 167796 | `Apache-2.0` | 35 | 35 | 70 | 28 | — |
| qsv | Databases | 3941 | `MIT` | 35 | 35 | 70 | 28 | — |
| KITE | Output Compression | 372 | `Apache-2.0` | 34 | 35 | 69 | 29 | — |
| jq | Databases | 36607 | `MIT` | 33 | 35 | 68 | 30 | — |
| DuckDB CLI | Databases | 44750 | `MIT` | 33 | 35 | 68 | 29 | — |
| Miller (mlr) | Databases | 10083 | `BSD-2-Clause` | 33 | 35 | 68 | 29 | — |
| ripgrep | Codebase Packing | 71497 | `Unlicense` | 33 | 35 | 68 | 29 | — |
| Tempo CLI | CI/CD | 5644 | `AGPL-3.0` | 33 | 35 | 68 | 29 | — |
| typos | Verification | 4266 | `Apache-2.0` | 33 | 35 | 68 | 29 | — |
| yq | Databases | 16524 | `MIT` | 33 | 35 | 68 | 29 | — |
| cargo-nextest | Verification | 3494 | `Apache-2.0` | 33 | 35 | 68 | 28 | — |
| Dolt | Databases | 25256 | `Apache-2.0` | 31 | 35 | 66 | 29 | — |
| OpenTofu | CI/CD | 31393 | `MPL-2.0` | 35 | 31 | 66 | 29 | — |
| Pandoc | Databases | 47467 | `GPL-2.0` | 35 | 31 | 66 | 29 | — |
| jc (JSON Convert) | Output Compression | 8729 | `MIT` | 33 | 35 | 68 | 26 | — |
| MCPorter | Output Compression | 5199 | `MIT` | 31 | 35 | 66 | 28 | — |
| uv | CI/CD | 94162 | `Apache-2.0` | 35 | 30 | 65 | 29 | — |
| Trafilatura | Headless Browsers | 7421 | `Apache-2.0` | 33 | 35 | 68 | 25 | — |
| roam-code | Codebase Packing | 519 | `Apache-2.0` | 32 | 35 | 67 | 26 | — |
| Biome | Verification | 26642 | `Apache-2.0` | 35 | 31 | 66 | 27 | — |
| Difftastic | Git | 26440 | `MIT` | 31 | 35 | 66 | 27 | — |
| Promptfoo | Verification | 29113 | `MIT` | 35 | 31 | 66 | 27 | — |
| Semgrep | Verification | 18628 | `LGPL-2.1` | 35 | 31 | 66 | 27 | — |
| SkillSpector | Verification | 31445 | `Apache-2.0` | 35 | 31 | 66 | 27 | — |
| Trivy | Verification | 41539 | `Apache-2.0` | 35 | 31 | 66 | 27 | — |
| fd | Codebase Packing | 45710 | `Apache-2.0` | 35 | 30 | 65 | 28 | — |
| rtk (Rust Token Killer) | Output Compression | 92052 | `Apache-2.0` | 35 | 30 | 65 | 28 | — |
| GitHub CLI | Git | 47966 | `MIT` | 29 | 35 | 64 | 29 | — |
| Helm | CI/CD | 30833 | `Apache-2.0` | 33 | 31 | 64 | 29 | — |
| just | CI/CD | 37269 | `CC0-1.0` | 33 | 31 | 64 | 29 | — |
| Leviathan | Databases | 891 | `Apache-2.0` | 34 | 30 | 64 | 29 | — |
| Ruff | Verification | 52403 | `MIT` | 33 | 31 | 64 | 29 | — |
| Fallow | Verification | 5620 | `MIT` | 35 | 31 | 66 | 26 | — |
| agnix | Output Compression | 540 | `Apache-2.0` | 34 | 31 | 65 | 27 | — |
| AOCI Code | Codebase Packing | 3444 | `FSL-1.1-MIT` | 30 | 35 | 65 | 27 | `source-available-FSL-1.1` |
| GitIngest | Codebase Packing | 16470 | `MIT` | 35 | 30 | 65 | 27 | — |
| ast-grep | Codebase Packing | 17336 | `MIT` | 33 | 31 | 64 | 28 | — |
| Hurl | Verification | 19497 | `Apache-2.0` | 33 | 31 | 64 | 28 | — |
| lnav | CI/CD | 10874 | `BSD-2-Clause` | 29 | 35 | 64 | 28 | — |
| sqlite-utils | Databases | 2296 | `Apache-2.0` | 29 | 35 | 64 | 28 | — |
| syft | Verification | 10160 | `Apache-2.0` | 33 | 31 | 64 | 28 | — |
| xh | Headless Browsers | 8343 | `MIT` | 33 | 31 | 64 | 28 | — |
| TabRetake | Headless 3D | 195 | `MIT` | 33 | 31 | 64 | 27 | — |
| actionlint | Verification | 4523 | `MIT` | 31 | 31 | 62 | 29 | — |
| lychee | Verification | 4259 | `Apache-2.0` | 31 | 31 | 62 | 29 | — |
| ShellCheck | Verification | 40692 | `GPL-3.0` | 31 | 31 | 62 | 29 | — |
| Worktrunk | Git | 13229 | `Apache-2.0` | 31 | 31 | 62 | 29 | — |
| SQLFluff | Verification | 10088 | `MIT` | 33 | 31 | 64 | 26 | — |
| TokenJuice | Output Compression | 561 | `MIT` | 34 | 30 | 64 | 26 | — |
| hyperfine | Verification | 29588 | `Apache-2.0` | 31 | 31 | 62 | 28 | — |
| shfmt | Verification | 9311 | `BSD-3-Clause` | 31 | 31 | 62 | 28 | — |
| psqldef | Databases | 3208 | `MIT AND Apache-2.0` | 31 | 30 | 61 | 29 | — |
| Gitleaks | Verification | 32300 | `MIT` | 33 | 31 | 64 | 25 | — |
| jscpd | Verification | 6771 | `MIT` | 33 | 31 | 64 | 25 | — |
| llm | Output Compression | 13011 | `Apache-2.0` | 29 | 35 | 64 | 25 | — |
| Repomix | Codebase Packing | 30261 | `MIT` | 33 | 30 | 63 | 26 | — |
| fast-anything | Verification | 8789 | `Apache-2.0` | 31 | 31 | 62 | 27 | — |
| grpcurl | Headless Browsers | 12914 | `MIT` | 29 | 31 | 60 | 29 | — |
| hadolint | Verification | 12634 | `GPL-3.0` | 29 | 31 | 60 | 29 | — |
| OfficeCLI | Databases | 34429 | `Apache-2.0` | 29 | 31 | 60 | 29 | `no-top-level-tests-dir` |
| Sculta | Headless 3D | 43392 | `MIT` | 33 | 27 | 60 | 29 | — |
| code2prompt | Codebase Packing | 7805 | `MIT` | 31 | 30 | 61 | 27 | — |
| Pyright | Verification | 15797 | `MIT` | 29 | 31 | 60 | 28 | `no-top-level-tests-dir` |
| dyff | Git | 1929 | `MIT` | 29 | 30 | 59 | 29 | — |
| ProjectAtlas | Codebase Packing | 518 | `MIT` | 32 | 28 | 60 | 27 | — |
| Bonedry | Headless 3D | 284 | `MIT` | 28 | 31 | 59 | 28 | — |
| tflint | Verification | 5878 | `MPL-2.0` | 31 | 31 | 62 | 24 | `no-top-level-tests-dir` |
| promtool | CI/CD | 68627 | `Apache-2.0` | 35 | 23 | 58 | 28 | — |
| zizmor | Verification | 7412 | `MIT` | 27 | 31 | 58 | 27 | `no-top-level-tests-dir` |
| kubeconform | CI/CD | 3302 | `Apache-2.0` | 25 | 31 | 56 | 29 | `no-top-level-tests-dir` |
| Ratchet | Output Compression | 620 | `MIT` | 34 | 23 | 57 | 27 | — |
| Jujutsu (jj) | Git | 33078 | `Apache-2.0` | 33 | 23 | 56 | 28 | — |
| gron | Databases | 14552 | `MIT` | 20 | 35 | 55 | 29 | `stale:580d, no-top-level-tests-dir` |
| Typst | Headless 3D | 58210 | `Apache-2.0` | 31 | 23 | 54 | 29 | — |
| skills (Vercel Labs) | Output Compression | 46018 | `MIT` | 29 | 30 | 59 | 23 | — |
| act | CI/CD | 73084 | `MIT` | 33 | 23 | 56 | 26 | — |
| D2 | Headless 3D | 26335 | `MPL-2.0` | 29 | 23 | 52 | 29 | — |
| wtp (Worktree Plus) | Git | 641 | `MIT` | 30 | 23 | 53 | 27 | — |
| otel-cli | CI/CD | 727 | `Apache-2.0` | 26 | 23 | 49 | 27 | `no-top-level-tests-dir` |
| sd | Codebase Packing | 7565 | `MIT` | 23 | 23 | 46 | 29 | `no-top-level-tests-dir` |
| CocoIndex Code | Codebase Packing | 3031 | `Apache-2.0` | 33 | 35 | 68 | untested | — |
| LogCLI (Loki) | CI/CD | 29694 | `AGPL-3.0` | 33 | 35 | 68 | untested | — |
| Stern | CI/CD | 4950 | `Apache-2.0` | 33 | 35 | 68 | untested | — |
| Keenable CLI | Headless Browsers | 15 | `MIT` | 32 | 35 | 67 | untested | — |
| agent-desktop | Headless Browsers | 29815 | `Apache-2.0` | 35 | 31 | 66 | untested | — |
| Agent-Reach | Headless Browsers | 131980 | `MIT` | 35 | 31 | 66 | untested | — |
| OpenCLI | Headless Browsers | 34010 | `Apache-2.0` | 35 | 31 | 66 | untested | — |
| Obscura | Headless Browsers | 47485 | `Apache-2.0` | 33 | 31 | 64 | untested | — |
| Supabase CLI | Databases | 2490 | `MIT` | 33 | 31 | 64 | untested | — |
| Firecrawl CLI | Headless Browsers | 731 | `ISC` | 28 | 35 | 63 | untested | `pkg-json-only-no-LICENSE-file` |
| OpenWiki | Codebase Packing | 18517 | `MIT` | 33 | 30 | 63 | untested | — |
| agent-browser | Headless Browsers | 57189 | `Apache-2.0` | 31 | 31 | 62 | untested | — |
| BrowserSkill | Headless Browsers | 11321 | `MIT` | 31 | 31 | 62 | untested | — |
| flyctl | CI/CD | 1736 | `Apache-2.0` | 31 | 31 | 62 | untested | — |
| x-cmd | Output Compression | 4787 | `Apache-2.0` | 27 | 35 | 62 | untested | `no-top-level-tests-dir` |
| Cloudflare Wrangler | CI/CD | 4877 | `Apache-2.0` | 33 | 28 | 61 | untested | — |
| Dagger | CI/CD | 16893 | `Apache-2.0` | 33 | 28 | 61 | untested | — |
| llms.txt Specification | Specifications & Agent-First CLI Design Guides | 2762 | `Apache-2.0` | 31 | 30 | 61 | untested | `spec-guide` |
| OrkasVideoStudio | Headless 3D | 923 | `MIT` | 30 | 31 | 61 | untested | — |
| Railway CLI | CI/CD | 642 | `MIT` | 30 | 31 | 61 | untested | — |
| Atlas | Databases | 8890 | `Apache-2.0` | 29 | 31 | 60 | untested | — |
| Google Workspace CLI | Databases | 32989 | `Apache-2.0` | 29 | 31 | 60 | untested | `no-top-level-tests-dir` |
| Vercel CLI | CI/CD | 16838 | `Apache-2.0` | 29 | 31 | 60 | untested | — |
| Lightpanda | Headless Browsers | 44157 | `AGPL-3.0` | 33 | 26 | 59 | untested | — |
| Tokei | Codebase Packing | 15286 | `Apache-2.0 OR MIT` | 31 | 28 | 59 | untested | — |
| JOps for Jenkins | CI/CD | 6 | `Apache-2.0` | 27 | 31 | 58 | untested | — |
| Multiplane | Headless 3D | 177 | `Apache-2.0` | 27 | 31 | 58 | untested | — |
| Neon CLI | Databases | 123 | `Apache-2.0` | 27 | 31 | 58 | untested | — |
| shot-scraper | Headless Browsers | 2651 | `Apache-2.0` | 29 | 28 | 57 | untested | — |
| browser-control | Headless Browsers | 3169 | `MIT` | 29 | 27 | 56 | untested | — |
| Context Mode | Output Compression | 45513 | `ELv2` | 26 | 30 | 56 | untested | `source-available-ELv2` |
| OpenSERP | Headless Browsers | 1722 | `MIT` | 29 | 27 | 56 | untested | — |
| XcodeGen | CI/CD | 9075 | `MIT` | 33 | 23 | 56 | untested | — |
| Moli | Headless Browsers | 25775 | `Apache-2.0` | 29 | 26 | 55 | untested | — |
| Revyl CLI | CI/CD | 527 | `MIT` | 28 | 27 | 55 | untested | — |
| mermaid-cli | Headless 3D | 5240 | `MIT` | 31 | 23 | 54 | untested | — |
| Maestro | Verification | 16920 | `Apache-2.0` | 33 | 20 | 53 | untested | — |
| AGENTS.md Specification | Specifications & Agent-First CLI Design Guides | 26324 | `MIT` | 19 | 30 | 49 | untested | `no-top-level-tests-dir, no-.github, spec-guide` |
| Baku | Headless 3D | 1855 | `GPL-3.0` | 31 | 16 | 47 | untested | — |
| Command Line Interface Guidelines (clig.dev) | Specifications & Agent-First CLI Design Guides | 3958 | `CC-BY-SA-4.0` | 17 | 30 | 47 | untested | `no-top-level-tests-dir, no-.github, spec-guide` |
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
