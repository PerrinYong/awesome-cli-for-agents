#!/usr/bin/env python3
"""Reproducible byte & token-estimate benchmark: raw human CLI stdout vs. agent-first compact stdout.

Zero external dependencies (Python 3.10+ standard library). Run:
  python3 benchmarks/measure_cli_compaction.py
"""

from __future__ import annotations

import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
RESULTS_PATH = ROOT / "benchmarks" / "RESULTS.md"


def approx_tokens(byte_len: int) -> int:
    """Standard UTF-8 code/JSON heuristic (~3.8 bytes per BPE token)."""
    return max(1, round(byte_len / 3.8))


def ruff_diagnostics_fixture() -> tuple[bytes, bytes]:
    """Project real, offline-captured Ruff JSON to the fields needed for triage."""
    raw, _raw_json, _compact_json, projected = ruff_json_variants()
    return raw, projected


def ruff_json_variants() -> tuple[bytes, bytes, bytes, bytes]:
    """Return (full_text, raw_json, compact_full_json, projected_5_field_json) from checked-in Ruff fixture."""
    fixture = ROOT / "benchmarks" / "fixtures" / "ruff-diagnostics"
    full_text = (fixture / "full.txt").read_text(encoding="utf-8").encode("utf-8")
    raw_json = (fixture / "json.txt").read_text(encoding="utf-8").encode("utf-8")
    diagnostics = json.loads(raw_json.decode("utf-8"))
    compact_full_json = json.dumps(diagnostics, separators=(",", ":")).encode("utf-8")
    projected = [
        {"file": item["filename"], "line": item["location"]["row"],
         "column": item["location"]["column"], "code": item["code"], "message": item["message"]}
        for item in diagnostics
    ]
    projected_json = json.dumps(projected, separators=(",", ":")).encode("utf-8")
    return full_text, raw_json, compact_full_json, projected_json


def pytest_suite_variants() -> tuple[bytes, bytes, bytes, bytes]:
    """Return (full_text, junit_xml, quiet_short, projected_failure_json) from checked-in pytest fixture."""
    fixture = ROOT / "benchmarks" / "fixtures" / "pytest-suite"
    full_text = (fixture / "full.txt").read_text(encoding="utf-8").encode("utf-8")
    junit_xml = (fixture / "junit.xml").read_text(encoding="utf-8").encode("utf-8")
    quiet_short = (fixture / "quiet_short.txt").read_text(encoding="utf-8").encode("utf-8")
    root = ET.fromstring(junit_xml)
    ts = root.find("testsuite")
    total = int(ts.attrib["tests"])
    failed = int(ts.attrib["failures"])
    failures = [
        {"test": tc.attrib["name"], "message": tc.find("failure").attrib["message"]}
        for tc in ts.findall("testcase")
        if tc.find("failure") is not None
    ]
    projected_json = json.dumps(
        {"tests": total, "passed": total - failed, "failed": failed, "failures": failures},
        separators=(",", ":"),
    ).encode("utf-8")
    return full_text, junit_xml, quiet_short, projected_json


def git_log_variants() -> tuple[bytes, bytes, bytes, bytes]:
    """Return (full_text, full_jsonl, projected_jsonl, oneline) from checked-in git-log fixture."""
    fixture = ROOT / "benchmarks" / "fixtures" / "git-log"
    return (
        (fixture / "full.txt").read_bytes(),
        (fixture / "full_jsonl.txt").read_bytes(),
        (fixture / "projected_jsonl.txt").read_bytes(),
        (fixture / "oneline.txt").read_bytes(),
    )


def build_synthetic_cases() -> list[dict]:
    """Illustrative synthetic payload comparisons (NOT live session measurements)."""
    # Case 1: 20-item GitHub PR listing (synthetic table vs `gh pr list --json number,title,state`)
    raw_pr_lines = [
        "Showing 20 of 148 open pull requests in example-org/platform-monorepo\n",
        "ID     TITLE                                                                  BRANCH                             CREATED AT\n",
    ]
    compact_prs = []
    for i in range(101, 121):
        raw_pr_lines.append(
            f"#{i:<5} feat(pipeline): normalize artifact digest verification for target {i}   feat/artifact-digest-target-{i}    about 3 hours ago\n"
        )
        compact_prs.append({"number": i, "title": f"feat(pipeline): normalize artifact digest verification for target {i}", "state": "OPEN"})
    raw_pr = "".join(raw_pr_lines).encode("utf-8")
    json_pr = json.dumps(compact_prs, separators=(",", ":")).encode("utf-8")

    # Case 2: Passing test suite log (synthetic 120 verbose test lines vs compacted summary)
    raw_test = (
        "\n".join(
            [f"test tests::module_{i // 10}::case_{i:03d}_validates_schema_and_exit_codes ... ok (12ms)" for i in range(120)]
            + ["", "test result: ok. 120 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.42s"]
        )
    ).encode("utf-8")
    compact_test = b"ok: 120 passed, 0 failed (1.42s)\n"

    # Case 3: Web page DOM vs Accessibility Tree `@eN` snapshot (synthetic 30-row HTML)
    raw_dom = (
        "\n".join(
            [
                '<div class="tw-flex tw-items-center tw-justify-between tw-px-4 tw-py-3 tw-border-b tw-border-slate-200" data-testid="row-wrapper">'
                f'<span class="tw-text-sm tw-font-medium tw-text-slate-900">Service Node {i}</span>'
                f'<button class="tw-btn tw-btn-primary tw-rounded-md tw-shadow-sm" onclick="deploy({i})">Deploy Build</button></div>'
                for i in range(1, 31)
            ]
        )
    ).encode("utf-8")
    ax_tree = ("\n".join([f'[row] "Service Node {i}" -> [button @e{i}] "Deploy Build"' for i in range(1, 31)])).encode("utf-8")

    # Case 4: Repeated mock schema (45 copies of 1 placeholder schema vs root `SKILL.md`)
    single_schema = {
        "name": "manage_repository_workflow_dispatch",
        "description": "Trigger, inspect, or cancel a workflow run across branches with environment matrix inputs and pagination.",
        "inputSchema": {
            "type": "object",
            "required": ["owner", "repo", "workflow_id"],
            "properties": {
                f"param_{k}": {"type": "string", "description": f"Detailed parameter {k} controlling execution filter and pagination cursor."}
                for k in range(12)
            },
        },
    }
    raw_mcp_schemas = json.dumps([single_schema for _ in range(45)], indent=2).encode("utf-8")
    skill_bytes = (ROOT / "SKILL.md").read_bytes()

    return [
        {
            "scenario": "Mock 45-tool MCP `tools/list` (45 copies of 1 template schema) vs root `SKILL.md`",
            "baseline_label": "Synthetic schema x45",
            "agent_cli_label": "Current repo `SKILL.md`",
            "raw_bytes": len(raw_mcp_schemas),
            "compact_bytes": len(skill_bytes),
        },
        {
            "scenario": "Synthetic 120-test passing stdout vs summary line",
            "baseline_label": "Synthetic verbose log",
            "agent_cli_label": "Summary line",
            "raw_bytes": len(raw_test),
            "compact_bytes": len(compact_test),
        },
        {
            "scenario": "Synthetic 30-row HTML DOM vs AXTree `@eN` sketch",
            "baseline_label": "Synthetic HTML nodes",
            "agent_cli_label": "AXTree sketch",
            "raw_bytes": len(raw_dom),
            "compact_bytes": len(ax_tree),
        },
        {
            "scenario": "Synthetic 20-item PR table vs field-masked JSON",
            "baseline_label": "Synthetic ASCII table",
            "agent_cli_label": "Field-masked JSON",
            "raw_bytes": len(raw_pr),
            "compact_bytes": len(json_pr),
        },
    ]


def main() -> None:
    full_text, raw_json, compact_full_json, projected_json = ruff_json_variants()
    base_b = len(full_text)
    raw_json_b = len(raw_json)
    compact_json_b = len(compact_full_json)
    proj_b = len(projected_json)

    pt_full, pt_xml, pt_qs, pt_proj = pytest_suite_variants()
    pt_b, pt_xml_b, pt_qs_b, pt_proj_b = len(pt_full), len(pt_xml), len(pt_qs), len(pt_proj)

    gl_full, gl_full_j, gl_proj_j, gl_one = git_log_variants()
    gl_b, gl_fj_b, gl_pj_b, gl_o_b = len(gl_full), len(gl_full_j), len(gl_proj_j), len(gl_one)

    lines = [
        "# Stdout Compaction & Payload Projection Reference",
        "",
        "Generated by [`benchmarks/measure_cli_compaction.py`](measure_cli_compaction.py) (zero-dependency Python 3.10+ stdlib).",
        "Captured real-tool fixtures and illustrative synthetic examples are kept strictly separated below.",
        "",
        "## 1. Captured Real-Tool Fixtures (Checked-In & Reproducible)",
        "",
        "### Ruff `0.17.8` — 16 diagnostics (`benchmarks/fixtures/ruff-diagnostics/`)",
        "",
        "Raw unfiltered JSON is **2.05× larger** than human text output. Field projection (and hard output caps) is what actually saves context tokens:",
        "",
        "| Output Representation | Bytes | vs. Full Text (`full.txt`) | Est. Tokens (`~3.8 B/tok`) | Verified `o200k_base` (`tiktoken 0.12.0`) |",
        "| :--- | ---: | ---: | ---: | ---: |",
        f"| Full text diagnostics (`full.txt`) | `{base_b:,} B` | `baseline` | ~{approx_tokens(base_b):,} | `1,397` (baseline) |",
        f"| Raw JSON (`--output-format json`, `json.txt`) | `{raw_json_b:,} B` | **+{(raw_json_b / base_b - 1) * 100:.1f}%** | ~{approx_tokens(raw_json_b):,} | `2,770` (+98.3%) |",
        f"| Minified full-field JSON | `{compact_json_b:,} B` | **+{(compact_json_b / base_b - 1) * 100:.1f}%** | ~{approx_tokens(compact_json_b):,} | `1,659` (+18.8%) |",
        f"| 5-field projected JSON (`file, line, column, code, message`) | `{proj_b:,} B` | **-{(1 - proj_b / base_b) * 100:.1f}%** (**-{(1 - proj_b / raw_json_b) * 100:.1f}%** vs. raw JSON) | ~{approx_tokens(proj_b):,} | `459` (**-67.1%**) |",
        "",
        "### pytest `8.3.4` — 13 tests: 11 pass, 2 fail (`benchmarks/fixtures/pytest-suite/`)",
        "",
        "Raw `junit.xml` is slightly smaller in bytes than `pytest -v`, yet uses **+9.1% more `o200k_base` tokens** due to XML tag overhead. Dropping passing tests and projecting only `{test, message}` delivers the real savings:",
        "",
        "| Output Representation | Bytes | vs. Full Text (`full.txt`) | Est. Tokens (`~3.8 B/tok`) | Verified `o200k_base` (`tiktoken 0.12.0`) |",
        "| :--- | ---: | ---: | ---: | ---: |",
        f"| Verbose human output (`-v --tb=long`, `full.txt`) | `{pt_b:,} B` | `baseline` | ~{approx_tokens(pt_b):,} | `651` (baseline) |",
        f"| Raw JUnit XML (`--junitxml`, `junit.xml`) | `{pt_xml_b:,} B` | **-{(1 - pt_xml_b / pt_b) * 100:.1f}%** | ~{approx_tokens(pt_xml_b):,} | `710` (**+9.1%**) |",
        f"| Quiet short output (`-q --tb=short --no-header`) | `{pt_qs_b:,} B` | **-{(1 - pt_qs_b / pt_b) * 100:.1f}%** | ~{approx_tokens(pt_qs_b):,} | `230` (**-64.7%**) |",
        f"| Failure-only projected JSON (`{{tests, passed, failed, failures}}`) | `{pt_proj_b:,} B` | **-{(1 - pt_proj_b / pt_b) * 100:.1f}%** (**-{(1 - pt_proj_b / pt_xml_b) * 100:.1f}%** vs. XML) | ~{approx_tokens(pt_proj_b):,} | `120` (**-81.6%**) |",
        "",
        "### `git log` — 15 commits (`benchmarks/fixtures/git-log/`)",
        "",
        "Full-field JSONL is slightly **larger** than default `git log`, and plain `--oneline` beats even minimal projected JSONL because it skips repeated key/quote syntax:",
        "",
        "| Output Representation | Bytes | vs. Default `git log` | Est. Tokens (`~3.8 B/tok`) | Verified `o200k_base` (`tiktoken 0.12.0`) |",
        "| :--- | ---: | ---: | ---: | ---: |",
        f"| Default `git log -n 15` (`full.txt`) | `{gl_b:,} B` | `baseline` | ~{approx_tokens(gl_b):,} | `1,418` (baseline) |",
        f"| Full-field JSONL (`sha, author, email, date, subject, body`) | `{gl_fj_b:,} B` | **+{(gl_fj_b / gl_b - 1) * 100:.1f}%** | ~{approx_tokens(gl_fj_b):,} | `1,454` (**+2.5%**) |",
        f"| Projected JSONL (`sha, subject`) | `{gl_pj_b:,} B` | **-{(1 - gl_pj_b / gl_b) * 100:.1f}%** | ~{approx_tokens(gl_pj_b):,} | `348` (**-75.5%**) |",
        f"| `git log -n 15 --oneline` (`oneline.txt`) | `{gl_o_b:,} B` | **-{(1 - gl_o_b / gl_b) * 100:.1f}%** | ~{approx_tokens(gl_o_b):,} | `256` (**-81.9%**) |",
        "",
        "> Contributions of additional real-tool captured fixtures (`cargo test`, `tsc`, `eslint`, `kubectl`) are tracked in [Issue #7](https://github.com/PerrinYong/awesome-cli-for-agents/issues/7). Please include `source.txt` / command provenance and avoid synthetic baselines in Section 1.",
        "",
        "## 2. Illustrative Synthetic Examples (Not Live Session Measurements)",
        "",
        "These rows use generated placeholder strings or local repo files to illustrate formatting trade-offs only. Do **not** cite them as live production benchmark results.",
        "",
        "| Illustrative Scenario | Synthetic Baseline | Compact Representation | Byte Delta |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for c in build_synthetic_cases():
        rb, cb = c["raw_bytes"], c["compact_bytes"]
        rt, ct = approx_tokens(rb), approx_tokens(cb)
        pct = (1.0 - (cb / rb)) * 100.0
        lines.append(
            f"| {c['scenario']} | `{rb:,} B` (~{rt:,} tok · {c['baseline_label']}) "
            f"| `{cb:,} B` (~{ct:,} tok · {c['agent_cli_label']}) | **-{pct:.1f}%** |"
        )
    lines.extend(
        [
            "",
            "> *Note:* A previously listed CI polling comparison (`17,839 B` vs `1,685 B`) used hardcoded reference counts without a checked-in raw log fixture and has been removed from this table until a reproducible capture is committed.",
            "",
            "## Reproduce Locally",
            "",
            "```bash",
            "python3 benchmarks/measure_cli_compaction.py",
            "python3 -m unittest discover -s benchmarks",
            "```",
            "",
        ]
    )
    RESULTS_PATH.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"Wrote {RESULTS_PATH} (3 captured fixtures + {len(build_synthetic_cases())} synthetic examples).")


if __name__ == "__main__":
    main()
