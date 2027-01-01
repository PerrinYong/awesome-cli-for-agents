import datetime as dt
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from audit_github_metadata import extract_repo_signals, parse_gh_owner_repo  # noqa: E402
from catalog_stats import compute_stats, validate_evaluations_sync  # noqa: E402
from score_catalog import score_dimension_a, score_dimension_b  # noqa: E402
from trial_runner import run_trial_suite  # noqa: E402


class CatalogStatsAndSyncTest(unittest.TestCase):
    def test_live_catalog_and_evaluations_are_strictly_synced(self):
        catalog = json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))
        evals = json.loads((ROOT / "data" / "evaluations.json").read_text(encoding="utf-8"))
        errors = validate_evaluations_sync(catalog, evals)
        self.assertEqual(errors, [])

        stats = compute_stats(catalog, evals)
        self.assertGreaterEqual(stats["summary"]["hands_on_tested_clis"], 83)
        self.assertGreaterEqual(stats["summary"]["tested_pct_of_executable_clis"], 65.0)
        self.assertGreaterEqual(stats["evidence_tiers"].get("benchmarked", 0), 3)

    def test_orphan_and_spec_eval_records_are_flagged(self):
        mini_cat = {
            "categories": [
                {
                    "id": "cat",
                    "title": "Cat",
                    "items": [
                        {"name": "RealCLI", "traits": ["json", "non-interactive"]},
                        {"name": "SomeSpec", "traits": ["spec"]},
                    ],
                }
            ]
        }
        bad_evals = {
            "GhostCLI": {"date": "2027-01-01", "version": "1.0", "command": "ghost", "exit_code": 0, "score_c": 28, "summary": "ok"},
            "SomeSpec": {"date": "2027-01-01", "version": "1.0", "command": "spec", "exit_code": 0, "score_c": 28, "summary": "ok"},
            "RealCLI": {"date": "bad-date", "version": "", "command": "real", "exit_code": "0", "score_c": 35, "summary": ""},
        }
        errors = validate_evaluations_sync(mini_cat, bad_evals)
        self.assertTrue(any("GhostCLI" in e for e in errors))
        self.assertTrue(any("SomeSpec" in e for e in errors))
        self.assertGreaterEqual(len([e for e in errors if "RealCLI" in e]), 4)


class ScoringAndAuditHelpersTest(unittest.TestCase):
    def test_parse_github_owner_repo_variants(self):
        self.assertEqual(parse_gh_owner_repo("https://github.com/crate-ci/typos"), ("crate-ci", "typos"))
        self.assertEqual(parse_gh_owner_repo("https://github.com/mvdan/sh.git/"), ("mvdan", "sh"))
        self.assertEqual(parse_gh_owner_repo("homeport/dyff"), ("homeport", "dyff"))
        self.assertIsNone(parse_gh_owner_repo("https://gitlab.com/gitlab-org/cli"))

    def test_extract_signals_and_score_dimensions(self):
        node = {
            "stargazerCount": 4200,
            "isArchived": False,
            "isDisabled": False,
            "pushedAt": "2026-12-31T10:00:00Z",
            "licenseInfo": {"spdxId": "Apache-2.0"},
            "root": {
                "entries": [
                    {"name": "tests", "type": "tree"},
                    {"name": ".github", "type": "tree"},
                    {"name": "CONTRIBUTING.md", "type": "blob"},
                    {"name": "CHANGELOG.md", "type": "blob"},
                ]
            },
        }
        extracted = extract_repo_signals(node)
        score_a, flags_a = score_dimension_a(
            {"name": "typos", "traits": ["json", "non-interactive", "token-lean"], **extracted},
            dt.date(2027, 1, 1),
        )
        self.assertEqual(score_a, 33)
        self.assertEqual(flags_a, [])

        score_b, flags_b = score_dimension_b(
            {
                "traits": ["non-interactive", "token-lean", "single-binary"],
                "evidence": "source-checked",
                "description": "Compare YAML files structurally by key path.",
            }
        )
        self.assertEqual(score_b, 30)
        self.assertEqual(flags_b, [])


class TrialRunnerSandboxTest(unittest.TestCase):
    def test_sandbox_detects_json_bloat_ansi_stray_files_and_silent_exit_zero(self):
        py = f'"{sys.executable}"'
        report = run_trial_suite(
            name="mock-cli",
            inline_files=[("input.txt", "alpha\nbeta\n")],
            cmds=[
                ("text", f"{py} -c \"import pathlib; print(pathlib.Path('input.txt').read_text().strip())\""),
                (
                    "json",
                    f"{py} -c \"import json; print(json.dumps({{'items': ['alpha', 'beta'], 'padding': ['x']*40}}))\"",
                ),
                (
                    "dirty",
                    f"{py} -c \"import pathlib; pathlib.Path('stray_report').mkdir(); (pathlib.Path('stray_report')/'out.txt').write_text('1'); print('\\x1b[31mcolored\\x1b[0m')\"",
                ),
            ],
            fail_cmds=[
                ("proper_fail", f"{py} -c \"import sys; sys.exit(2)\""),
                ("silent_zero", f"{py} -c \"print('ERROR: bad config')\""),
            ],
        )
        self.assertEqual(len(report["probes"]), 3)
        self.assertEqual(report["probes"][0]["exit_code"], 0)
        self.assertEqual(report["probes"][1]["json_mode"], "json")
        self.assertGreater(report["probes"][1]["stdout_bytes"], report["probes"][0]["stdout_bytes"])
        self.assertTrue(report["probes"][2]["hygiene"]["ansi_in_stdout"])
        self.assertIn("stray_report", report["probes"][2]["hygiene"]["stray_files_created"])
        self.assertTrue(any("silent-failure pitfall" in w for w in report["warnings"]))


if __name__ == "__main__":
    unittest.main()
