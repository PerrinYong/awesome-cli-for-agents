# AGENTS.md

Repository contract for AI coding agents and maintainers working on `PerrinYong/awesome-cli-for-agents`.

This repository curates **command-line tools, headless micro-engines, shell output compressors, and open specifications that AI coding agents invoke** (never coding-agent runtimes themselves). Every change should optimize for **signal over volume**: a smaller, trustworthy, hands-on-verified directory beats a bloated list of unchecked links.

## 1. Source of Truth & Generated Files

Edit source files only; never hand-edit generated outputs:

- **Source files**:
  - `data/catalog.json` — canonical catalog entries (sorted alphabetically by `name` within each category)
  - `data/evaluations.json` — real local hands-on trial records (`C` score, command, version, exit code, measured summary)
  - `evaluation/` — continuously iterated natural-language CLI evaluation engineering rules, calibration anchors, 3-probe sandbox protocol, and 8-class pitfall taxonomy (`README.md`, `01-scoring-standards-and-rubric-deep-dive.md`, `02-admission-lifecycle-and-sandbox-protocol.md`, `03-pitfall-taxonomy-and-criteria-changelog.md`)
  - `scripts/build.py` — generator & CI validator (including `catalog.json` <-> `evaluations.json` sync gate)
  - `scripts/audit_github_metadata.py` — batched GraphQL catalog & pre-admission candidate auditor (`--deep-tests` recursive test discovery)
  - `scripts/trial_runner.py` — disposable `%TEMP%` sandbox CLI trial runner & `o200k_base` token/pitfall analyzer
  - `scripts/score_catalog.py` — Rubric v1.3 scorer generating `EVALUATIONS.md` and `data/scorecard.json`
  - `scripts/catalog_stats.py` — coverage, `score_c` distribution, pitfall telemetry & CI coverage ratchet
  - `scripts/recommend_cli.py` — English/Chinese task router, `--for-repo` stack advisor & `--compare` disambiguator
  - `scripts/check_catalog_health.py` — link, HTTP redirect (`301`/`308`), and archived-repo checker
  - `benchmarks/` & `tests/` — reproducible `o200k_base` fixtures and automated unit tests
  - `CONTRIBUTING.md`, `RUBRIC.md`, `TESTING_PLAN.md`
- **Generated files (rebuilt by scripts; CI enforces exact sync)**:
  - `data/scorecard.json`, `EVALUATIONS.md`, `README.md`, `README.zh-CN.md`, `FOR_AGENTS.md` (first-class guide for external visiting & plugin-discovery agents), `SKILL.md`, `skills/cli-for-agents/SKILL.md`, `skills/cli-for-agents/references/catalog.txt`, `llms.txt`, `docs/index.html`, `docs/llms.txt`, `docs/for-agents.md`, `docs/catalog.json`, `docs/scorecard.json`, `docs/feed.xml`, `docs/sitemap.xml`, `docs/robots.txt`

Note on `SKILL.md` naming: `scripts/build.py` intentionally sets `name: awesome-cli-for-agents` in root `SKILL.md` and `name: cli-for-agents` in `skills/cli-for-agents/SKILL.md` so each matches its parent directory under `agnix` validation.

## 2. Quality, Honesty & Evidence Rules

1. **Zero invented scores or runtime claims**:
   - Unrun tools MUST stay `untested` in `EVALUATIONS.md`. Never estimate score `C`.
   - `--version` or `--help` checks alone do NOT qualify as a hands-on trial.
   - Testing a language binding (for example, a Python package API) does NOT count as testing the standalone CLI binary.
2. **Accurate three-tier evidence labels**:
   - `link-checked` — upstream URL checked only (no `example` command allowed).
   - `source-checked` — `example` verified against upstream README, source, `--help`, or real execution.
   - `benchmarked` — reproducible fixture and measurement script checked into `benchmarks/`.
3. **Verify upstream code & licenses directly**:
   - Do not rely solely on GitHub's SPDX API (`NOASSERTION`/`NONE` often hides dual licenses, `COPYING`, or `package.json` licenses) or top-level `tests/` folder presence (Rust/Go/TS monorepos often keep nested tests under `crates/`, `cmd/`, or `src/`). Inspect actual license files and recursive trees before downgrading or removing an entry.
4. **Disclose maintainer relationships**:
   - Maintainer-authored tools (such as `JOps for Jenkins` / `jops`) remain transparently labeled `(maintainer's project)` in generated READMEs and receive zero special ranking or scoring boosts.
   - Do not re-add previously excluded off-scope projects (`ProfileCraft`, `Agentkit`, `Mergestorm CLI`) unless their scope and maturity materially change.
5. **No secrets or local private data**:
   - Never commit API keys, credentials, private URLs, local usernames, or internal logs.

## 3. Scope, Curation & 6-Gate Admission Pipeline

- **Out of scope (reject or remove)**:
  1. CLI coding agents themselves (Claude Code, Codex CLI, OpenCode, Aider, Goose, etc.).
  2. Anti-bot, CAPTCHA, or access-control bypass utilities.
  3. Interactive-only TUIs lacking non-interactive flags or machine-readable stdout.
  4. Archived, dead-link, empty-wrapper, or unlicensed repositories.
  5. Thin single-vendor SaaS, chatbot-admin, or credit-gated hosted wrappers with minimal adoption or no local utility.
  6. Redundant entries that duplicate a stronger, better-maintained tool already in the catalog without a distinct user scenario.
- **6-gate admission pipeline (for new discoveries)**:
  1. Discover from `[Wanted CLIs]` issues (`#1`, `#2`, `#3`, `#6`), community PRs, and upstream releases.
  2. Check scope boundary.
  3. Deduplicate against existing entries.
  4. Audit live GitHub metadata, license text, maintenance cadence, and test suites.
  5. Execute the real binary/package in an isolated temporary directory (never polluting host `PATH` or committing temp files); capture version, exit code, latency, `o200k_base` byte/token counts, and caveats. Target **`A + B >= 55` and `C >= 25`** (document rare platform-specific exceptions in `TESTING_PLAN.md`).
  6. Write scenario-first bilingual prose (`description` + `description_zh`), add the trial to `data/evaluations.json`, and log removals/deferrals transparently in `EVALUATIONS.md` or `TESTING_PLAN.md`.

## 4. Prose & Scenario-First Style Rules

Enforced by `scripts/build.py --check` and editorial review:

- Write both `description` (English) and `description_zh` (Chinese) from the **user / agent scenario perspective** (*when you need X, what concrete problem does this solve?*), not as dry flag dumps.
- `description` must be **55–230 characters**, end with a period, and contain **no** exclamation marks (`!`), **no** em-dashes (`—`), and **no** promotional terms (`game-changing`, `revolutionary`, `seamless`, `ultimate`, `supercharge`, `blazing-fast`, `unlock`, `empower`, `delve`, `next-gen`).
- Keep `example` single-line, `<= 180` characters, and read-only by default where possible.
- Preserve deterministic sorting by `name` (case-insensitive) via `python3 scripts/build.py --sort`.

## 5. Required Verification Commands

Run these before every commit/PR (replace `python3` with `python` on Windows):

```bash
# 1. Normalize catalog sorting first, then audit GitHub metadata & regenerate EVALUATIONS.md + data/scorecard.json
python3 scripts/build.py --sort
python3 scripts/audit_github_metadata.py --catalog data/catalog.json --out <temp_dir>/audit.json
python3 scripts/score_catalog.py --raw <temp_dir>/audit.json --evals data/evaluations.json --report EVALUATIONS.md --scorecard data/scorecard.json

# 2. Rebuild READMEs, FOR_AGENTS.md, SKILL.md, llms.txt, and docs/ (including docs/scorecard.json)
python3 scripts/build.py

# 3. Refresh benchmark tables and validate schema, sorting, prose rules, eval sync & generated file sync
python3 benchmarks/measure_cli_compaction.py
python3 scripts/build.py --check
python3 scripts/catalog_stats.py --verify-evals-sync --min-tested-pct 70

# 4. Run benchmark fixture & evaluation toolkit unit tests
python3 -m unittest discover -s benchmarks
python3 -m unittest discover -s tests

# 5. Validate skill/plugin metadata (must report 0 errors, 0 warnings)
uvx agnix .

# 6. Periodically verify live links, redirects, and archive status (write report outside repo)
python3 scripts/check_catalog_health.py --report <temp_dir>/health.md
```

On Windows CI/local shells, also run `bash tests/test_ruff_recipe.sh` when touching `SKILL.md` recipes or `tests/`.

After pushing to `main`, confirm all GitHub Actions checks succeed for the full 40-character commit SHA (`Validate Catalog & Generated Files`, `HOL Plugin Scanner`, `Welcome Merged CLI & Share Card`, `pages build and deployment`).

## 6. Known Platform & Tool Gotchas

- On Windows, use `shutil.which("npx") or "npx"` from Python (`npx` resolves to `npx.cmd`), extract `.msi` installers with `msiexec /a <file.msi> /qn TARGETDIR=<tmp>`, and pass the full 40-char SHA to `gh run list --commit`.
- Document real CLI quirks discovered during trials rather than hiding them (for example: `xh --ignore-stdin`, `Semgrep --error`, `Trivy --exit-code 1`, `code2prompt v5 --token-map`, `Leviathan v0.3.0` removing `-g`, `ProjectAtlas` shipping `projectatlas.exe` on Windows, `tflint` cross-drive `--chdir` on Windows, and `jscpd` writing `report/` into cwd without `--output`).
- Never leave temporary trial outputs (`report/`, `.projectatlas/`, downloaded binaries, scratch JSONs) inside the repository working tree.
