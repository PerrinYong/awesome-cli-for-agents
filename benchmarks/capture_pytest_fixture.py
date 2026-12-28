"""Recapture the checked-in pytest fixture. Requires pytest on PATH or --python PATH."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "pytest-suite"


def normalize_output(text: str) -> str:
    """Strip timing, Python path banners, and absolute root dirs so captures stay reproducible."""
    root_posix = FIXTURE.resolve().as_posix()
    root_win = str(FIXTURE.resolve())
    text = text.replace("\r\n", "\n")
    text = text.replace(root_posix, "<FIXTURE>").replace(root_win, "<FIXTURE>")
    text = re.sub(r"in \d+\.\d+s", "in 0.00s", text)
    text = re.sub(r'time="\d+\.\d+"', 'time="0.000"', text)
    text = re.sub(r'timestamp="[^"]+"', 'timestamp="2026-01-01T00:00:00.000000"', text)
    text = re.sub(r'hostname="[^"]+"', 'hostname="fixture-host"', text)
    text = re.sub(r"^cachedir: .*$", "cachedir: <CACHE>", text, flags=re.MULTILINE)
    text = re.sub(r"^rootdir: .*$", "rootdir: <ROOT>", text, flags=re.MULTILINE)
    text = re.sub(r"^platform .*$", "platform <PLATFORM>", text, flags=re.MULTILINE)
    return text


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", default=sys.executable)
    args = parser.parse_args()

    version = subprocess.check_output(
        [args.python, "-m", "pytest", "--version"], text=True
    ).strip().splitlines()[0]

    target = str(FIXTURE / "sample_tests.py")
    base_args = [
        args.python, "-m", "pytest",
        "-o", "addopts=",
        "-p", "no:cacheprovider",
        "--color=no",
        target,
    ]

    # 1. Verbose human output (`pytest -v --tb=long`)
    r_full = subprocess.run([*base_args, "-v", "--tb=long"], capture_output=True, text=True, encoding="utf-8")
    if r_full.returncode != 1:
        raise RuntimeError(f"Expected exit code 1 from fixture, got {r_full.returncode}: {r_full.stderr}")
    (FIXTURE / "full.txt").write_bytes(normalize_output(r_full.stdout).encode("utf-8"))

    # 2. Compact quiet human output (`pytest -q --tb=short --no-header`)
    r_short = subprocess.run(
        [*base_args, "-q", "--tb=short", "--no-header"], capture_output=True, text=True, encoding="utf-8"
    )
    if r_short.returncode != 1:
        raise RuntimeError(f"Expected exit code 1 from fixture, got {r_short.returncode}: {r_short.stderr}")
    (FIXTURE / "quiet_short.txt").write_bytes(normalize_output(r_short.stdout).encode("utf-8"))

    # 3. Raw JUnit XML (`pytest --junitxml=...`)
    xml_path = FIXTURE / "junit.xml"
    r_xml = subprocess.run(
        [*base_args, "-q", "--tb=short", f"--junitxml={xml_path}"],
        capture_output=True, text=True, encoding="utf-8",
    )
    if r_xml.returncode != 1:
        raise RuntimeError(f"Expected exit code 1 from fixture, got {r_xml.returncode}: {r_xml.stderr}")
    xml_text = normalize_output(xml_path.read_text(encoding="utf-8"))
    xml_path.write_bytes(xml_text.encode("utf-8"))

    (FIXTURE / "provenance.json").write_text(
        json.dumps(
            {
                "tool": version,
                "target": "sample_tests.py",
                "expected_counts": {"tests": 13, "passed": 11, "failed": 2},
                "variants": {
                    "full.txt": ["-v", "--tb=long", "--color=no"],
                    "quiet_short.txt": ["-q", "--tb=short", "--no-header", "--color=no"],
                    "junit.xml": ["-q", "--tb=short", "--junitxml=junit.xml"],
                },
                "exit_code": 1,
                "line_endings": "LF",
                "normalized_fields": ["paths", "durations", "timestamps", "hostname", "platform"],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"Captured pytest fixture ({version}) into {FIXTURE}")


if __name__ == "__main__":
    main()
