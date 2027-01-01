#!/usr/bin/env python3
"""Isolated disposable-sandbox CLI trial runner & token/pitfall analyzer.

Executes one or more CLI command variants inside an isolated %TEMP% directory with
closed stdin (`DEVNULL`) and non-interactive environment settings (`CI=1`, `NO_COLOR=1`,
`GIT_PAGER=cat`), measuring:
  - exit codes and median/min wall-clock latency (`ms`)
  - stdout & stderr byte counts and `o200k_base` token counts (`tiktoken` if installed,
    else `~3.8 B/tok` stdlib heuristic, explicitly labeled)
  - byte/token bloat or compaction deltas relative to the baseline command
  - JSON / NDJSON structural validity
  - unattended-agent pitfalls: residual ANSI escape codes, stray working-tree files
    created in `cwd`, and suspected process-environment dumps on stdout.

Example:
  python3 scripts/trial_runner.py --name "ShellCheck" \\
    --fixture-dir benchmarks/fixtures/shellcheck-diagnostics \\
    --cmd "tty=shellcheck -f tty --color=never deploy.sh" \\
    --cmd "gcc=shellcheck -f gcc deploy.sh" \\
    --cmd "json=shellcheck -f json deploy.sh" \\
    --expect-nonzero
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shlex
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
ENV_SENTINEL_KEYS = ("PATH", "PATHEXT", "HOME", "USERPROFILE", "TEMP", "TMP", "CI", "NO_COLOR", "GIT_PAGER")

try:
    import tiktoken  # type: ignore

    _ENC = tiktoken.get_encoding("o200k_base")
    TOKENIZER_NAME = "o200k_base"
except Exception:
    _ENC = None
    TOKENIZER_NAME = "approx_3.8b"


def count_tokens(text: str) -> int:
    if not text:
        return 0
    if _ENC is not None:
        return len(_ENC.encode(text))
    return max(1, round(len(text.encode("utf-8")) / 3.8))


def split_command(cmd_str: str) -> list[str]:
    """Parse a CLI command string portably across POSIX and Windows."""
    parts = shlex.split(cmd_str, posix=(os.name != "nt"))
    if os.name == "nt":
        cleaned = []
        for p in parts:
            if len(p) >= 2 and ((p[0] == '"' and p[-1] == '"') or (p[0] == "'" and p[-1] == "'")):
                cleaned.append(p[1:-1])
            else:
                cleaned.append(p)
        parts = cleaned
    if parts:
        resolved = shutil.which(parts[0])
        if resolved:
            parts[0] = resolved
    return parts


def parse_labeled_spec(spec: str, default_label: str) -> tuple[str, str]:
    if "=" in spec:
        lhs, rhs = spec.split("=", 1)
        if lhs.strip() and re.match(r"^[A-Za-z0-9_.-]+$", lhs.strip()):
            return lhs.strip(), rhs.strip()
    return default_label, spec.strip()


def classify_json_output(text: str) -> str:
    stripped = text.strip()
    if not stripped:
        return "empty"
    if stripped[0] in ("{", "["):
        try:
            json.loads(stripped)
            return "json"
        except Exception:
            pass
    lines = [ln.strip() for ln in stripped.splitlines() if ln.strip()]
    if lines and all(ln.startswith("{") and ln.endswith("}") for ln in lines):
        try:
            for ln in lines:
                json.loads(ln)
            return "ndjson"
        except Exception:
            return "invalid"
    if stripped[0] in ("{", "["):
        return "invalid"
    return "none"


def detect_env_leak(stdout: str) -> bool:
    if len(stdout) < 400:
        return False
    hits = sum(1 for key in ENV_SENTINEL_KEYS if f'"{key}"' in stdout or f"\n{key}=" in stdout)
    return hits >= 4


def snapshot_tree(root: Path) -> set[str]:
    return {p.relative_to(root).as_posix() for p in root.rglob("*")}


def build_sandbox_env() -> dict[str, str]:
    env = os.environ.copy()
    env["CI"] = "1"
    env["NO_COLOR"] = "1"
    env["TERM"] = "dumb"
    env["GIT_PAGER"] = "cat"
    env["PAGER"] = "cat"
    return env


def execute_probe(
    label: str,
    cmd_str: str,
    cwd: Path,
    *,
    runs: int = 1,
    timeout: int = 60,
    use_shell: bool = False,
    env: dict[str, str] | None = None,
) -> dict:
    run_env = env or build_sandbox_env()
    before_files = snapshot_tree(cwd)
    timings_ms: list[float] = []
    last_proc: subprocess.CompletedProcess[str] | None = None

    cmd_arg: str | list[str] = cmd_str if use_shell else split_command(cmd_str)
    for _ in range(max(1, runs)):
        t0 = time.perf_counter()
        last_proc = subprocess.run(
            cmd_arg,
            cwd=str(cwd),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            shell=use_shell,
            env=run_env,
            check=False,
        )
        timings_ms.append((time.perf_counter() - t0) * 1000.0)

    after_files = snapshot_tree(cwd)
    stray = sorted(after_files - before_files)
    # Clean up stray files before next probe so probes don't cross-contaminate
    for rel in sorted(stray, key=len, reverse=True):
        target = cwd / rel
        if target.is_file() or target.is_symlink():
            target.unlink(missing_ok=True)
        elif target.is_dir():
            shutil.rmtree(target, ignore_errors=True)

    assert last_proc is not None
    out = last_proc.stdout or ""
    err = last_proc.stderr or ""
    out_bytes = len(out.encode("utf-8"))
    err_bytes = len(err.encode("utf-8"))
    out_tok = count_tokens(out)
    err_tok = count_tokens(err)

    return {
        "label": label,
        "command": cmd_str,
        "exit_code": last_proc.returncode,
        "runs": max(1, runs),
        "median_ms": round(statistics.median(timings_ms), 1),
        "min_ms": round(min(timings_ms), 1),
        "stdout_bytes": out_bytes,
        "stdout_tokens": out_tok,
        "stderr_bytes": err_bytes,
        "stderr_tokens": err_tok,
        "json_mode": classify_json_output(out),
        "hygiene": {
            "ansi_in_stdout": bool(ANSI_RE.search(out)),
            "ansi_in_stderr": bool(ANSI_RE.search(err)),
            "stray_files_created": stray,
            "env_leak_suspected": detect_env_leak(out),
        },
        "stdout_preview": out[:600],
        "stderr_preview": err[:400],
    }


def run_trial_suite(
    *,
    name: str,
    cmds: list[tuple[str, str]],
    fail_cmds: list[tuple[str, str]] | None = None,
    version_cmd: str | None = None,
    fixture_dir: Path | None = None,
    inline_files: list[tuple[str, str]] | None = None,
    runs: int = 1,
    timeout: int = 60,
    use_shell: bool = False,
    expect_nonzero: bool = False,
    keep_sandbox: bool = False,
) -> dict:
    sandbox = Path(tempfile.mkdtemp(prefix="awesome-cli-trial-"))
    work = sandbox / "work"
    work.mkdir(parents=True, exist_ok=True)
    env = build_sandbox_env()

    try:
        if fixture_dir:
            shutil.copytree(fixture_dir, work, dirs_exist_ok=True)
        for rel_path, content in inline_files or []:
            dest = (work / rel_path).resolve()
            if work.resolve() not in dest.parents and dest != work.resolve():
                raise ValueError(f"Refusing to write outside sandbox: {rel_path}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8", newline="\n")

        version_str = "unknown"
        if version_cmd:
            vp = execute_probe("version", version_cmd, work, runs=1, timeout=timeout, use_shell=use_shell, env=env)
            raw_v = (vp["stdout_preview"] or vp["stderr_preview"]).strip().splitlines()
            version_str = raw_v[0].strip() if raw_v else "unknown"

        probe_results = [
            execute_probe(lbl, cstr, work, runs=runs, timeout=timeout, use_shell=use_shell, env=env)
            for lbl, cstr in cmds
        ]
        if probe_results:
            base_b = probe_results[0]["stdout_bytes"]
            base_t = probe_results[0]["stdout_tokens"]
            for idx, pr in enumerate(probe_results):
                if idx == 0:
                    pr["bytes_vs_baseline_pct"] = 0.0
                    pr["tokens_vs_baseline_pct"] = 0.0
                else:
                    pr["bytes_vs_baseline_pct"] = round(((pr["stdout_bytes"] / base_b) - 1.0) * 100.0, 1) if base_b else None
                    pr["tokens_vs_baseline_pct"] = round(((pr["stdout_tokens"] / base_t) - 1.0) * 100.0, 1) if base_t else None

        fail_results = [
            execute_probe(lbl, cstr, work, runs=1, timeout=timeout, use_shell=use_shell, env=env)
            for lbl, cstr in (fail_cmds or [])
        ]

        warnings: list[str] = []
        for pr in probe_results:
            if not expect_nonzero and pr["exit_code"] != 0:
                warnings.append(f"Probe '{pr['label']}' exited non-zero ({pr['exit_code']}).")
            if "json" in pr["label"].lower() and pr["json_mode"] not in ("json", "ndjson", "empty"):
                warnings.append(f"Probe '{pr['label']}' did not emit valid JSON/NDJSON (`{pr['json_mode']}`).")
            if pr["hygiene"]["ansi_in_stdout"]:
                warnings.append(f"Probe '{pr['label']}' emitted ANSI color codes on stdout despite NO_COLOR=1.")
            if pr["hygiene"]["stray_files_created"]:
                warnings.append(f"Probe '{pr['label']}' created stray files in cwd: {pr['hygiene']['stray_files_created']}.")
            if pr["hygiene"]["env_leak_suspected"]:
                warnings.append(f"Probe '{pr['label']}' appears to dump host environment variables to stdout.")
            if (pr.get("tokens_vs_baseline_pct") or 0.0) > 150.0:
                warnings.append(
                    f"Probe '{pr['label']}' expanded tokens by +{pr['tokens_vs_baseline_pct']}% vs '{probe_results[0]['label']}' (project fields before context)."
                )
        for fr in fail_results:
            if fr["exit_code"] == 0:
                warnings.append(f"Failure probe '{fr['label']}' exited 0 on invalid/broken input (silent-failure pitfall).")

        primary = probe_results[0] if probe_results else {"command": "", "exit_code": 0, "stdout_tokens": 0}
        pitfalls: list[str] = []
        c_exec, c_fid, c_comp = 10, 10, 10

        if any(pr["hygiene"]["ansi_in_stdout"] or pr["hygiene"]["ansi_in_stderr"] for pr in probe_results):
            pitfalls.append("stderr-or-ansi-noise")
            c_exec = max(6, c_exec - 1)
        if any(pr["hygiene"]["stray_files_created"] for pr in probe_results):
            pitfalls.append("cwd-side-effects")
            c_fid = max(6, c_fid - 2)
        if any(pr["hygiene"]["env_leak_suspected"] for pr in probe_results):
            pitfalls.append("env-dump-risk")
            c_comp = max(5, c_comp - 3)
        if any(fr["exit_code"] == 0 for fr in fail_results):
            pitfalls.append("exit-0-on-findings")
            c_exec = max(6, c_exec - 2)
        if any((pr.get("tokens_vs_baseline_pct") or 0.0) > 150.0 for pr in probe_results):
            pitfalls.append("json-or-xml-bloat")
            c_comp = max(6, c_comp - 2)
        elif max((pr["stdout_tokens"] for pr in probe_results), default=0) > 1500:
            pitfalls.append("json-or-xml-bloat")
            c_comp = max(6, c_comp - 2)
        elif max((pr["stdout_tokens"] for pr in probe_results), default=0) > 350:
            c_comp = max(7, c_comp - 1)

        suggested_subs = {"execution": c_exec, "fidelity": c_fid, "compactness": c_comp}
        return {
            "tool": name,
            "date": dt.date.today().isoformat(),
            "version": version_str,
            "tokenizer": TOKENIZER_NAME,
            "sandbox_kept": str(sandbox) if keep_sandbox else None,
            "probes": probe_results,
            "failure_probes": fail_results,
            "warnings": warnings,
            "suggested_c_subscores_review_required": suggested_subs,
            "detected_pitfalls": pitfalls,
            "evaluations_json_draft": {
                name: {
                    "date": dt.date.today().isoformat(),
                    "version": version_str,
                    "command": primary["command"],
                    "exit_code": primary["exit_code"],
                    "score_c": sum(suggested_subs.values()),
                    "subscores": suggested_subs,
                    "pitfalls": pitfalls,
                    "summary": "<REVIEW_SUBSCORES_AND_FILL_MEASURED_SUMMARY>",
                }
            },
        }
    finally:
        if not keep_sandbox:
            shutil.rmtree(sandbox, ignore_errors=True)


def render_markdown(report: dict) -> str:
    lines = [
        f"# Sandbox Trial Report: {report['tool']}",
        "",
        f"- **Date**: `{report['date']}` · **Version**: `{report['version']}` · **Tokenizer**: `{report['tokenizer']}`",
        "",
        "## 1. Output Variants & Token Measurements",
        "",
        "| Probe | Exit | Median `ms` | Stdout Bytes | Stdout Tokens | vs. Baseline (Tok) | Stderr Tok | JSON Mode | Hygiene |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :--- |",
    ]
    for idx, pr in enumerate(report["probes"]):
        delta = "`baseline`" if idx == 0 else (
            f"**{pr['tokens_vs_baseline_pct']:+.1f}%**" if pr["tokens_vs_baseline_pct"] is not None else "n/a"
        )
        hyg_flags = []
        if pr["hygiene"]["ansi_in_stdout"] or pr["hygiene"]["ansi_in_stderr"]:
            hyg_flags.append("ANSI")
        if pr["hygiene"]["stray_files_created"]:
            hyg_flags.append(f"stray:{len(pr['hygiene']['stray_files_created'])}")
        if pr["hygiene"]["env_leak_suspected"]:
            hyg_flags.append("ENV_LEAK")
        hyg_s = ", ".join(hyg_flags) if hyg_flags else "clean"
        lines.append(
            f"| `{pr['label']}` | `{pr['exit_code']}` | `{pr['median_ms']}` | `{pr['stdout_bytes']:,} B` | "
            f"`{pr['stdout_tokens']:,}` | {delta} | `{pr['stderr_tokens']}` | `{pr['json_mode']}` | `{hyg_s}` |"
        )

    if report["failure_probes"]:
        lines.extend([
            "",
            "## 2. Invalid-Input / Non-Zero Exit Contract Probes",
            "",
            "| Probe | Exit | Latency `ms` | Stdout Tokens | Stderr Tokens | Outcome |",
            "| :--- | ---: | ---: | ---: | ---: | :--- |",
        ])
        for fr in report["failure_probes"]:
            verdict = "PASS (non-zero)" if fr["exit_code"] != 0 else "WARN (silent exit 0)"
            lines.append(
                f"| `{fr['label']}` | `{fr['exit_code']}` | `{fr['median_ms']}` | `{fr['stdout_tokens']}` | `{fr['stderr_tokens']}` | **{verdict}** |"
            )

    lines.extend(["", "## 3. Automated Pitfall & Hygiene Checks", ""])
    if report["warnings"]:
        for w in report["warnings"]:
            lines.append(f"- **WARN**: {w}")
    else:
        lines.append("- **CLEAN**: Zero ANSI leaks, zero stray working-tree files, deterministic exit codes, and clean output bounds.")

    lines.extend([
        "",
        "## 4. Draft `data/evaluations.json` Entry (Review & Score Against `evaluation/01-scoring-standards-and-rubric-deep-dive.md`)",
        "",
        "```json",
        json.dumps(report["evaluations_json_draft"], indent=2, ensure_ascii=False),
        "```",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Run isolated sandbox CLI trials and measure token/hygiene ergonomics.")
    ap.add_argument("--name", default="cli-candidate", help="Display name of the CLI tool under evaluation.")
    ap.add_argument("--version-cmd", help="Command to query tool version (e.g., 'typos --version').")
    ap.add_argument("--fixture-dir", help="Optional fixture directory copied into the disposable sandbox.")
    ap.add_argument("--write", action="append", default=[], metavar="RELPATH=CONTENT", help="Write an inline file into the sandbox.")
    ap.add_argument("--cmd", action="append", required=True, metavar="[LABEL=]COMMAND", help="Command variant to benchmark (first is baseline).")
    ap.add_argument("--fail-cmd", action="append", default=[], metavar="[LABEL=]COMMAND", help="Broken/invalid command expected to return non-zero.")
    ap.add_argument("--expect-nonzero", action="store_true", help="Do not warn when --cmd exits non-zero (for linters/differs on buggy fixtures).")
    ap.add_argument("--runs", type=int, default=1, help="Timed executions per --cmd variant (default: 1).")
    ap.add_argument("--timeout", type=int, default=60, help="Per-command timeout in seconds (default: 60).")
    ap.add_argument("--shell", action="store_true", help="Execute commands through the system shell (for pipeline tests).")
    ap.add_argument("--keep-sandbox", action="store_true", help="Preserve temporary sandbox directory for manual inspection.")
    ap.add_argument("--format", choices=("markdown", "json"), default="markdown", help="Report output format.")
    ap.add_argument("--out", help="Optional output file path.")
    args = ap.parse_args()

    inline_files: list[tuple[str, str]] = []
    for spec in args.write:
        if "=" not in spec:
            ap.error(f"--write requires RELPATH=CONTENT, got: {spec}")
        rel, content = spec.split("=", 1)
        inline_files.append((rel.strip(), content))

    cmds = [parse_labeled_spec(s, f"cmd{i + 1}") for i, s in enumerate(args.cmd)]
    fail_cmds = [parse_labeled_spec(s, f"fail{i + 1}") for i, s in enumerate(args.fail_cmd)]

    report = run_trial_suite(
        name=args.name,
        cmds=cmds,
        fail_cmds=fail_cmds,
        version_cmd=args.version_cmd,
        fixture_dir=Path(args.fixture_dir) if args.fixture_dir else None,
        inline_files=inline_files,
        runs=args.runs,
        timeout=args.timeout,
        use_shell=args.shell,
        expect_nonzero=args.expect_nonzero,
        keep_sandbox=args.keep_sandbox,
    )
    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n" if args.format == "json" else render_markdown(report)
    if args.out:
        Path(args.out).write_text(rendered, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
