# Contributing to Awesome CLI for Agents

Thank you for helping curate `awesome-cli-for-agents`. This repository tracks **command-line tools, headless micro-engines, and structured wrappers that AI coding agents invoke** to inspect, modify, test, and operate real systems.

## Scope Boundary (Read First)

- **In Scope**: CLIs, shell proxies, headless engines, and domain tools designed or exceptionally well-suited for autonomous agents (`Claude Code`, `Codex`, `Cursor`, `OpenCode`, `Gemini CLI`, `Antigravity`, etc.) to execute via shell calls or `SKILL.md` workflows.
- **Out of Scope**:
  1. **CLI coding agents themselves** (e.g., Claude Code, Codex CLI, OpenCode, Aider, Goose). Those belong in lists of coding agents; this list covers the **tools those agents invoke**.
  2. **Anti-bot / CAPTCHA / access-control bypass utilities** or credential-harvesting tools.
  3. **Interactive-only TUIs** that lack non-interactive flags or machine-readable stdout modes, causing unattended agent loops to hang.
  4. **Abandoned, unmaintained, or empty wrapper repositories** without working documentation and an open-source license (or clear public CLI distribution).

## Inclusion Criteria (Agent-First Rubric)

A submitted tool should satisfy **at least two** of the following practical agent ergonomics:

1. **Structured Output (`json`)**: Supports `--json`, `--output json`, NDJSON, SARIF, or deterministic machine-parsable output without ANSI table scraping.
2. **Non-Interactive Execution (`non-interactive`)**: Runs cleanly without TTY prompts, interactive pagers, or blocking spinners via flags (`--yes`, `--no-input`) or environment variables.
3. **Token Discipline (`token-lean`)**: Supports field selectors (`--fields`, `--jq`), compact accessibility/AST snapshots, output compression, or progressive `--help` / `SKILL.md` discovery.
4. **Safety & Rehearsal (`dry-run`)**: Offers `--dry-run`, read-only audit modes, transactional rollbacks, or deterministic non-zero exit codes.
5. **Headless Execution (`headless` / `single-binary`)**: Operates without booting heavy desktop GUI runtimes.

## How to Submit a Pull Request

`README.md` and `llms.txt` are **generated automatically** from `data/catalog.json` using zero-dependency Python 3. Do not edit `README.md` or `llms.txt` by hand.

1. **Edit `data/catalog.json`**:
   - Add your entry under the single best-fitting category in **alphabetical order by `name`** (case-insensitive).
   - Keep `description` factual, concrete, and between **55 and 230 characters**. State what problem an agent solves with the CLI and which flag, protocol, or architecture makes it agent-friendly.
   - Avoid promotional adjectives (`game-changing`, `revolutionary`, `seamless`, `ultimate`, `supercharge`, `blazing-fast`, `unlock`, `empower`) and exclamation marks.
2. **Generate and validate**:
   ```bash
   python3 scripts/build.py
   python3 scripts/build.py --check
   ```
3. **Open a Pull Request**:
   - Submit **one tool per PR** to keep reviews fast and atomic.
   - Disclose in the PR body if you are the author or maintainer of the submitted project (maintainer submissions are welcome when they meet the technical rubric above).
