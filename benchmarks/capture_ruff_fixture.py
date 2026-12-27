"""Recapture the checked-in Ruff fixture. Requires Ruff on PATH or --ruff PATH."""

import argparse
import json
from pathlib import Path
import subprocess

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "ruff-diagnostics"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ruff", default="ruff")
    args = parser.parse_args()
    source = (FIXTURE / "source.txt").read_text(encoding="utf-8").encode("utf-8")
    version = subprocess.check_output([args.ruff, "--version"], text=True).strip()
    for fmt in ("full", "json"):
        command = [args.ruff, "check", "--isolated", "--no-cache", "--select", "F401,F821",
                   "--output-format", fmt, "-"]
        result = subprocess.run(command, input=source, capture_output=True)
        if result.returncode != 1:
            raise RuntimeError(f"Expected lint errors, got {result.returncode}: {result.stderr!r}")
        (FIXTURE / (fmt + ".txt")).write_bytes(result.stdout.replace(b"\r\n", b"\n"))
    (FIXTURE / "provenance.json").write_text(
        json.dumps({"tool": version, "arguments": ["check", "--isolated", "--no-cache", "--select",
                    "F401,F821", "--output-format", "<full|json>", "-"],
                    "input": "source.txt", "exit_code": 1, "line_endings": "LF"}, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
