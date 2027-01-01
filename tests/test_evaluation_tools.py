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
from recommend_cli import detect_repo_signals, load_unified_entries, recommend_for_repo, score_task_relevance, tokenize_query  # noqa: E402
from score_catalog import classify_trust_tier, score_dimension_a_detailed, score_dimension_b_detailed  # noqa: E402
from trial_runner import run_trial_suite  # noqa: E402


class CatalogStatsAndSyncTest(unittest.TestCase):
    def test_live_catalog_evaluations_and_scorecard_are_strictly_synced(self):
        catalog = json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))
        evals = json.loads((ROOT / "data" / "evaluations.json").read_text(encoding="utf-8"))
        errors = validate_evaluations_sync(catalog, evals)
        self.assertEqual(errors, [])

        stats = compute_stats(catalog, evals)
        self.assertGreaterEqual(stats["summary"]["hands_on_tested_clis"], 87)
        self.assertGreaterEqual(stats["summary"]["tested_pct_of_executable_clis"], 70.0)
        self.assertGreaterEqual(stats["evidence_tiers"].get("benchmarked", 0), 4)

        scorecard_path = ROOT / "data" / "scorecard.json"
        if scorecard_path.exists():
            sc = json.loads(scorecard_path.read_text(encoding="utf-8"))
            self.assertEqual(sc["rubric_version"], "1.3")
            self.assertEqual(sc["summary"]["total_entries"], stats["summary"]["total_entries"])
            self.assertEqual(sc["summary"]["hands_on_tested"], stats["summary"]["hands_on_tested_clis"])

    def test_orphan_spec_and_subscore_mismatch_are_flagged(self):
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
            "GhostCLI": {
                "date": "2027-01-01", "version": "1.0", "command": "ghost",
                "exit_code": 0, "score_c": 28,
                "subscores": {"execution": 10, "fidelity": 10, "compactness": 8},
                "pitfalls": [], "summary": "ok",
            },
            "SomeSpec": {
                "date": "2027-01-01", "version": "1.0", "command": "spec",
                "exit_code": 0, "score_c": 28,
                "subscores": {"execution": 10, "fidelity": 10, "compactness": 8},
                "pitfalls": [], "summary": "ok",
            },
            "RealCLI": {
                "date": "2027-01-01", "version": "1.0", "command": "real",
                "exit_code": 0, "score_c": 28,
                "subscores": {"execution": 10, "fidelity": 10, "compactness": 10},
                "pitfalls": ["unknown-pitfall"], "summary": "mismatch",
            },
        }
        errors = validate_evaluations_sync(mini_cat, bad_evals)
        self.assertTrue(any("GhostCLI" in e for e in errors))
        self.assertTrue(any("SomeSpec" in e for e in errors))
        self.assertTrue(any("sum" in e for e in errors))
        self.assertTrue(any("pitfalls" in e for e in errors))


class ScoringV13CalibrationTest(unittest.TestCase):
    def test_parse_github_owner_repo_variants(self):
        self.assertEqual(parse_gh_owner_repo("https://github.com/crate-ci/typos"), ("crate-ci", "typos"))
        self.assertEqual(parse_gh_owner_repo("https://github.com/mvdan/sh.git/"), ("mvdan", "sh"))
        self.assertEqual(parse_gh_owner_repo("homeport/dyff"), ("homeport", "dyff"))
        self.assertIsNone(parse_gh_owner_repo("https://gitlab.com/gitlab-org/cli"))

    def test_v13_dimension_b_prevents_unverified_link_checked_free_35(self):
        unverified_link, subs_link, _ = score_dimension_b_detailed({
            "traits": ["json", "non-interactive", "token-lean"],
            "evidence": "link-checked",
            "description": "Unverified link-only entry without a starter example.",
        })
        benchmarked_tool, subs_bench, _ = score_dimension_b_detailed({
            "traits": ["json", "non-interactive", "dry-run", "single-binary"],
            "evidence": "benchmarked",
            "example": "ruff check --output-format json .",
            "description": "Verified benchmarked tool with dry-run and starter command.",
        })
        self.assertEqual(unverified_link, 28)
        self.assertEqual(subs_link["noninteractive"], 8)
        self.assertEqual(benchmarked_tool, 35)
        self.assertEqual(subs_bench["discipline_safety"], 10)
        self.assertEqual(classify_trust_tier(["json"], 95, 29), "Tier S")
        self.assertEqual(classify_trust_tier(["json"], 86, 27), "Tier A")
        self.assertEqual(classify_trust_tier(["json"], 65, None), "Untested")

    def test_extract_signals_and_score_dimension_a_detailed(self):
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
        score_a, subs_a, flags_a = score_dimension_a_detailed(
            {"name": "typos", "traits": ["json", "non-interactive", "token-lean"], **extracted},
            dt.date(2027, 1, 1),
        )
        self.assertEqual(score_a, 33)
        self.assertEqual(subs_a["license"], 8)
        self.assertEqual(flags_a, [])


class RecommendCliTest(unittest.TestCase):
    def test_bilingual_task_routing_and_repo_stack_detection(self):
        entries = load_unified_entries()
        # English K8s YAML diff query should surface dyff / kubeconform / kustomize at top
        raw_en = {"kubernetes", "yaml", "diff"}
        exp_en, cjk_en = tokenize_query("kubernetes yaml diff")
        ranked_en = sorted(
            entries,
            key=lambda e: -score_task_relevance(e, raw_en, exp_en, cjk_en),
        )
        top_names_en = {e["name"] for e in ranked_en[:5]}
        self.assertIn("dyff", top_names_en)

        # Chinese Postgres offline schema diff query should surface psqldef
        exp_zh, cjk_zh = tokenize_query("离线比对 PostgreSQL 表结构")
        ranked_zh = sorted(
            entries,
            key=lambda e: -score_task_relevance(e, {"postgresql"}, exp_zh, cjk_zh),
        )
        self.assertEqual(ranked_zh[0]["name"], "psqldef")

        # Repo stack detection on this repository itself
        signals = detect_repo_signals(ROOT)
        self.assertTrue(signals["python"])
        self.assertTrue(signals["github_actions"])
        self.assertTrue(signals["agent_skills"])
        _sig, recs = recommend_for_repo(entries, ROOT, limit=8)
        rec_names = {r["name"] for r in recs}
        self.assertIn("agnix", rec_names)
        self.assertIn("Ruff", rec_names)


class TrialRunnerSandboxTest(unittest.TestCase):
    def test_sandbox_auto_drafts_v13_subscores_and_pitfalls(self):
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
        draft = report["evaluations_json_draft"]["mock-cli"]
        self.assertEqual(sum(draft["subscores"].values()), draft["score_c"])
        self.assertIn("stderr-or-ansi-noise", draft["pitfalls"])
        self.assertIn("cwd-side-effects", draft["pitfalls"])
        self.assertIn("exit-0-on-findings", draft["pitfalls"])


if __name__ == "__main__":
    unittest.main()
