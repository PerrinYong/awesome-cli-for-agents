# Catalog Quality Evaluations

Generated on `2027-01-01` using **Rubric v1.3** ([`RUBRIC.md`](RUBRIC.md), [`evaluation/`](evaluation/README.md)) and `scripts/score_catalog.py`.
Machine-readable JSON scorecard: [`data/scorecard.json`](data/scorecard.json).

- **Entries audited**: `128` (`124` executable CLIs + `4` specifications)
- **Hands-on local trials recorded (`C`)**: **`87 / 124` (`70.2%`)** *(untested tools remain `untested`, never guessed)*
- **Recommendation Trust Tiers**: `Tier S (Exemplar >=92)=31`, `Tier A (Verified >=82)=46`, `Tier B (Tested)=10`, `Untested=37`, `Spec=4`
- **Watchlist / Probation entries flagged**: `2`

## Hands-On Evaluated Tools (Dimensions A + B + C / 100)

*`C` subscores (`exec/fid/comp`, `0-10` each): Clean Execution & Exit Codes / Information Fidelity / `o200k_base` Compactness.*

| Tool | Tier | Stars | License | A (35) | B (35) | C (`exec/fid/comp`) | Total | Trial Summary |
| :--- | :--- | ---: | :--- | ---: | ---: | :--- | ---: | :--- |
| **CLI Printing Press** | `Tier S` | 5176 | `MIT` | 35 | 35 | **29** (`10/10/9`) | **99** | Exit 0 in 66 ms (--dry-run JSON: 206 B/71 tok); full generate emitted a 191-file Go CLI + SKILL.md in 2.7 s (59 tok JSON stdout) and warned on cursorless pagination. |
| **ripwire** | `Tier S` | 2666 | `Apache-2.0` | 35 | 35 | **29** (`9/10/10`) | **99** | Exit 0 in 32 ms. --json callers: 338 B/120 tok vs XML 1,017 B/306 tok (-60.8% tok). Caveat: bare --help dumps 24,015 B/5,794 tok; query --help=--FLAG instead. |
| **qsv** | `Tier S` | 3941 | `MIT` | 35 | 35 | **28** (`10/10/8`) | **98** | Exit 0/0 in 167 ms. Clean CSV stats (1,156 B/484 tok) and JSON Schema inference (1,349 B/403 tok) with zero extra noise. |
| **jq** | `Tier S` | 36608 | `MIT` | 33 | 35 | **30** (`10/10/10`) | **98** | Exit 0 in 82 ms. Projected 71,827 B/17,619 tok catalog.json down to 216 B/53 tok (-99.7% tok) with exact field preservation. |
| **code-review-graph** | `Tier S` | 33353 | `MIT` | 35 | 33 | **29** (`10/10/9`) | **97** | Exit 0/0 in 1.3 s building schema v15 graph + FTS index (4 nodes, 4 edges). Crisp status output: 133 B/55 tok. |
| **DuckDB CLI** | `Tier S` | 44751 | `MIT` | 33 | 35 | **29** (`10/10/9`) | **97** | Exit 0 in 159 ms. -json: 136 B/59 tok vs ASCII table 477 B/124 tok (-52.4% tok). Caveat: SUM(stars) HUGEINT serializes as a JSON string. |
| **Miller (mlr)** | `Tier S` | 10083 | `BSD-2-Clause` | 33 | 35 | **29** (`10/10/9`) | **97** | Exit 0 in 81 ms. Filtered CSV to typed JSON (115 B/51 tok; numeric fields stay integers, not strings) with zero noise. |
| **OpenTofu** | `Tier S` | 31393 | `MPL-2.0` | 35 | 33 | **29** (`10/10/9`) | **97** | Exit 1 in 177 ms catching HCL syntax error offline (no cloud creds needed). Clean structured diagnostics: 733 B/207 tok. |
| **ripgrep** | `Tier S` | 71498 | `Unlicense` | 33 | 35 | **29** (`10/10/9`) | **97** | Exit 0 in 127 ms. Bounded text: 966 B/279 tok vs --json: 3,233 B/950 tok (3.4x bloat). Prefer plain bounded text unless parsing events. |
| **Ruff** | `Tier S` | 52406 | `MIT` | 33 | 35 | **29** (`10/10/9`) | **97** | Exit 1/1 on 3 findings. Text: 655 B/249 tok; raw JSON: 1,900 B/604 tok; 3-field projected JSON: 180 B/57 tok (-77.1% vs text, -90.6% vs raw JSON). |
| **typos** | `Tier S` | 4267 | `Apache-2.0` | 33 | 35 | **29** (`10/10/9`) | **97** | Exit 2 in 24 ms catching 3 typos (clean file exits 0 with 0 B stdout). --format json NDJSON: 330 B/102 tok (-23.3% smaller than default text 480 B/133 tok); --diff: 290 B/78 tok. |
| **yq** | `Tier S` | 16524 | `MIT` | 33 | 35 | **29** (`10/10/9`) | **97** | Exit 0 in 119 ms. Clean JSON slice (123 B/46 tok) and exact scalar extraction ('echo $FOO', 5 tok) with zero extra noise. |
| **cargo-nextest** | `Tier S` | 3494 | `Apache-2.0` | 33 | 35 | **28** (`8/10/10`) | **96** | Exit 100 in 245 ms on 1/3 failing Rust test (--status-level fail: 1,032 B/311 tok stderr). Caveat: --message-format libtest-json (992 B/300 tok NDJSON) needs NEXTEST_EXPERIMENTAL_LIBTEST_JSON=1. |
| **Graphify** | `Tier S` | 167817 | `Apache-2.0` | 35 | 33 | **28** (`10/10/8`) | **96** | Exit 0/0 offline (no LLM key): update built 5-node/6-edge code+Markdown graph; explain returned 309 B/101 tok neighbors in 592 ms (0 B stderr). Note: PyPI pkg is graphifyy. |
| **KITE** | `Tier S` | 372 | `Apache-2.0` | 34 | 33 | **29** (`10/10/9`) | **96** | Exit 0/0/0 across remember (11 tok), recall (41 tok), and receipts (table 184 B/71 tok vs --json 472 B/165 tok JSONL with policy rules, 0 B stderr). PyPI pkg is memoket-kite. |
| **Biome** | `Tier A` | 26642 | `Apache-2.0` | 35 | 33 | **27** (`10/10/7`) | **95** | Exit 1 on lint error with valid structured JSON stdout (524 B/156 tok) and separate stderr diagnostics. |
| **Dolt** | `Tier S` | 25256 | `Apache-2.0` | 31 | 35 | **29** (`10/10/9`) | **95** | Exit 0 in 109 ms (bad SQL exits 1 in 76 ms). -r json: 130 B/63 tok vs ASCII table 277 B/80 tok (-21.3% tok). Verified table isolation across review vs main branches. |
| **Helm** | `Tier S` | 30833 | `Apache-2.0` | 33 | 33 | **29** (`10/10/9`) | **95** | Offline chart verification without cluster: lint exits 0 on valid chart (94 B/31 tok) and 1 on broken Chart.yaml in 102 ms (368 B/100 tok); template renders manifest YAML (2,519 B/684 tok). |
| **ShellCheck** | `Tier S` | 40692 | `GPL-3.0` | 31 | 35 | **29** (`10/10/9`) | **95** | Exit 1 on 8 findings. Raw -f json: 2,388 B/760 tok (~1.9x gcc 1,142 B/399 tok); projected {l,c,m}: 634 B/203 tok (-73.3% vs json, -49.1% vs gcc). |
| **Tempo CLI** | `Tier S` | 5644 | `AGPL-3.0` | 33 | 33 | **29** (`10/10/9`) | **95** | Exit 0 in 226 ms against local Tempo server, matching only the injected error trace (694 B/203 tok JSON, 0 B stderr) and omitting control OK trace; bad TraceQL exits 1. |
| **uv** | `Tier S` | 94165 | `Apache-2.0` | 35 | 31 | **29** (`10/10/9`) | **95** | Exit 0/0 in 355 ms. Fast isolated Python execution with clean stdout and predictable non-interactive behavior. |
| **ast-grep** | `Tier S` | 17336 | `MIT` | 33 | 33 | **28** (`10/10/8`) | **94** | Exit 0, 2/2 exact AST matches. Raw --json: 2,267 B/713 tok; projected {line,text}: 67 B/28 tok (-96.1% tok). Note: npx needs --package. |
| **fd** | `Tier S` | 45711 | `Apache-2.0` | 35 | 31 | **28** (`10/10/8`) | **94** | Exit 0 in 155 ms. Exact path listing (4 .py files, 674 B/205 tok; 7 root .md files) with zero banner or color noise. |
| **hyperfine** | `Tier S` | 29589 | `Apache-2.0` | 31 | 35 | **28** (`10/10/8`) | **94** | Exit 0 in 224 ms. Stdout summary: 175 B/59 tok; --export-json: 2,696 B/791 tok (13.4x bloat due to raw run arrays; summarize before context). |
| **rtk (Rust Token Killer)** | `Tier S` | 92058 | `Apache-2.0` | 35 | 31 | **28** (`9/10/9`) | **94** | Exit 0 in 508 ms. Compact output: 49 B/12 tok vs git status 100 B/23 tok (-47.8% tok). Caveat: prints 'No hook installed' nag on stderr. |
| **Leviathan** | `Tier S` | 891 | `Apache-2.0` | 34 | 31 | **29** (`9/10/10`) | **94** | Exit 0/0 in 38 ms. Ranked citation output (180 B/61 tok) with built-in 'next:' follow-up hint. Note: v0.3.0 rejects -g flag. |
| **Difftastic** | `Tier A` | 26441 | `MIT` | 31 | 35 | **27** (`9/10/8`) | **93** | Exit 0 in 350 ms. Inline text: 180 B/67 tok vs JSON: 706 B/215 tok (3.2x bloat). Caveat: JSON output requires DFT_UNSTABLE=yes. |
| **Semgrep** | `Tier A` | 18631 | `LGPL-2.1` | 35 | 31 | **27** (`9/10/8`) | **93** | Exit 0 in 2.7 s catching 1 real bug (1,822 B/584 tok JSON). Caveat: pass --error so CI/agents get non-zero exit on findings. |
| **GitHub CLI** | `Tier S` | 47969 | `MIT` | 29 | 35 | **29** (`10/10/9`) | **93** | Exit 0/0/0. Default TSV: 605 B/244 tok; 6-field JSON: 1,453 B/487 tok (2x bloat); --jq projected lines: 238 B/82 tok (-66.4% vs TSV, -83.2% vs JSON). |
| **jc (JSON Convert)** | `Tier A` | 8729 | `MIT` | 33 | 33 | **26** (`9/10/7`) | **92** | Exit 0; accurate typed numeric JSON (2/2 rows). Adds +25% tokens on tiny 2-row table (246 B/79 tok vs 166 B/63 tok raw), worth it for parsing safety. |
| **AOCI Code** | `Tier A` | 3444 | `FSL-1.1-MIT` | 30 | 35 | **27** (`10/10/7`) | **92** | Exit 3 in 122 ms on uninitialized repo with clean versioned JSON error contract (250 B/68 tok, error_code='config'). |
| **SkillSpector** | `Tier A` | 31448 | `Apache-2.0` | 35 | 30 | **27** (`9/10/8`) | **92** | Caught SSH key & curl exfiltration offline in 2.6 s. Caveats: exits 0 on HIGH findings unless --fail-on-findings; --format json is 15,543 B/4,172 tok vs 806-tok text (5.2x). |
| **Trivy** | `Tier A` | 41540 | `Apache-2.0` | 35 | 30 | **27** (`9/10/8`) | **92** | Exit 0 in 8.4 s catching 4 misconfigs (5,586 B/1,439 tok JSON). Caveat: pass --exit-code 1 if CI should fail on findings. |
| **MCPorter** | `Tier S` | 5199 | `MIT` | 31 | 33 | **28** (`9/10/9`) | **92** | Exit 0; --brief (762 B/190 tok) is 13.9x smaller than --json (11,794 B/2,641 tok, -92.8% tok). Minor caveat: Node 24 emits ExperimentalWarning: SQLite on stderr (170 B). |
| **shfmt** | `Tier S` | 9311 | `BSD-3-Clause` | 31 | 33 | **28** (`9/10/9`) | **92** | Exit 1 on unformatted script (15 ms, 205 B/82 tok diff), exit 0 on clean LF script (0 B); -f finds shebang files (7 tok). Caveats: -tojson reads stdin only (875 tok for 18 B) and -d flags CRLF. |
| **just** | `Tier S` | 37268 | `CC0-1.0` | 33 | 30 | **29** (`10/10/9`) | **92** | Exit 0/0 in 213 ms. --list: 61 B/16 tok vs --dump-format json: 1,199 B/313 tok (19.6x smaller for discovery). |
| **Pandoc** | `Tier S` | 47467 | `GPL-2.0` | 35 | 28 | **29** (`10/10/9`) | **92** | Exit 0/0 in 328 ms. HTML->GFM Markdown: 45 B/15 tok vs JSON AST: 370 B/138 tok (9.2x larger; prefer -t gfm for reading). |
| **Sculta** | `Tier S` | 43419 | `MIT` | 33 | 30 | **29** (`10/10/9`) | **92** | Exit 0 in 137 ms (1.45 ms kernel) compiling parametric bracket + 2 bores to watertight 10.9 KB GLB (879 B/358 tok JSON invariants, 0 B stderr); bad primitive exits 1 in 12 ms with JSON error. |
| **Trafilatura** | `Tier B` | 7421 | `Apache-2.0` | 33 | 33 | **25** (`10/8/7`) | **91** | Exit 0; valid JSON (137 B/32 tok, -50% vs raw HTML 236 B/64 tok). Caveat: tiny <nav> snippet kept nav text inside extracted body. |
| **Fallow** | `Tier A` | 5621 | `MIT` | 35 | 30 | **26** (`9/10/7`) | **91** | Exit 0 in 290 ms with versioned JSON schema and gate_outcomes. Caveat: verbose (7,283 B/1,967 tok even on 2 tiny files); filter before context. |
| **roam-code** | `Tier A` | 519 | `Apache-2.0` | 32 | 33 | **26** (`9/10/7`) | **91** | Exit 0/0 in 516 ms with fresh index metadata. Caveat: verbose JSON (4,966 B/1,537 tok even on 2 tiny Python files). |
| **agnix** | `Tier A` | 541 | `Apache-2.0` | 34 | 30 | **27** (`10/10/7`) | **91** | Exit 1; dogfooding caught real SKILL.md parent-dir name mismatch in this repo (2,753 B/777 tok readable diagnostics). |
| **GitIngest** | `Tier A` | 16470 | `MIT` | 35 | 29 | **27** (`9/10/8`) | **91** | Exit 0; clean 2-file digest (395 B/68 tok), matching its own 'Estimated tokens: 68' count. Minor caveat: INFO/JSON logs emitted on stderr. |
| **Hurl** | `Tier A` | 19497 | `Apache-2.0` | 33 | 30 | **28** (`10/10/8`) | **91** | Exit 0/0 in 155 ms against local HTTP server (4/4 assertions pass). --json dumps full headers (1,065 B/360 tok); plain --test is a 1-line summary. |
| **syft** | `Tier A` | 10160 | `Apache-2.0` | 33 | 30 | **28** (`10/10/8`) | **91** | Exit 0 in 2.4 s emitting valid CycloneDX JSON SBOM (474 B/170 tok) with 0 B stderr noise. |
| **xh** | `Tier A` | 8344 | `MIT` | 33 | 30 | **28** (`9/10/9`) | **91** | Exit 0 (200) / Exit 4 (404) in 178 ms, 24 B/11 tok. Gotcha: pass --ignore-stdin to avoid hanging on unclosed subprocess stdin. |
| **psqldef** | `Tier A` | 3208 | `MIT AND Apache-2.0` | 31 | 31 | **29** (`10/10/9`) | **91** | Offline Postgres DDL diff in 17 ms: exit 0 identical (26 B/5 tok), exit 2 planned ADD (74 B/21 tok) or safe Skipped DROP (70 B/18 tok), exit 1 syntax error. |
| **Repomix** | `Tier A` | 30262 | `MIT` | 33 | 31 | **26** (`9/10/7`) | **90** | Exit 0; clean XML pack (7,238 B/1,644 tok) with built-in secret scan. Minor caveat: ANSI colors & web promo footer on stdout. |
| **SQLFluff** | `Tier A` | 10088 | `MIT` | 33 | 31 | **26** (`9/10/7`) | **90** | Exit 1 in 14.4 s (cold install) catching SQL lint bugs. Caveat: verbose JSON (4,973 B/2,095 tok for 1 line); project fields first. |
| **Promptfoo** | `Tier A` | 29117 | `MIT` | 35 | 28 | **27** (`9/10/8`) | **90** | Exit 100 in 4.2 s on 1/2 failing echo-provider assertion. Caveats: stdout table (2,657 B/491 tok) keeps ANSI codes under NO_COLOR=1; out.json is 10,869 B/2,880 tok (5.9x). |
| **TabRetake** | `Tier A` | 195 | `MIT` | 33 | 30 | **27** (`9/10/8`) | **90** | Offline JSON validation exits 0 on valid walkthrough (75 B/25 tok) and 1 on bad schema (401 B/96 tok with JSON Pointer paths, 0 B stderr). Caveats: scoped npm pkg @gnawbit/tabretake; validate --help exits 1. |
| **Atlas** | `Tier A` | 8890 | `Apache-2.0` | 29 | 33 | **28** (`10/9/9`) | **90** | Offline SQLite inspect --format '{{ json . }}' (185 B/53 tok, 0 B stderr) saves 20.9% tok and avoids default HCL's 'Upgrade to Pro' stderr notice (41 tok); schema diff emitted exact DDL (56 tok) and bad URL exited 1. |
| **lnav** | `Tier A` | 10875 | `BSD-2-Clause` | 29 | 33 | **28** (`9/10/9`) | **90** | Exit 0 in 615 ms grouping 60-line noisy log (3,892 B/1,368 tok) down to 2 JSON error rows (193 B/54 tok, -96.1% tok). Windows caveat: CRLF logs keep trailing \r in log_body. |
| **sqlite-utils** | `Tier A` | 2296 | `Apache-2.0` | 29 | 33 | **28** (`10/10/8`) | **90** | Exit 0/0/0 across JSONL ingest, schema count, and SQL query. Clean minimal JSON output (102 B/40 tok for 3 rows). |
| **actionlint** | `Tier A` | 4523 | `MIT` | 31 | 30 | **29** (`10/10/9`) | **90** | Exit 1 in 226 ms catching real invalid checkout input. Text: 530 B/158 tok vs JSON: 646 B/175 tok (+10.8% tok, unusually compact JSON). |
| **lychee** | `Tier A` | 4259 | `Apache-2.0` | 31 | 30 | **29** (`10/10/9`) | **90** | Exit 2 in 18 ms catching missing file + broken #anchor offline (clean file exits 0 in 17 ms, 0 B stderr). Compact text: 421 B/139 tok vs --format json: 1,310 B/402 tok (2.9x). |
| **Worktrunk** | `Tier A` | 13231 | `Apache-2.0` | 31 | 30 | **29** (`10/10/9`) | **90** | Exit 0/0 in 550 ms. Schema-v2 JSON: 1,116 B/350 tok vs plain wt list: 183 B/46 tok (7.6x smaller for quick checks). |
| **TokenJuice** | `Tier A` | 561 | `MIT` | 34 | 29 | **26** (`9/10/7`) | **89** | Exit 0 in 6.5 s compacting git status (204 B/52 tok -> 169 B/41 tok, -21.2%). Minor caveat: keeps git hint line + compaction footer. |
| **code2prompt** | `Tier A` | 7805 | `MIT` | 31 | 31 | **27** (`8/10/9`) | **89** | Exit 0 in 547 ms (200 B/69 tok pack + stderr token-share bar chart). Caveat: v5 removed --tokens in favor of --token-map. |
| **fast-anything** | `Tier A` | 8791 | `Apache-2.0` | 31 | 31 | **27** (`10/10/7`) | **89** | Exit 0 in 1.6 s checking 20 runtimes/compilers with 0 B stderr. Text doctor: 1,510 B/464 tok vs --json: 3,348 B/1,055 tok (2.3x). Note: npm pkg is @el4cteo/fast-anything. |
| **taplo** | `Tier A` | 2458 | `MIT` | 29 | 33 | **27** (`9/10/8`) | **89** | get -o json extracted nested TOML in 18 ms (108 B/43 tok, 0 B stderr); broken TOML exits 1 in 63 ms. Caveats: check/fmt emit INFO logs on stderr and fmt --diff keeps ANSI colors unless --colors never. |
| **promtool** | `Tier A` | 68627 | `Apache-2.0` | 35 | 26 | **28** (`10/8/10`) | **89** | Exit 0 (valid) / Exit 1 (bad PromQL) in 137 ms with concise 97-tok line/col error. Note: no --json flag on check rules. |
| **dyff** | `Tier A` | 1929 | `MIT` | 29 | 31 | **29** (`10/9/10`) | **89** | Exit 1 in 140-240 ms reporting 2 real YAML value edits (141 B/54 tok; -o brief: 59 B/10 tok) while ignoring key reordering; identical files exit 0 (1 tok, 0 B stderr). No -o json. |
| **Gitleaks** | `Tier B` | 32303 | `MIT` | 33 | 30 | **25** (`9/8/8`) | **88** | Exit 0 in 389 ms (10.6 ms scan). Note: AWS doc example key was allowlisted (0 findings); ANSI colors still emitted on stderr. |
| **grpcurl** | `Tier A` | 12914 | `MIT` | 29 | 30 | **29** (`9/10/10`) | **88** | Verified live local gRPC reflection (list: 23 tok; Check: 26 ms, 26 B/10 tok JSON; NotFound exits 69, 14 tok stderr) plus offline -proto -msg-template describe (27 ms, 179 B/50 tok). |
| **hadolint** | `Tier A` | 12634 | `GPL-3.0` | 29 | 30 | **29** (`10/10/9`) | **88** | Exit 1 in 303 ms catching 4 Dockerfile bugs. -f json: 918 B/278 tok vs text 697 B/245 tok (+13.5% tok, unusually compact JSON). |
| **kustomize** | `Tier A` | 12246 | `Apache-2.0` | 33 | 26 | **29** (`10/10/9`) | **88** | Exit 0 in 68 ms rendering production overlay replicas/image tags cleanly to YAML (162 B/52 tok, 0 B stderr); missing base resource exits 1 in 55 ms (177 tok stderr). |
| **OfficeCLI** | `Tier A` | 34429 | `Apache-2.0` | 29 | 30 | **29** (`10/10/9`) | **88** | Exit 0/0/0 in 2.1 s creating, editing, and querying a real .xlsx cell as clean JSON (306 B/92 tok, 0 B stderr). |
| **llm** | `Tier B` | 13011 | `Apache-2.0` | 29 | 33 | **25** (`9/8/8`) | **87** | Exit 0; clean plain-text list (1,056 B/441 tok). Read-only subcommand only (no API completion tested); heavy 30-pkg cold install via uvx. |
| **ProjectAtlas** | `Tier A` | 518 | `MIT` | 32 | 28 | **27** (`9/10/8`) | **87** | Exit 0/0 in 449 ms with 0 B stderr. Caveat: verbose repo map (2,018 B/939 tok even on 2 files); Windows exe is projectatlas.exe. |
| **Ratchet** | `Tier A` | 620 | `MIT` | 34 | 26 | **27** (`10/10/7`) | **87** | Exit 0 in 297 ms on this repo with terse stdout (65 B/18 tok: '0 rules, 0 examples run, 0 stale references.'). |
| **Jujutsu (jj)** | `Tier A` | 33079 | `Apache-2.0` | 33 | 26 | **28** (`10/10/8`) | **87** | Exit 0/0 in 148 ms. Compact status (48 tok) and undo-ready op log (85 tok) with zero pager hangs. |
| **Tokei** | `Tier A` | 15287 | `Apache-2.0 OR MIT` | 31 | 28 | **28** (`10/10/8`) | **87** | Exit 0 in 27 ms (0 B stderr). Default summary table is 103 tok (1,189 B), whereas --output json is 1,107 tok (10.7x bloat because per-file reports are duplicated under both <Lang>.reports and Total.children). |
| **jscpd** | `Tier B` | 6771 | `MIT` | 33 | 28 | **25** (`10/8/7`) | **86** | Exit 0; compact stdout summary (146 B/40 tok) finding 1 real clone. Caveat: writes report/ dir into cwd unless --output specifies tmp. |
| **Bonedry** | `Tier A` | 285 | `MIT` | 28 | 30 | **28** (`9/10/9`) | **86** | Exit 0 in 65 ms compiling 2-link hinge rig + 31-frame animation to 7.8 KB GLB with crisp JSON summary (195 B/84 tok, 0 B stderr); invalid op exits 1 in 12 ms (13 tok). Minor: --help exits 1. |
| **tflint** | `Tier B` | 5878 | `MPL-2.0` | 31 | 30 | **24** (`7/10/7`) | **85** | Exit 1 in 89 ms emitting valid JSON error (283 B/82 tok). Real Windows caveat: cross-drive --chdir fails (use cwd instead). |
| **act** | `Tier A` | 73084 | `MIT` | 33 | 26 | **26** (`9/8/9`) | **85** | Exit 0 in 922 ms listing this repo's workflows (980 B/161 tok). Dry listing only (no Docker job run); Docker socket log on stderr. |
| **Pyright** | `Tier A` | 15797 | `MIT` | 29 | 28 | **28** (`9/10/9`) | **85** | Exit 1 catching real Python type error (int + str) with compact JSON diagnostics (806 B/209 tok). Cold uvx install ~17.8 s. |
| **zizmor** | `Tier A` | 7412 | `MIT` | 27 | 30 | **27** (`10/10/7`) | **84** | Exit 14 in 557 ms catching 4 real Actions security issues (pull_request_target, write-all, injection). Caveat: verbose JSON (10,961 B/2,554 tok). |
| **gron** | `Tier A` | 14552 | `MIT` | 20 | 35 | **29** (`10/10/9`) | **84** | Exit 0 in 248 ms. Flattened nested JSON into 219 B/62 tok grep-able lines and cleanly reconstructed minimal valid JSON via --ungron. |
| **kubeconform** | `Tier A` | 3302 | `Apache-2.0` | 25 | 30 | **29** (`10/10/9`) | **84** | Exit 1 in 756 ms catching invalid replicas string offline (no cluster needed). Compact JSON diagnostics: 665 B/175 tok. |
| **skills (Vercel Labs)** | `Tier B` | 46023 | `MIT` | 29 | 31 | **23** (`8/8/7`) | **83** | Exit 0 on --help only (no install tested). Caveat: verbose top-level help (8,564 B/1,849 tok) dumps full usage into context. |
| **Typst** | `Tier A` | 58210 | `Apache-2.0` | 31 | 23 | **29** (`10/10/9`) | **83** | Exit 0 in 1,387 ms; produced valid 9,180 B PDF with 0 B stdout and 0 B stderr (clean silent-success ergonomics). |
| **D2** | `Tier B` | 26335 | `MPL-2.0` | 29 | 23 | **29** (`9/10/10`) | **81** | Exit 0/0 in 129 ms validating syntax and rendering a 6,560 B SVG cleanly. Note: Windows release ships .msi (msiexec /a extracts cleanly). |
| **wtp (Worktree Plus)** | `Tier B` | 641 | `MIT` | 30 | 23 | **27** (`9/8/10`) | **80** | Exit 0/0/0 in 40-187 ms creating .wtp.yml, spinning up isolated worktree, and listing managed branches (164 B/41 tok; wtp cd: 27 tok). Caveats: no --json on list; default post-create hook expects wtp on PATH. |
| **sd** | `Tier B` | 7565 | `MIT` | 23 | 26 | **29** (`10/10/9`) | **78** | Exit 0 in 91 ms. Clean non-mutating replacement preview (24 B/12 tok) with standard regex syntax. |
| **otel-cli** | `Tier B` | 727 | `Apache-2.0` | 26 | 23 | **27** (`9/10/8`) | **76** | Exit 0 in 82 ms delivering 329 B OTLP http/protobuf span to local collector (0 B stdout/stderr). Caveats: no version subcommand, and otel-cli status dumps full process env (10,147 B/3,247 tok). |

## Watchlist / Scrutinize (Low Score, Low Stars, Missing License, or Hosted Wrapper)

| Tool | Stars | License | A (35) | B (35) | A+B (70) | Flags |
| :--- | ---: | :--- | ---: | ---: | ---: | :--- |
| **Command Line Interface Guidelines (clig.dev)** | 3958 | `CC-BY-SA-4.0` | 17 | 30 | 47 | `no-top-level-tests-dir, no-.github, spec-guide` |
| **JOps for Jenkins** | 6 | `Apache-2.0` | 27 | 33 | 60 | `stars:6<10, maintainer's project` |

## Full Catalog Baseline Scores (A + B / 70)

| Tool | Category | Tier | Stars | License | A (35) | B (35) | A+B (70) | C (30) | Flags |
| :--- | :--- | :--- | ---: | :--- | ---: | ---: | ---: | :--- | :--- |
| CLI Printing Press | Output Compression | `Tier S` | 5176 | `MIT` | 35 | 35 | 70 | 29 | — |
| ripwire | Codebase Packing | `Tier S` | 2666 | `Apache-2.0` | 35 | 35 | 70 | 29 | — |
| qsv | Databases | `Tier S` | 3941 | `MIT` | 35 | 35 | 70 | 28 | — |
| jq | Databases | `Tier S` | 36608 | `MIT` | 33 | 35 | 68 | 30 | — |
| code-review-graph | Codebase Packing | `Tier S` | 33353 | `MIT` | 35 | 33 | 68 | 29 | — |
| DuckDB CLI | Databases | `Tier S` | 44751 | `MIT` | 33 | 35 | 68 | 29 | — |
| Miller (mlr) | Databases | `Tier S` | 10083 | `BSD-2-Clause` | 33 | 35 | 68 | 29 | — |
| OpenTofu | CI/CD | `Tier S` | 31393 | `MPL-2.0` | 35 | 33 | 68 | 29 | — |
| ripgrep | Codebase Packing | `Tier S` | 71498 | `Unlicense` | 33 | 35 | 68 | 29 | — |
| Ruff | Verification | `Tier S` | 52406 | `MIT` | 33 | 35 | 68 | 29 | — |
| typos | Verification | `Tier S` | 4267 | `Apache-2.0` | 33 | 35 | 68 | 29 | — |
| yq | Databases | `Tier S` | 16524 | `MIT` | 33 | 35 | 68 | 29 | — |
| cargo-nextest | Verification | `Tier S` | 3494 | `Apache-2.0` | 33 | 35 | 68 | 28 | — |
| Graphify | Codebase Packing | `Tier S` | 167817 | `Apache-2.0` | 35 | 33 | 68 | 28 | — |
| KITE | Output Compression | `Tier S` | 372 | `Apache-2.0` | 34 | 33 | 67 | 29 | — |
| Biome | Verification | `Tier A` | 26642 | `Apache-2.0` | 35 | 33 | 68 | 27 | — |
| Dolt | Databases | `Tier S` | 25256 | `Apache-2.0` | 31 | 35 | 66 | 29 | — |
| Helm | CI/CD | `Tier S` | 30833 | `Apache-2.0` | 33 | 33 | 66 | 29 | — |
| ShellCheck | Verification | `Tier S` | 40692 | `GPL-3.0` | 31 | 35 | 66 | 29 | — |
| Tempo CLI | CI/CD | `Tier S` | 5644 | `AGPL-3.0` | 33 | 33 | 66 | 29 | — |
| uv | CI/CD | `Tier S` | 94165 | `Apache-2.0` | 35 | 31 | 66 | 29 | — |
| ast-grep | Codebase Packing | `Tier S` | 17336 | `MIT` | 33 | 33 | 66 | 28 | — |
| fd | Codebase Packing | `Tier S` | 45711 | `Apache-2.0` | 35 | 31 | 66 | 28 | — |
| hyperfine | Verification | `Tier S` | 29589 | `Apache-2.0` | 31 | 35 | 66 | 28 | — |
| rtk (Rust Token Killer) | Output Compression | `Tier S` | 92058 | `Apache-2.0` | 35 | 31 | 66 | 28 | — |
| Leviathan | Databases | `Tier S` | 891 | `Apache-2.0` | 34 | 31 | 65 | 29 | — |
| Difftastic | Git | `Tier A` | 26441 | `MIT` | 31 | 35 | 66 | 27 | — |
| Semgrep | Verification | `Tier A` | 18631 | `LGPL-2.1` | 35 | 31 | 66 | 27 | — |
| GitHub CLI | Git | `Tier S` | 47969 | `MIT` | 29 | 35 | 64 | 29 | — |
| jc (JSON Convert) | Output Compression | `Tier A` | 8729 | `MIT` | 33 | 33 | 66 | 26 | — |
| AOCI Code | Codebase Packing | `Tier A` | 3444 | `FSL-1.1-MIT` | 30 | 35 | 65 | 27 | `source-available-FSL-1.1` |
| SkillSpector | Verification | `Tier A` | 31448 | `Apache-2.0` | 35 | 30 | 65 | 27 | — |
| Trivy | Verification | `Tier A` | 41540 | `Apache-2.0` | 35 | 30 | 65 | 27 | — |
| MCPorter | Output Compression | `Tier S` | 5199 | `MIT` | 31 | 33 | 64 | 28 | — |
| shfmt | Verification | `Tier S` | 9311 | `BSD-3-Clause` | 31 | 33 | 64 | 28 | — |
| just | CI/CD | `Tier S` | 37268 | `CC0-1.0` | 33 | 30 | 63 | 29 | — |
| Pandoc | Databases | `Tier S` | 47467 | `GPL-2.0` | 35 | 28 | 63 | 29 | — |
| Sculta | Headless 3D | `Tier S` | 43419 | `MIT` | 33 | 30 | 63 | 29 | — |
| Trafilatura | Headless Browsers | `Tier B` | 7421 | `Apache-2.0` | 33 | 33 | 66 | 25 | — |
| Fallow | Verification | `Tier A` | 5621 | `MIT` | 35 | 30 | 65 | 26 | — |
| roam-code | Codebase Packing | `Tier A` | 519 | `Apache-2.0` | 32 | 33 | 65 | 26 | — |
| agnix | Output Compression | `Tier A` | 541 | `Apache-2.0` | 34 | 30 | 64 | 27 | — |
| GitIngest | Codebase Packing | `Tier A` | 16470 | `MIT` | 35 | 29 | 64 | 27 | — |
| Hurl | Verification | `Tier A` | 19497 | `Apache-2.0` | 33 | 30 | 63 | 28 | — |
| syft | Verification | `Tier A` | 10160 | `Apache-2.0` | 33 | 30 | 63 | 28 | — |
| xh | Headless Browsers | `Tier A` | 8344 | `MIT` | 33 | 30 | 63 | 28 | — |
| psqldef | Databases | `Tier A` | 3208 | `MIT AND Apache-2.0` | 31 | 31 | 62 | 29 | — |
| Repomix | Codebase Packing | `Tier A` | 30262 | `MIT` | 33 | 31 | 64 | 26 | — |
| SQLFluff | Verification | `Tier A` | 10088 | `MIT` | 33 | 31 | 64 | 26 | — |
| Promptfoo | Verification | `Tier A` | 29117 | `MIT` | 35 | 28 | 63 | 27 | — |
| TabRetake | Headless 3D | `Tier A` | 195 | `MIT` | 33 | 30 | 63 | 27 | — |
| Atlas | Databases | `Tier A` | 8890 | `Apache-2.0` | 29 | 33 | 62 | 28 | — |
| lnav | CI/CD | `Tier A` | 10875 | `BSD-2-Clause` | 29 | 33 | 62 | 28 | — |
| sqlite-utils | Databases | `Tier A` | 2296 | `Apache-2.0` | 29 | 33 | 62 | 28 | — |
| actionlint | Verification | `Tier A` | 4523 | `MIT` | 31 | 30 | 61 | 29 | — |
| lychee | Verification | `Tier A` | 4259 | `Apache-2.0` | 31 | 30 | 61 | 29 | — |
| Worktrunk | Git | `Tier A` | 13231 | `Apache-2.0` | 31 | 30 | 61 | 29 | — |
| TokenJuice | Output Compression | `Tier A` | 561 | `MIT` | 34 | 29 | 63 | 26 | — |
| code2prompt | Codebase Packing | `Tier A` | 7805 | `MIT` | 31 | 31 | 62 | 27 | — |
| fast-anything | Verification | `Tier A` | 8791 | `Apache-2.0` | 31 | 31 | 62 | 27 | — |
| taplo | Verification | `Tier A` | 2458 | `MIT` | 29 | 33 | 62 | 27 | — |
| promtool | CI/CD | `Tier A` | 68627 | `Apache-2.0` | 35 | 26 | 61 | 28 | — |
| dyff | Git | `Tier A` | 1929 | `MIT` | 29 | 31 | 60 | 29 | — |
| Gitleaks | Verification | `Tier B` | 32303 | `MIT` | 33 | 30 | 63 | 25 | — |
| grpcurl | Headless Browsers | `Tier A` | 12914 | `MIT` | 29 | 30 | 59 | 29 | — |
| hadolint | Verification | `Tier A` | 12634 | `GPL-3.0` | 29 | 30 | 59 | 29 | — |
| kustomize | CI/CD | `Tier A` | 12246 | `Apache-2.0` | 33 | 26 | 59 | 29 | — |
| OfficeCLI | Databases | `Tier A` | 34429 | `Apache-2.0` | 29 | 30 | 59 | 29 | `no-top-level-tests-dir` |
| llm | Output Compression | `Tier B` | 13011 | `Apache-2.0` | 29 | 33 | 62 | 25 | — |
| ProjectAtlas | Codebase Packing | `Tier A` | 518 | `MIT` | 32 | 28 | 60 | 27 | — |
| Ratchet | Output Compression | `Tier A` | 620 | `MIT` | 34 | 26 | 60 | 27 | — |
| Jujutsu (jj) | Git | `Tier A` | 33079 | `Apache-2.0` | 33 | 26 | 59 | 28 | — |
| Tokei | Codebase Packing | `Tier A` | 15287 | `Apache-2.0 OR MIT` | 31 | 28 | 59 | 28 | — |
| jscpd | Verification | `Tier B` | 6771 | `MIT` | 33 | 28 | 61 | 25 | — |
| Bonedry | Headless 3D | `Tier A` | 285 | `MIT` | 28 | 30 | 58 | 28 | — |
| tflint | Verification | `Tier B` | 5878 | `MPL-2.0` | 31 | 30 | 61 | 24 | `no-top-level-tests-dir` |
| act | CI/CD | `Tier A` | 73084 | `MIT` | 33 | 26 | 59 | 26 | — |
| Pyright | Verification | `Tier A` | 15797 | `MIT` | 29 | 28 | 57 | 28 | `no-top-level-tests-dir` |
| zizmor | Verification | `Tier A` | 7412 | `MIT` | 27 | 30 | 57 | 27 | `no-top-level-tests-dir` |
| gron | Databases | `Tier A` | 14552 | `MIT` | 20 | 35 | 55 | 29 | `stale:580d, no-top-level-tests-dir` |
| kubeconform | CI/CD | `Tier A` | 3302 | `Apache-2.0` | 25 | 30 | 55 | 29 | `no-top-level-tests-dir` |
| skills (Vercel Labs) | Output Compression | `Tier B` | 46023 | `MIT` | 29 | 31 | 60 | 23 | — |
| Typst | Headless 3D | `Tier A` | 58210 | `Apache-2.0` | 31 | 23 | 54 | 29 | — |
| D2 | Headless 3D | `Tier B` | 26335 | `MPL-2.0` | 29 | 23 | 52 | 29 | — |
| wtp (Worktree Plus) | Git | `Tier B` | 641 | `MIT` | 30 | 23 | 53 | 27 | — |
| sd | Codebase Packing | `Tier B` | 7565 | `MIT` | 23 | 26 | 49 | 29 | `no-top-level-tests-dir` |
| otel-cli | CI/CD | `Tier B` | 727 | `Apache-2.0` | 26 | 23 | 49 | 27 | `no-top-level-tests-dir` |
| LogCLI (Loki) | CI/CD | `Untested` | 29694 | `AGPL-3.0` | 33 | 35 | 68 | untested | — |
| Agent-Reach | Headless Browsers | `Untested` | 131998 | `MIT` | 35 | 32 | 67 | untested | — |
| Keenable CLI | Headless Browsers | `Untested` | 15 | `MIT` | 32 | 35 | 67 | untested | — |
| CocoIndex Code | Codebase Packing | `Untested` | 3031 | `Apache-2.0` | 33 | 33 | 66 | untested | — |
| Supabase CLI | Databases | `Untested` | 2490 | `MIT` | 33 | 33 | 66 | untested | — |
| agent-desktop | Headless Browsers | `Untested` | 29815 | `Apache-2.0` | 35 | 30 | 65 | untested | — |
| OpenCLI | Headless Browsers | `Untested` | 34011 | `Apache-2.0` | 35 | 30 | 65 | untested | — |
| agent-browser | Headless Browsers | `Untested` | 57193 | `Apache-2.0` | 31 | 32 | 63 | untested | — |
| Firecrawl CLI | Headless Browsers | `Untested` | 731 | `ISC` | 28 | 35 | 63 | untested | `pkg-json-only-no-LICENSE-file` |
| Stern | CI/CD | `Untested` | 4950 | `Apache-2.0` | 33 | 30 | 63 | untested | — |
| Google Workspace CLI | Databases | `Untested` | 32990 | `Apache-2.0` | 29 | 33 | 62 | untested | `no-top-level-tests-dir` |
| Obscura | Headless Browsers | `Untested` | 47503 | `Apache-2.0` | 33 | 29 | 62 | untested | — |
| BrowserSkill | Headless Browsers | `Untested` | 11325 | `MIT` | 31 | 30 | 61 | untested | — |
| flyctl | CI/CD | `Untested` | 1736 | `Apache-2.0` | 31 | 30 | 61 | untested | — |
| Lightpanda | Headless Browsers | `Untested` | 44156 | `AGPL-3.0` | 33 | 28 | 61 | untested | — |
| llms.txt Specification | Specifications & Agent-First CLI Design Guides | `Spec` | 2762 | `Apache-2.0` | 31 | 30 | 61 | untested | `spec-guide` |
| JOps for Jenkins | CI/CD | `Untested` | 6 | `Apache-2.0` | 27 | 33 | 60 | untested | — |
| Railway CLI | CI/CD | `Untested` | 642 | `MIT` | 30 | 30 | 60 | untested | — |
| Cloudflare Wrangler | CI/CD | `Untested` | 4878 | `Apache-2.0` | 33 | 26 | 59 | untested | — |
| Dagger | CI/CD | `Untested` | 16893 | `Apache-2.0` | 33 | 25 | 58 | untested | — |
| OrkasVideoStudio | Headless 3D | `Untested` | 923 | `MIT` | 30 | 28 | 58 | untested | — |
| OpenWiki | Codebase Packing | `Untested` | 18517 | `MIT` | 33 | 24 | 57 | untested | — |
| Vercel CLI | CI/CD | `Untested` | 16838 | `Apache-2.0` | 29 | 28 | 57 | untested | — |
| browser-control | Headless Browsers | `Untested` | 3169 | `MIT` | 29 | 27 | 56 | untested | — |
| OpenSERP | Headless Browsers | `Untested` | 1722 | `MIT` | 29 | 27 | 56 | untested | — |
| XcodeGen | CI/CD | `Untested` | 9075 | `MIT` | 33 | 23 | 56 | untested | — |
| Multiplane | Headless 3D | `Untested` | 177 | `Apache-2.0` | 27 | 28 | 55 | untested | — |
| Neon CLI | Databases | `Untested` | 123 | `Apache-2.0` | 27 | 28 | 55 | untested | — |
| Revyl CLI | CI/CD | `Untested` | 527 | `MIT` | 28 | 27 | 55 | untested | — |
| x-cmd | Output Compression | `Untested` | 4787 | `Apache-2.0` | 27 | 28 | 55 | untested | `no-top-level-tests-dir` |
| Moli | Headless Browsers | `Untested` | 25775 | `Apache-2.0` | 29 | 25 | 54 | untested | — |
| mermaid-cli | Headless 3D | `Untested` | 5240 | `MIT` | 31 | 21 | 52 | untested | — |
| shot-scraper | Headless Browsers | `Untested` | 2651 | `Apache-2.0` | 29 | 23 | 52 | untested | — |
| Baku | Headless 3D | `Untested` | 1859 | `GPL-3.0` | 31 | 20 | 51 | untested | — |
| Context Mode | Output Compression | `Untested` | 45521 | `ELv2` | 26 | 24 | 50 | untested | `source-available-ELv2` |
| AGENTS.md Specification | Specifications & Agent-First CLI Design Guides | `Spec` | 26327 | `MIT` | 19 | 30 | 49 | untested | `no-top-level-tests-dir, no-.github, spec-guide` |
| Maestro | Verification | `Untested` | 16920 | `Apache-2.0` | 33 | 16 | 49 | untested | — |
| Command Line Interface Guidelines (clig.dev) | Specifications & Agent-First CLI Design Guides | `Spec` | 3958 | `CC-BY-SA-4.0` | 17 | 30 | 47 | untested | `no-top-level-tests-dir, no-.github, spec-guide` |
| Agent Skills Specification (SKILL.md) | Specifications & Agent-First CLI Design Guides | `Spec` | - | `-` | N/A | 30 | 30 | untested | `no-github-repo, spec-guide` |
| GitLab CLI | Git | `Untested` | - | `-` | N/A | 30 | 30 | untested | `no-github-repo` |
| Zipline CLI | CI/CD | `Untested` | - | `-` | N/A | 30 | 30 | untested | `no-github-repo` |

## Removed / Pruned Entries Log

Quality over volume: entries removed after objective review remain logged here transparently.

| Removed Entry | Date | Reason |
| :--- | :--- | :--- |
| ~~Agentkit~~ | `2027-01-01` | ★0, 0 forks; proprietary customer-support chatbot workspace CLI requiring SaaS auth, off-scope for coding-agent inner loops. |
| ~~Mergestorm CLI~~ | `2027-01-01` | ★2, 0 forks, no .github CI; paid-credit hosted AI review SaaS wrapper (1 credit / $0.04). Eligible for re-nomination once mature or self-hostable. |
| ~~ProfileCraft~~ | `2026-12-28` | Removed per maintainer scope cleanup (GitHub profile card generator, not a coding-agent inner-loop CLI). |
