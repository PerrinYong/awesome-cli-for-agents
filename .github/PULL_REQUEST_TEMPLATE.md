## Summary

- **Tool Name**:
- **Repository / Official URL**:
- **Target Category**:
- **Primary Binary / Command**:

## Agent-First Ergonomics Verification

Please confirm which agent-ergonomic capabilities this CLI provides (check at least two):

- [ ] **Structured Output** (`--json`, NDJSON, SARIF, or deterministic machine output)
- [ ] **Non-Interactive** (Runs unattended in non-TTY agent shells via flags/env without blocking prompts or pagers)
- [ ] **Token-Lean** (Field selectors, output compression, compact snapshots, or progressive `--help` / `SKILL.md`)
- [ ] **Safe / Idempotent** (`--dry-run`, read-only audit mode, transactional rollback, or semantic exit codes)
- [ ] **Headless** (Operates without launching a heavy desktop GUI runtime)

## Checklist

- [ ] This tool is a **CLI/headless engine invoked by agents** (not a coding agent runtime itself, and not an anti-bot/CAPTCHA bypass tool).
- [ ] Added to `data/catalog.json` in **alphabetical order** within its category, with a neutral, factual description (55–230 chars, no marketing superlatives).
- [ ] Ran `python3 scripts/build.py` and `python3 scripts/build.py --check` locally (`README.md` and `llms.txt` are updated).
- [ ] **Affiliation Disclosure**: (State whether you are an author/maintainer or an independent user — maintainer submissions are welcome!)
