# Awesome CLI for Agents（面向 AI Agent 的命令行与无头工具精选） [![Awesome](https://awesome.re/badge-flat2.svg)](https://awesome.re) [![Validate Catalog](https://github.com/PerrinYong/awesome-cli-for-agents/actions/workflows/validate.yml/badge.svg)](https://github.com/PerrinYong/awesome-cli-for-agents/actions/workflows/validate.yml) [![Searchable Web Directory](https://img.shields.io/badge/web-在线可筛选目录-0969da.svg)](https://perrinyong.github.io/awesome-cli-for-agents/) [![Agent Skill](https://img.shields.io/badge/SKILL.md-npx_skills_add-0969da.svg)](#agent-skill-安装与-llmstxt-索引) [![GitHub Stars](https://img.shields.io/github/stars/PerrinYong/awesome-cli-for-agents?style=social)](https://github.com/PerrinYong/awesome-cli-for-agents/stargazers)

严选 **97 款专为 AI 编程 Agent（`Claude Code`、`Codex`、`Cursor`、`OpenCode`、`Gemini CLI`、`Antigravity`）调用而设计的命令行工具、无头微引擎与终端输出压缩器**（支持 `--json`、非交互执行、低 Token 占用与 `SKILL.md`）。

**[English](README.md)** · **简体中文** · **[在线标签筛选目录](https://perrinyong.github.io/awesome-cli-for-agents/)** · **[+ 30 秒提交新工具（免改代码表单）](https://github.com/PerrinYong/awesome-cli-for-agents/issues/new?template=submit-cli.yml)** · **[实测字节压缩基准](benchmarks/RESULTS.md)** · **[RSS 订阅](https://perrinyong.github.io/awesome-cli-for-agents/feed.xml)**

> 建议顺手点一颗 ⭐ **[Star](https://github.com/PerrinYong/awesome-cli-for-agents)** 作为书签，方便每次搭建新 Agent 工作流或编写 `SKILL.md` 时快速检索。

## 目录导航

- [输出压缩、MCP 桥接与 Skill 工具链](#输出压缩mcp-桥接与-skill-工具链)
- [代码库打包、知识图谱与结构化检索](#代码库打包知识图谱与结构化检索)
- [无头浏览器、网页提取与桌面控制](#无头浏览器网页提取与桌面控制)
- [Git、并行 Worktree 与代码托管流](#git并行-worktree-与代码托管流)
- [CI/CD、云平台与 DevOps 运维](#cicd云平台与-devops-运维)
- [数据库、Office 文档、工作区与结构化数据](#数据库office-文档工作区与结构化数据)
- [无头 3D、排版、架构图与视觉审计引擎](#无头-3d排版架构图与视觉审计引擎)
- [静态验证、基准测试、安全与审计](#静态验证基准测试安全与审计)
- [规范与 Agent-First CLI 设计指南](#规范与-agent-first-cli-设计指南)

## 输出压缩、MCP 桥接与 Skill 工具链

*消除空闲 Schema 开销、压缩冗长终端日志并将传统命令输出或 MCP 转换为按需结构化 CLI 的工具。*

- **[agnix](https://github.com/agent-sh/agnix)** - Linter and language server that validates CLAUDE.md, AGENTS.md, SKILL.md, hooks, and agent configuration files in CI or local pre-commit checks. `Rust` `json` `non-interactive` `source-checked`
- **[CLI Printing Press](https://github.com/mvanhorn/cli-printing-press)** - Generates self-contained, agent-friendly command-line clients from discovered HTTP and service endpoints with structured output flags. `Go` `json` `non-interactive`
- **[Context Mode](https://github.com/mksglu/context-mode)** - Local execution sandbox and output virtualization layer that keeps bulky tool logs out of the active coding agent context window. `JS` `token-lean` `non-interactive`
- **[jc (JSON Convert)](https://github.com/kellyjonbrazil/jc)** - Converts text output from over 100 classic Unix commands (such as dig, df, ps, netstat, and systemctl) into typed JSON for reliable agent parsing. `Python` `json` `non-interactive` `source-checked`
- **[KITE](https://github.com/memoket/memoket-kite)** - Local symbolic memory CLI storing source-cited project facts across Claude Code and Codex via kite remember and kite recall --json with per-project access rules. `Python` `json` `non-interactive`
- **[llm](https://github.com/simonw/llm)** - Composable Unix command-line utility for piping stdin through local or remote models, extracting structured JSON schemas, and logging runs to SQLite. `Python` `json` `non-interactive` `source-checked`
- **[MCPorter](https://github.com/openclaw/mcporter)** - Compiles and wraps MCP servers into standalone CLIs or lean TypeScript calls so agents invoke tools on demand without preloading full schemas. `TS` `json` `token-lean` `source-checked`
- **[Ratchet](https://github.com/itsthecsguy/ratchet)** - Turns prose rules inside CLAUDE.md, AGENTS.md, and SKILL.md into deterministic, statically checked guardrails with clear exit codes. `Rust` `non-interactive` `dry-run` `source-checked`
- **[rtk (Rust Token Killer)](https://github.com/rtk-ai/rtk)** - Transparent CLI proxy that intercepts noisy developer commands (git diff, cargo test, npm test) and cuts LLM output token consumption by 60 to 90 percent. `Rust` `token-lean` `non-interactive` `source-checked`
- **[skills (Vercel Labs)](https://github.com/vercel-labs/skills)** - Open package manager CLI for installing, updating, and sharing portable SKILL.md bundles across Claude Code, Codex, Cursor, OpenCode, and Gemini CLI. `npx skills` `TS` `non-interactive` `skill-md` `source-checked`
- **[TokenJuice](https://github.com/vincentkoc/tokenjuice)** - Compacts repetitive log lines, stack traces, and verbose build outputs in terminal-heavy coding agent workflows before they hit the prompt. `TS` `token-lean` `non-interactive` `source-checked`
- **[x-cmd](https://github.com/x-cmd/x-cmd)** - Lightweight modular POSIX shell toolkit providing hundreds of zero-bloat CLI wrappers, JSON/YAML filters, and portable environment bootstrappers for agents. `POSIX/Awk` `json` `non-interactive`

## 代码库打包、知识图谱与结构化检索

*基于 Tree-sitter AST、符号调用图谱与仓库统计快速定位代码结构，避免盲目全库读文件。*

- **[AOCI Code](https://github.com/aoci-spec/aoci-code)** - Maintains a persistent, Git-versioned structural map of codebase modules and database schemas so coding agents skip redundant directory discovery. `Go` `json` `token-lean`
- **[ast-grep](https://github.com/ast-grep/ast-grep)** - Tree-sitter powered CLI for syntax-aware code search, linting, and deterministic multi-file AST rewrites with --json output and non-interactive batch mode. `sg` `Rust` `json` `non-interactive` `source-checked`
- **[CocoIndex Code](https://github.com/cocoindex-io/cocoindex-code)** - Embedded AST-based semantic and structural code search CLI that indexes local repositories without external vector database infrastructure. `Python` `json` `token-lean`
- **[code-review-graph](https://github.com/tirth8205/code-review-graph)** - Local-first code intelligence graph CLI that maps symbol dependencies and blast radius across modified files for targeted agent reviews. `Python` `json` `token-lean` `source-checked`
- **[code2prompt](https://github.com/mufeedvh/code2prompt)** - Packs source trees, git diffs, and filtered file globs into token-counted Markdown prompts using Handlebars templates and .gitignore rules. `Rust` `token-lean` `non-interactive` `source-checked`
- **[fd](https://github.com/sharkdp/fd)** - Fast, gitignore-aware file discovery CLI with predictable flag syntax and parallel directory traversal that outperforms legacy find in agent loops. `Rust` `non-interactive` `token-lean` `source-checked`
- **[GitIngest](https://github.com/coderamp-labs/gitingest)** - Extracts local directories or remote GitHub repositories into a clean directory tree and token-estimated text digest for rapid context ingestion. `Python` `token-lean` `non-interactive`
- **[Graphify](https://github.com/Graphify-Labs/graphify)** - Compiles source code, SQL schemas, configuration files, and technical docs into a queryable knowledge graph CLI for cross-layer agent reasoning. `Python` `json` `token-lean`
- **[OpenWiki](https://github.com/langchain-ai/openwiki)** - Generates and incrementally updates structured, agent-readable architecture documentation directly from repository source trees. `TS` `non-interactive` `token-lean`
- **[ProjectAtlas](https://github.com/styler-ai/ProjectAtlas)** - Builds a compact local repository map so coding agents can locate entrypoints and symbol owners while opening minimal files. `Rust` `json` `token-lean`
- **[Repomix](https://github.com/yamadashy/repomix)** - Packages repositories into XML, Markdown, or plain-text context bundles with per-file token accounting, Tree-sitter compression, and secret scanning. `TS` `token-lean` `non-interactive` `source-checked`
- **[ripgrep](https://github.com/BurntSushi/ripgrep)** - Line-oriented regex search workhorse supporting --json NDJSON match events, gitignore filtering, and deterministic exit statuses. `rg` `Rust` `json` `non-interactive` `source-checked`
- **[ripwire](https://github.com/redhat-et/ripwire)** - Zero-dependency C++23 context retrieval CLI engineered for coding agents to slice exact symbol definitions and call sites with minimal token waste. `C++` `json` `token-lean` `source-checked`
- **[roam-code](https://github.com/Cranot/roam-code)** - Local code intelligence CLI for tracing callers, comparing symbol implementations, and verifying architectural boundaries during refactors. `Python` `json` `token-lean` `source-checked`
- **[Tokei](https://github.com/XAMPPRocky/tokei)** - Fast multi-language code statistics CLI emitting --output json breakdowns of files, lines, code, and comments so agents size unfamiliar repos before packing. `Rust` `json` `token-lean` `source-checked`
- **[Understand-Anything](https://github.com/KnowifyLab/Understand-Anything)** - Transforms unfamiliar repositories into navigable concept and dependency graphs that accelerate both human onboarding and agent localization. `TS` `json` `token-lean`

## 无头浏览器、网页提取与桌面控制

*采用紧凑无障碍树（AXTree）引用、轻量 CDP 引擎与结构化正文提取替代原始 DOM 倾倒。*

- **[agent-browser](https://github.com/vercel-labs/agent-browser)** - Vercel Labs browser automation CLI over Chrome DevTools Protocol that exposes compact accessibility-tree snapshots and deterministic @eN element references. `Rust` `json` `token-lean` `source-checked`
- **[agent-desktop](https://github.com/vercel-labs/agent-desktop)** - Cross-platform native computer-use CLI exposing OS window trees, input actions, and screen captures through structured subcommands. `Rust` `json` `non-interactive` `source-checked`
- **[Agent-Reach](https://github.com/Panniantong/Agent-Reach)** - Unified web reading and search CLI that fetches clean, token-budgeted threads and documentation from GitHub, Reddit, X, YouTube, and technical blogs. `Python` `json` `token-lean`
- **[browser-control](https://github.com/keon/browser-control)** - Compact Rust CLI driving Chromium over raw Chrome DevTools Protocol for fast DOM inspection, console capture, and local web app smoke testing. `Rust` `json` `headless` `source-checked`
- **[BrowserSkill](https://github.com/Tencent/BrowserSkill)** - CLI and companion extension bridge allowing local coding agents to inspect and verify pages inside an existing developer browser session safely. `TS` `json` `non-interactive`
- **[Firecrawl CLI](https://github.com/firecrawl/cli)** - Search the web and scrape pages as Markdown. Pass --jsonl --select title,url to firecrawl search to get one JSON line per result with just its title and URL. `TS` `json` `non-interactive` `source-checked`
- **[Lightpanda](https://github.com/lightpanda-io/browser)** - Headless browser written in Zig with instant startup and a fraction of Chromium's memory footprint, built for CDP automation and AI agent web tasks. `Zig` `headless` `token-lean` `source-checked`
- **[Moli](https://github.com/lexmount/moli)** - Lightweight Rust headless browser runtime optimized for fast page loading, DOM serialization, and deterministic agent navigation. `Rust` `headless` `token-lean`
- **[Obscura](https://github.com/h4ckf0r0day/obscura)** - Headless web engine built in Rust for structured document extraction and automated web workflow verification in agent pipelines. `Rust` `json` `headless`
- **[OpenCLI](https://github.com/jackwener/OpenCLI)** - Turns web applications into declarative CLI subcommands with structured JSON outputs so coding agents interact via commands rather than raw DOM clicks. `JS` `json` `non-interactive` `source-checked`
- **[OpenSERP](https://github.com/karust/openserp)** - Self-hosted multi-engine search CLI returning normalized JSON results across major search engines for agent research workflows. `Go` `json` `headless`
- **[shot-scraper](https://github.com/simonw/shot-scraper)** - Playwright-backed CLI for automated web screenshots, accessibility tree dumps, and JavaScript DOM evaluations returned directly as structured JSON. `Python` `json` `headless`
- **[Trafilatura](https://github.com/adbar/trafilatura)** - Extracts clean main-body Markdown, JSON, or XML from noisy HTML pages while stripping navigation boilerplate, ads, and script clutter. `Python` `json` `token-lean`
- **[xh](https://github.com/ducaale/xh)** - Fast Rust HTTP client with intuitive JSON body shorthand, predictable non-TTY stdout behavior, and --check-status exit codes for API probing. `Rust` `json` `non-interactive` `source-checked`

## Git、并行 Worktree 与代码托管流

*面向多个并行 Coding Agent 的工作树隔离、无冲突暂存回退（jj undo）与字段级代码托管 CLI。*

- **[Difftastic](https://github.com/Wilfred/difftastic)** - Tree-sitter structural diff CLI that compares code by syntax tree rather than line wrapping, isolating real semantic changes for review agents. `Rust` `json` `non-interactive` `source-checked`
- **[GitHub CLI](https://github.com/cli/cli)** - Reference standard for agentic CLIs: pairs --json field masks with built-in --jq filtering across PRs, issues, workflow runs, and REST/GraphQL APIs. `gh` `Go` `json` `non-interactive` `source-checked`
- **[GitLab CLI](https://gitlab.com/gitlab-org/cli)** - Official GitLab command-line tool supporting --output json merge request inspection, CI pipeline log retrieval, and non-interactive release automation. `glab` `Go` `json` `non-interactive`
- **[Jujutsu (jj)](https://github.com/jj-vcs/jj)** - Git-compatible VCS where the working copy is automatically a commit, rebase conflicts never block commands, and every action is reversible via jj undo. `jj` `Rust` `non-interactive` `dry-run`
- **[parallel-code](https://github.com/johannesjo/parallel-code)** - Spawns isolated Git worktrees for concurrent Claude Code, Codex, and Copilot runs and aggregates per-branch diffs for side-by-side comparison. `TS` `non-interactive` `headless`
- **[Worktrunk](https://github.com/max-sixty/worktrunk)** - Git worktree lifecycle CLI purpose-built for parallel AI coding agent sessions, automating branch provisioning, hook setup, and clean teardown. `wt` `Rust` `json` `non-interactive` `source-checked`
- **[wtp (Worktree Plus)](https://github.com/satococoa/wtp)** - Automates Git worktree creation, upstream branch tracking, and environment file copying when dispatching isolated agent tasks. `Go` `non-interactive` `single-binary` `source-checked`

## CI/CD、云平台与 DevOps 运维

*提供构建队列关联、百 MB 日志有界切片、本地容器化流水线复现与 JSON 部署状态输出。*

- **[act](https://github.com/nektos/act)** - Executes GitHub Actions workflows locally inside Docker containers so coding agents can verify CI changes before pushing commits. `Go` `non-interactive` `dry-run`
- **[Cloudflare Wrangler](https://github.com/cloudflare/workers-sdk)** - Official CLI for developing, dry-run validating, deploying, and tailing structured JSON logs across Cloudflare Workers, D1, R2, and KV. `wrangler` `TS` `json` `non-interactive`
- **[Dagger](https://github.com/dagger/dagger)** - Containerized programmable CI/CD engine that runs identical build and test DAGs locally and in CI with caching and structured telemetry. `Go` `json` `non-interactive`
- **[flyctl](https://github.com/superfly/flyctl)** - Fly.io deployment and machine management CLI offering --json status outputs, non-interactive app releases, and ephemeral sandbox machines. `Go` `json` `non-interactive` `source-checked`
- **[JOps for Jenkins](https://github.com/PerrinYong/jops-for-jenkins)** - Agent-first Go CLI and multi-runtime SKILL.md for Jenkins CI/CD: correlates queued builds, diagnoses stage/test failures, diffs job XML, and verifies artifacts. `Go` `json` `non-interactive` `source-checked`
- **[Railway CLI](https://github.com/railwayapp/cli)** - Deploys services, inspects environment variables, and streams build or runtime logs with --json formatting for full-stack agent deployments. `Rust` `json` `non-interactive` `source-checked`
- **[Revyl CLI](https://github.com/RevylAI/revyl-cli)** - Provisions cloud iOS simulators and Android emulators from the terminal so coding agents can build, install, and verify mobile apps headlessly. `Go` `json` `headless` `source-checked`
- **[Stern](https://github.com/stern/stern)** - Tails logs across multiple Kubernetes pods and containers by regex or label selector with --output json and bounded time windows. `Go` `json` `non-interactive`
- **[Vercel CLI](https://github.com/vercel/vercel)** - Builds, deploys, and inspects preview environments non-interactively via --yes, returning deterministic preview URLs for downstream E2E agent checks. `TS` `json` `non-interactive` `source-checked`
- **[Zipline CLI](https://zipline.fast/docs/for-agents)** - Reads failed GitHub Actions runs on Zipline runners from the terminal: searches job logs, reruns failed jobs and waits for the result, with --json on every command and documented exit codes. `Rust` `json` `non-interactive`

## 数据库、Office 文档、工作区与结构化数据

*免桌面 GUI 直接编辑 Office 文档、查询 CSV/Parquet/SQLite、全文检索大数据集与 Schema 演进。*

- **[Atlas](https://github.com/ariga/atlas)** - Declarative database schema management CLI supporting schema inspection, migration linting, --dry-run plans, and custom JSON template formatting. `Go` `json` `non-interactive` `source-checked`
- **[DuckDB CLI](https://github.com/duckdb/duckdb)** - In-process SQL OLAP binary that queries local or remote Parquet, CSV, JSON, and SQLite files directly in one-liners with -json and -markdown modes. `C++` `json` `non-interactive` `source-checked`
- **[Google Workspace CLI](https://github.com/googleworkspace/cli)** - Discovery-driven CLI for Gmail, Drive, Docs, Sheets, and Calendar emitting structured JSON payloads with --dry-run support and bundled SKILL.md recipes. `gws` `Rust` `json` `non-interactive` `source-checked`
- **[jq](https://github.com/jqlang/jq)** - Zero-overhead JSON stream processor that lets agents slice, reshape, and aggregate exact fields before data enters the LLM context window. `C` `json` `non-interactive`
- **[Leviathan](https://github.com/elstongun/leviathan)** - Single-binary full-text search index over JSONL, CSV, and SQLite exports returning compact source-cited result cards instead of grepping raw datasets. `Rust` `token-lean` `non-interactive` `source-checked`
- **[Neon CLI](https://github.com/neondatabase/neonctl)** - Creates and tears down instant copy-on-write Postgres database branches with --output json so coding agents can test migrations in isolation. `neonctl` `TS` `json` `non-interactive`
- **[OfficeCLI](https://github.com/iOfficeAI/OfficeCLI)** - Headless Office document engine built for AI agents to inspect, edit, query, and validate Word, Excel, and PowerPoint files without desktop GUI apps. `C#` `json` `non-interactive` `source-checked`
- **[qsv](https://github.com/dathere/qsv)** - High-speed tabular CSV/TSV data-wrangling CLI featuring deterministic stats, schema inference, SQL querying, and JSON metadata summaries. `Rust` `json` `non-interactive`
- **[sqlite-utils](https://github.com/simonw/sqlite-utils)** - Ergonomic CLI for inspecting SQLite schemas, upserting JSON/CSV streams, running full-text searches, and exporting compact JSON rows. `Python` `json` `non-interactive` `source-checked`
- **[Supabase CLI](https://github.com/supabase/cli)** - Manages local Postgres stacks, TypeScript type generation, database diffs, and Edge Function deployments with machine-readable --output json flags. `Go` `json` `non-interactive` `source-checked`
- **[yq](https://github.com/mikefarah/yq)** - Portable jq-style processor for YAML, JSON, TOML, XML, and INI configuration files enabling deterministic in-place config mutations without formatting drift. `Go` `json` `non-interactive` `source-checked`

## 无头 3D、排版、架构图与视觉审计引擎

*带快照回滚的无头三维建模内核、毫秒级可编程排版、声明式架构图编译与多视口视觉审计。*

- **[Baku](https://github.com/anomalyco/baku)** - Warm-daemon headless Blender CLI evaluating confined scene scripts with exact snapshots, deterministic rollback, and bundled agent skill definitions. `Rust` `headless` `dry-run`
- **[Bonedry](https://github.com/wrong-nebula/bonedry)** - Pure-Rust headless skeletal rigging, inverse kinematics, and procedural animation engine built for programmatic consumption by AI agents. `Rust` `headless` `non-interactive` `source-checked`
- **[D2](https://github.com/d2lang/d2)** - Declarative diagram scripting CLI that compiles concise text topology definitions into deterministic SVG, PNG, or PDF architecture diagrams. `Go` `headless` `non-interactive` `source-checked`
- **[mermaid-cli](https://github.com/mermaid-js/mermaid-cli)** - Compiles Mermaid Markdown blocks into validated SVG, PNG, or PDF artifacts from non-interactive agent documentation pipelines. `mmdc` `JS` `headless` `non-interactive` `source-checked`
- **[Multiplane](https://github.com/LBEILC/Multiplane)** - Local headless HTML-to-video rendering CLI where AI agents compose motion graphics as plain web pages driven by declarative JSON shot manifests. `JS` `json` `headless` `source-checked`
- **[OrkasVideoStudio](https://github.com/Orkas-AI/Orkas-VideoStudio)** - Headless video editing CLI a coding agent can use to trim and join local footage, add captions, and render MP4s, with JSON results on stdout. `ovs` `TS` `json` `non-interactive` `source-checked`
- **[Sculta](https://github.com/wrong-nebula/sculta)** - 1.2 MB pure-Rust 3D modeling engine for AI agents featuring compact Sculta-Pipe syntax, watertight manifold checks, automatic transactional rollback, and GLB/STEP export. `Rust` `json` `headless` `source-checked`
- **[TabRetake](https://github.com/gnawbit/tabretake)** - Replay web app walkthroughs with preview --headless --json so coding agents can check browser steps after UI changes before rendering README GIFs and MP4 videos. `JS` `json` `non-interactive`
- **[Typst](https://github.com/typst/typst)** - Millisecond document typesetting CLI with clean markup and clear compiler error spans, replacing multi-pass LaTeX logs for agent-authored PDFs. `Rust` `headless` `non-interactive` `source-checked`

## 静态验证、基准测试、安全与审计

*输出 --json 与 --sarif 的静态规则扫描、统计级性能基准测试以及 SKILL.md 安全审计门禁。*

- **[actionlint](https://github.com/rhysd/actionlint)** - Static checker for GitHub Actions workflows with -format '{{json .}}' output that catches expression type errors and invalid runner keys pre-push. `Go` `json` `non-interactive` `source-checked`
- **[Biome](https://github.com/biomejs/biome)** - Unified web formatter and linter emitting --reporter=json diagnostics in milliseconds for tight TypeScript, JavaScript, and CSS agent edit loops. `Rust` `json` `non-interactive` `source-checked`
- **[Fallow](https://github.com/fallow-rs/fallow)** - Rust static analyzer that detects dead code, unused exports, and orphaned files across TypeScript and JavaScript repositories after large agent refactors. `Rust` `json` `non-interactive` `source-checked`
- **[fast-anything](https://github.com/EL4CTEO/fast-anything)** - Profiles performance bottlenecks, tests candidate optimizations inside an isolated copy, and produces reproducible timing proof diffs. `Rust` `json` `non-interactive` `source-checked`
- **[Gitleaks](https://github.com/gitleaks/gitleaks)** - Scans working trees and Git commit history for hardcoded secrets with SARIF/JSON reports to block accidental credential leaks by autonomous agents. `Go` `json` `non-interactive` `source-checked`
- **[Hurl](https://github.com/Orange-OpenSource/hurl)** - Runs chained HTTP requests and response assertions defined in concise plain-text files, giving agents deterministic API integration verification. `Rust` `json` `non-interactive` `source-checked`
- **[hyperfine](https://github.com/sharkdp/hyperfine)** - Statistical command-line benchmark runner with warmup passes, cache-clearing hooks, and --export-json timing reports to prove performance gains. `Rust` `json` `non-interactive` `source-checked`
- **[jscpd](https://github.com/kucherenko/jscpd)** - Detects copy-pasted duplicate code blocks across 220+ languages with JSON and SARIF reporters to curb clone bloat in AI-authored pull requests. `Rust/TS` `json` `non-interactive` `source-checked`
- **[Promptfoo](https://github.com/promptfoo/promptfoo)** - Local-first evaluation and red-teaming CLI for testing prompts, agent tool-call trajectories, and regression matrices with JSON/CI exit gates. `TS` `json` `non-interactive` `source-checked`
- **[Ruff](https://github.com/astral-sh/ruff)** - Sub-100ms Python linter and formatter supporting --output-format json and --diff so coding agents self-correct imports, types, and style in one pass. `Rust` `json` `non-interactive` `benchmarked`
- **[Semgrep](https://github.com/semgrep/semgrep)** - Syntax-aware multi-language static analysis CLI outputting --json and --sarif findings with --autofix --dryrun patch previews for deterministic code checks. `Python` `json` `dry-run` `source-checked`
- **[ShellCheck](https://github.com/koalaman/shellcheck)** - Static analysis CLI with --format=json that catches quoting bugs, word-splitting traps, and unsafe shell constructs in agent-generated scripts. `Haskell` `json` `non-interactive` `source-checked`
- **[SkillSpector](https://github.com/NVIDIA/SkillSpector)** - NVIDIA's hybrid AST, YARA, and semantic security scanner CLI (with SARIF output) that audits SKILL.md packages for prompt injection and data exfiltration. `Python` `json` `non-interactive` `source-checked`
- **[Trivy](https://github.com/aquasecurity/trivy)** - Comprehensive security scanner CLI producing JSON, CycloneDX, and SARIF reports across filesystems, lockfiles, containers, and IaC configs. `Go` `json` `non-interactive` `source-checked`

## 规范与 Agent-First CLI 设计指南

*定义跨宿主按需技能封装（SKILL.md）、仓库指令（AGENTS.md）、llms.txt 与现代命令行契约。*

- **[Agent Skills Specification (SKILL.md)](https://agentskills.io/home)** - Open portable format for packaging domain instructions, CLI invocation invariants, and helper scripts loaded on demand by coding agents. `skill-md`
- **[AGENTS.md Specification](https://github.com/agentsmd/agents.md)** - Repository-level convention providing coding agents with exact build, test, lint, and architectural boundary commands alongside human READMEs. `token-lean`
- **[Command Line Interface Guidelines (clig.dev)](https://github.com/cli-guidelines/cli-guidelines)** - Foundational guide covering Unix stdout/stderr separation, --json flags, environment variables, no-TTY detection, and predictable exit codes. `non-interactive`
- **[llms.txt Specification](https://github.com/AnswerDotAI/llms-txt)** - Standardizes /llms.txt Markdown index files so CLI fetchers and coding agents retrieve concise documentation maps without HTML clutter. `token-lean`

<details>
<summary><strong>开箱即用命令速查（62 条经上游文档/样本实核）</strong></summary>

| 工具 | 核验等级 | 可复制示例命令（取自上游文档或本仓样本） |
| :--- | :--- | :--- |
| **agnix** | `source-checked` | `agnix .` |
| **jc (JSON Convert)** | `source-checked` | `jc dig example.com \| jq -r '.[].answer[].data'` |
| **llm** | `source-checked` | `llm "extract text" -a scanned-document.jpg` |
| **MCPorter** | `source-checked` | `npx mcporter list https://mcp.context7.com/mcp --brief` |
| **Ratchet** | `source-checked` | `ratchet lint` |
| **rtk (Rust Token Killer)** | `source-checked` | `rtk init -g --agent claude` |
| **skills (Vercel Labs)** | `source-checked` | `npx skills add vercel-labs/agent-skills --skill web-design-guidelines -a claude-code` |
| **TokenJuice** | `source-checked` | `tokenjuice wrap -- git status` |
| **ast-grep** | `source-checked` | `ast-grep --pattern 'var code = $PATTERN' --rewrite 'let code = new $PATTERN' --lang ts` |
| **code-review-graph** | `source-checked` | `code-review-graph build` |
| **code2prompt** | `source-checked` | `code2prompt path/to/project --output-file prompt.txt` |
| **fd** | `source-checked` | `fd -e h -e cpp -x clang-format -i` |
| **Repomix** | `source-checked` | `repomix --include "src/**/*.ts,**/*.md"` |
| **ripgrep** | `source-checked` | `rg --json pattern` |
| **ripwire** | `source-checked` | `ripwire . --test-gate` |
| **roam-code** | `source-checked` | `roam --json impact calculate_total` |
| **Tokei** | `source-checked` | `tokei ./foo --output json` |
| **agent-browser** | `source-checked` | `npx agent-browser open example.com` |
| **agent-desktop** | `source-checked` | `agent-desktop snapshot --app Finder -i` |
| **browser-control** | `source-checked` | `browser-control snapshot` |
| **Firecrawl CLI** | `source-checked` | `firecrawl search "..." --jsonl --select title,url` |
| **Lightpanda** | `source-checked` | `./lightpanda run session.js` |
| **OpenCLI** | `source-checked` | `opencli list --site github` |
| **xh** | `source-checked` | `xh --check-status https://example.com` |
| **Difftastic** | `source-checked` | `difft --check-only --exit-code before.js after.js` |
| **GitHub CLI** | `source-checked` | `gh pr list --limit 20 --json number,title,state --jq '.[]'` |
| **Worktrunk** | `source-checked` | `wt switch -x claude -c feature-c -- 'Write tests for the API'` |
| **wtp (Worktree Plus)** | `source-checked` | `wtp add -b feature/new-feature --exec "npm test"` |
| **flyctl** | `source-checked` | `fly deploy` |
| **JOps for Jenkins** | `source-checked` | `jops run find --param BRANCH=main --param VERSION=1.2.0 team/app` |
| **Railway CLI** | `source-checked` | `railway code --railway --connection-json` |
| **Revyl CLI** | `source-checked` | `revyl auth status --json` |
| **Vercel CLI** | `source-checked` | `vercel upgrade --dry-run --json` |
| **Atlas** | `source-checked` | `atlas schema inspect -u "postgres://localhost:5432/mydb"` |
| **DuckDB CLI** | `source-checked` | `duckdb -json -c "SELECT * FROM 'data.parquet' LIMIT 10"` |
| **Google Workspace CLI** | `source-checked` | `gws drive files list --params '{"pageSize": 5}'` |
| **Leviathan** | `source-checked` | `leviathan search -g acme "sso login loop after password reset"` |
| **OfficeCLI** | `source-checked` | `officecli get deck.pptx '/slide[1]/shape[1]' --json` |
| **sqlite-utils** | `source-checked` | `sqlite-utils tables dogs.db --counts` |
| **Supabase CLI** | `source-checked` | `supabase db diff` |
| **yq** | `source-checked` | `yq '.a.b[0].c' file.yaml` |
| **Bonedry** | `source-checked` | `./target/release/bonedry eval --out examples/forma_planner/arm.puffer.py examples/forma_planner/arm_rl.bd` |
| **D2** | `source-checked` | `d2 validate hello.d2 --json` |
| **mermaid-cli** | `source-checked` | `mmdc -i input.mmd -o output.svg` |
| **Multiplane** | `source-checked` | `npx multiplane render examples/alpha.html --format webm --alpha` |
| **OrkasVideoStudio** | `source-checked` | `ovs doctor` |
| **Sculta** | `source-checked` | `sculta eval --out part.glb part.sculta` |
| **Typst** | `source-checked` | `typst compile path/to/source.typ path/to/output.pdf` |
| **actionlint** | `source-checked` | `actionlint -format '{{json .}}'` |
| **Biome** | `source-checked` | `npx @biomejs/biome ci` |
| **Fallow** | `source-checked` | `npx fallow fix --dry-run` |
| **fast-anything** | `source-checked` | `fast-anything scan --script bench` |
| **Gitleaks** | `source-checked` | `gitleaks dir ~/leaky-repo/ --report-path report.json --report-format json` |
| **Hurl** | `source-checked` | `hurl --test integration/*.hurl` |
| **hyperfine** | `source-checked` | `hyperfine --runs 5 'sleep 0.3'` |
| **jscpd** | `source-checked` | `jscpd --reporters ai /path/to/source` |
| **Promptfoo** | `source-checked` | `promptfoo eval` |
| **Ruff** | `benchmarked` | `ruff check --output-format json --select F401,F821 -` |
| **Semgrep** | `source-checked` | `semgrep -e '$X == $X' --lang=py path/to/src` |
| **ShellCheck** | `source-checked` | `shellcheck myscripts/*.sh` |
| **SkillSpector** | `source-checked` | `skillspector scan /scan --no-llm` |
| **Trivy** | `source-checked` | `trivy fs --scanners vuln,secret,misconfig myproject/` |

</details>

---

## Agent Skill 安装与 `llms.txt` 索引

支持一键安装为按需触发的 Agent Skill、单请求拉取纯文本 `llms.txt`，或在 **[在线交互目录](https://perrinyong.github.io/awesome-cli-for-agents/)** 按 `--json`、`headless`、`Rust/Go` 实时组合过滤（输出压缩实测见 [`benchmarks/RESULTS.md`](benchmarks/RESULTS.md)）：

```bash
# 一键安装为按需选型 Agent Skill（支持 Claude Code / Codex / Cursor / OpenCode / Gemini CLI / Pi）
npx skills add PerrinYong/awesome-cli-for-agents

# 或由编程 Agent 单次请求直接拉取紧凑索引
curl -sL https://raw.githubusercontent.com/PerrinYong/awesome-cli-for-agents/main/llms.txt
```

### 为什么在本地研发内循环优先用 Agent-First CLI（+ `SKILL.md`）？

| 对比维度 | Agent-First CLI（+ `SKILL.md`） | 多工具 MCP Server |
| :--- | :--- | :--- |
| **空闲常驻上下文开销** | 按需读取 `--help` 或 `SKILL.md` frontmatter（取决于技能体积） | 全量预加载时很高（例如 Anthropic 公开案例中 5 个 Server / 58 工具约 55k Tokens）；启用按需 Tool Search 后可显著降低 |
| **组合与过滤能力** | 原生 Unix 管道（`jq`、`rg`、`duckdb`）、临时文件与退出码 | 独立 JSON-RPC 调用，支持服务端预过滤减少中间载荷回传 |
| **最佳适用场景** | 本地与容器研发内循环（代码检索、Git、构建排障、浏览器、数据与静态分析） | 企业外部 SaaS 集成（无 Shell 客户端、多租户 OAuth 与集中审计网关） |

### 避免 JSON 输出膨胀的四项设计检查（Projection & Caps）

未筛选的原始 JSON 往往比普通文本**更费 Token**（如本仓 [Ruff `0.17.8` 离线样本](benchmarks/RESULTS.md)：原始 JSON `9,034 B`、全文 `4,414 B`，而筛选 5 个字段后降至 `1,521 B`）。选型或构建 Agent-First CLI 时建议优先核查：

- **字段投影**：支持 `--select`、`--json f1,f2` 或 `--jq`，只回传当前步骤所需的字段。
- **硬上限与截断标记**：提供 `--limit`、`--max-bytes` 或 `--tail N`，并在截断时给出显式标记或分页游标。
- **摘要模式**：大测试集默认输出简洁汇总，长列表支持 `--jsonl` 流式筛选。
- **输出分离与退出码**：结构化数据走 stdout，提示走 stderr，退出码确定可判。

## 30 秒提交新工具、联合策展人招募与反向徽章

- **免改代码 30 秒提名**：**[填写 Submit CLI 表单](https://github.com/PerrinYong/awesome-cli-for-agents/issues/new?template=submit-cli.yml)**，GitHub Action 机器人会自动验活仓库、按字母序更新 `data/catalog.json` 并生成合规 PR。
- **认领待补空白清单**：欢迎查看 **[`good first issue` 工具征集单](https://github.com/PerrinYong/awesome-cli-for-agents/issues?q=is%3Aopen+is%3Aissue+label%3A%22good+first+issue%22)** 或直接按 [CONTRIBUTING.md](CONTRIBUTING.md) 提交 PR。
- **九大工作流联合策展人（Category Co-Curators）**：在任一分类贡献或参与审校 2 款以上优质工具的开发者，欢迎加入联合策展人署名墙（详见 [CONTRIBUTING.md](CONTRIBUTING.md#category-co-curators)）。
- **收录反向徽章**：已被本目录收录的项目拥有独立高亮分享链接（`https://perrinyong.github.io/awesome-cli-for-agents/#tool-<name>`），欢迎在项目 README 顶部挂载徽章：

```markdown
[![Mentioned in Awesome CLI for Agents](https://awesome.re/mentioned-badge.svg)](https://github.com/PerrinYong/awesome-cli-for-agents)
```

## 许可协议

采用 [CC0 1.0 Universal](LICENSE) 公共领域协议开源，由 [Perrin Yong](https://perrinyong.com/)（[`@PerrinYong`](https://github.com/PerrinYong)）与社区贡献者共同维护。如果本目录帮你省下了上下文 Token 或选型时间，欢迎点亮 ⭐ **[Star](https://github.com/PerrinYong/awesome-cli-for-agents)** 支持。
