"""Recapture the checked-in git-log fixture using a deterministic temp repo (git on PATH)."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import tempfile

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "git-log"

COMMITS = [
    ("feat(catalog): add structured JSON traits to initial schema", "Add schema rules for json, non-interactive, token-lean, and headless tags.\nKeep descriptions factual and capped at 230 characters."),
    ("fix(ci): pin GitHub Actions to immutable commit SHAs", "Pin checkout and setup-python actions to full 40-char SHAs.\nDocument update cadence in Dependabot config."),
    ("docs(readme): link searchable web directory from hero", "Move the directory table directly under the badge bar.\nKeep onboarding prose concise so readers reach the list faster."),
    ("feat(pages): sync filter chips to URL query parameters", "Persist trait, language, evidence, and search inputs in URLSearchParams.\nAdd one-click Share View button."),
    ("fix(pages): support deep-link highlighting for tool anchors", "Scroll smoothly to #tool-<slug> anchors when loaded directly.\nReset previous highlights when clicking another tool."),
    ("feat(feed): generate deterministic Atom 1.0 feed.xml", "Sort entries by added date and name for reproducible builds.\nInclude deep-link URLs and upstream repository links."),
    ("feat(catalog): add Firecrawl CLI entry from community PR", "Document --jsonl --select title,url field projection flags.\nRebuild derived README, SKILL.md, llms.txt, and Pages outputs."),
    ("feat(catalog): add Zipline CLI entry from community PR", "Document --json flag and exit-code contract for CI triage.\nKeep category sorting deterministic."),
    ("feat(benchmarks): add offline Ruff 0.17.8 diagnostic fixture", "Capture full text and JSON stdout offline.\nCompare 5-field projection against raw unfiltered JSON."),
    ("docs(benchmarks): separate captured fixtures from synthetic examples", "Move unbacked hardcoded CI counts out of the main table.\nLabel placeholder examples clearly."),
    ("feat(benchmarks): add reproducible pytest 8.3.4 fixture", "Capture verbose output, JUnit XML, and quiet short output.\nVerify failure-only JSON drops XML overhead."),
    ("chore(catalog): remove stale redirect from specification URL", "Update Agent Skills URL from HTTP 308 root to canonical /home.\nVerify HTTP 200 status directly."),
    ("chore(catalog): narrow verification labels to factual tiers", "Replace blanket verified wording with link-checked, source-checked, and benchmarked.\nDisclose maintainer-maintained entries clearly."),
    ("feat(skill): add copy-paste field projection recipes", "Include gh, rg, ruff, pytest, and duckdb non-interactive examples.\nKeep instructions focused on output bounding."),
    ("feat(health): detect permanent 301 and 308 redirects", "Disable automatic redirect following for non-GitHub checks.\nEmit target Location header in patrol report."),
]


def main() -> None:
    FIXTURE.mkdir(parents=True, exist_ok=True)
    version = subprocess.check_output(["git", "--version"], text=True).strip()

    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        env = {
            **os.environ,
            "GIT_AUTHOR_NAME": "Fixture Author",
            "GIT_AUTHOR_EMAIL": "fixture@example.com",
            "GIT_COMMITTER_NAME": "Fixture Author",
            "GIT_COMMITTER_EMAIL": "fixture@example.com",
            "GIT_CONFIG_NOSYSTEM": "1",
        }
        subprocess.run(["git", "init", "-b", "main", "-q"], cwd=repo, env=env, check=True)
        for idx, (subject, body) in enumerate(COMMITS, start=1):
            ts = f"2026-12-{idx:02d}T12:00:00Z"
            commit_env = {**env, "GIT_AUTHOR_DATE": ts, "GIT_COMMITTER_DATE": ts}
            (repo / "history.log").write_text(f"step {idx}\n", encoding="utf-8")
            subprocess.run(["git", "add", "history.log"], cwd=repo, env=commit_env, check=True)
            subprocess.run(
                ["git", "commit", "-q", "-m", subject, "-m", body],
                cwd=repo,
                env=commit_env,
                check=True,
            )

        # 1. Default `git log -n 15` (human verbose)
        full = subprocess.check_output(["git", "--no-pager", "log", "-n", "15"], cwd=repo, env=env)
        # 2. Compact `git log -n 15 --oneline`
        oneline = subprocess.check_output(["git", "--no-pager", "log", "-n", "15", "--oneline"], cwd=repo, env=env)
        # 3. Verbose JSON lines (full author/email/date/body metadata)
        fmt_verbose = '{"sha":"%H","author":"%an","email":"%ae","date":"%aI","subject":"%s","body":"%b"}'
        raw_jsonl = subprocess.check_output(
            ["git", "--no-pager", "log", "-n", "15", f"--format={fmt_verbose}"], cwd=repo, env=env
        )
        # 4. Projected JSON lines (`{sha, subject}`)
        fmt_proj = '{"sha":"%h","subject":"%s"}'
        proj_jsonl = subprocess.check_output(
            ["git", "--no-pager", "log", "-n", "15", f"--format={fmt_proj}"], cwd=repo, env=env
        )

    # Normalize CRLF -> LF and escape embedded newlines inside raw_jsonl body strings via clean rebuild
    def norm(b: bytes) -> bytes:
        return b.replace(b"\r\n", b"\n")

    # Build strictly valid JSONL for verbose JSON from git log delimited output
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        env = {
            **os.environ,
            "GIT_AUTHOR_NAME": "Fixture Author",
            "GIT_AUTHOR_EMAIL": "fixture@example.com",
            "GIT_COMMITTER_NAME": "Fixture Author",
            "GIT_COMMITTER_EMAIL": "fixture@example.com",
            "GIT_CONFIG_NOSYSTEM": "1",
        }
        subprocess.run(["git", "init", "-b", "main", "-q"], cwd=repo, env=env, check=True)
        for idx, (subject, body) in enumerate(COMMITS, start=1):
            ts = f"2026-12-{idx:02d}T12:00:00Z"
            commit_env = {**env, "GIT_AUTHOR_DATE": ts, "GIT_COMMITTER_DATE": ts}
            (repo / "history.log").write_text(f"step {idx}\n", encoding="utf-8")
            subprocess.run(["git", "add", "history.log"], cwd=repo, env=commit_env, check=True)
            subprocess.run(
                ["git", "commit", "-q", "-m", subject, "-m", body],
                cwd=repo,
                env=commit_env,
                check=True,
            )
        rec = subprocess.check_output(
            ["git", "--no-pager", "log", "-n", "15", "--format=%H%x1f%an%x1f%ae%x1f%aI%x1f%s%x1f%b%x1e"],
            cwd=repo,
            env=env,
        ).decode("utf-8")
        verbose_rows = []
        proj_rows = []
        for chunk in rec.split("\x1e"):
            chunk = chunk.strip()
            if not chunk:
                continue
            sha, author, email, date_iso, subject, body = chunk.split("\x1f")
            verbose_rows.append(
                json.dumps(
                    {
                        "sha": sha,
                        "author": author,
                        "email": email,
                        "date": date_iso,
                        "subject": subject,
                        "body": body.strip(),
                    },
                    separators=(",", ":"),
                )
            )
            proj_rows.append(json.dumps({"sha": sha[:7], "subject": subject}, separators=(",", ":")))

    (FIXTURE / "full.txt").write_bytes(norm(full))
    (FIXTURE / "oneline.txt").write_bytes(norm(oneline))
    (FIXTURE / "full_jsonl.txt").write_bytes(("\n".join(verbose_rows) + "\n").encode("utf-8"))
    (FIXTURE / "projected_jsonl.txt").write_bytes(("\n".join(proj_rows) + "\n").encode("utf-8"))
    (FIXTURE / "provenance.json").write_text(
        json.dumps(
            {
                "tool": version,
                "commits": len(COMMITS),
                "variants": {
                    "full.txt": ["git", "--no-pager", "log", "-n", "15"],
                    "oneline.txt": ["git", "--no-pager", "log", "-n", "15", "--oneline"],
                    "full_jsonl.txt": ["sha", "author", "email", "date", "subject", "body"],
                    "projected_jsonl.txt": ["sha (7-char)", "subject"],
                },
                "line_endings": "LF",
                "deterministic": True,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"Captured git-log fixture ({version}, {len(COMMITS)} commits) into {FIXTURE}")


if __name__ == "__main__":
    main()
