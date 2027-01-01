import json
import unittest

from measure_cli_compaction import (
    git_log_variants,
    hyperfine_variants,
    pytest_suite_variants,
    ruff_diagnostics_fixture,
    shellcheck_variants,
    typos_variants,
)


class RuffDiagnosticsTest(unittest.TestCase):
    def test_projected_diagnostics_preserve_locations_and_codes(self):
        raw, compact = ruff_diagnostics_fixture()
        diagnostics = json.loads(compact)
        self.assertEqual(len(diagnostics), 16)
        self.assertEqual({d["code"] for d in diagnostics}, {"F401", "F821"})
        for diagnostic in diagnostics:
            self.assertEqual(diagnostic["file"], "-")
            self.assertGreater(diagnostic["line"], 0)
            self.assertGreater(diagnostic["column"], 0)
            self.assertIn(diagnostic["message"].encode(), raw)
        self.assertLess(len(compact), len(raw))


class PytestSuiteTest(unittest.TestCase):
    def test_projected_failures_preserve_counts_and_messages(self):
        full_text, junit_xml, quiet_short, projected = pytest_suite_variants()
        summary = json.loads(projected)
        self.assertEqual(summary["tests"], 13)
        self.assertEqual(summary["passed"], 11)
        self.assertEqual(summary["failed"], 2)
        self.assertEqual(
            {f["test"] for f in summary["failures"]},
            {"test_max_bytes_flag_contract", "test_catalog_count_guard"},
        )
        for failure in summary["failures"]:
            self.assertTrue(failure["message"].strip())
        self.assertLess(len(projected), len(quiet_short))
        self.assertLess(len(quiet_short), len(junit_xml))
        self.assertLess(len(junit_xml), len(full_text))


class GitLogTest(unittest.TestCase):
    def test_oneline_and_projected_jsonl_preserve_all_15_commits(self):
        full_text, full_jsonl, projected_jsonl, oneline = git_log_variants()
        full_rows = [json.loads(line) for line in full_jsonl.decode("utf-8").splitlines() if line]
        proj_rows = [json.loads(line) for line in projected_jsonl.decode("utf-8").splitlines() if line]
        one_lines = [line for line in oneline.decode("utf-8").splitlines() if line]
        self.assertEqual(len(full_rows), 15)
        self.assertEqual(len(proj_rows), 15)
        self.assertEqual(len(one_lines), 15)
        self.assertGreater(len(full_jsonl), len(full_text))
        self.assertLess(len(projected_jsonl), len(full_text))
        self.assertLess(len(oneline), len(projected_jsonl))


class ShellCheckDiagnosticsTest(unittest.TestCase):
    def test_gcc_and_projected_json_preserve_all_8_shellcheck_findings(self):
        full_tty, raw_json, projected_json, gcc_lines = shellcheck_variants()
        diagnostics = json.loads(projected_json)
        gcc_rows = [line for line in gcc_lines.decode("utf-8").splitlines() if line]
        self.assertEqual(len(diagnostics), 8)
        self.assertEqual(len(gcc_rows), 8)
        self.assertEqual({d["code"] for d in diagnostics}, {2006, 2035, 2086, 2155, 2164, 2181})
        for diagnostic in diagnostics:
            self.assertEqual(diagnostic["file"], "deploy.sh")
            self.assertGreater(diagnostic["line"], 0)
            self.assertGreater(diagnostic["column"], 0)
            self.assertTrue(diagnostic["message"].strip())
            self.assertIn(f"[SC{diagnostic['code']}]".encode("utf-8"), gcc_lines)
        self.assertGreater(len(raw_json), len(full_tty))
        self.assertLess(len(projected_json), len(full_tty))
        self.assertLess(len(gcc_lines), len(projected_json))


class HyperfineTimingsTest(unittest.TestCase):
    def test_projected_summary_preserves_wall_clock_stats_across_commands(self):
        basic_text, raw_json, minified_json, projected_json = hyperfine_variants()
        rows = json.loads(projected_json)
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertEqual(row["runs"], 10)
            self.assertGreater(row["min_ms"], 0.0)
            self.assertLessEqual(row["min_ms"], row["mean_ms"])
            self.assertLessEqual(row["mean_ms"], row["max_ms"])
            self.assertIn(row["command"].encode("utf-8"), basic_text)
        self.assertGreater(len(raw_json), len(minified_json))
        self.assertGreater(len(minified_json), len(basic_text))
        self.assertLess(len(projected_json), len(basic_text))


class TyposDiagnosticsTest(unittest.TestCase):
    def test_flat_ndjson_is_smaller_than_default_human_output_and_preserves_all_9_typos(self):
        full_text, ndjson, unified_diff, brief_lines = typos_variants()
        rows = [json.loads(line) for line in ndjson.decode("utf-8").splitlines() if line]
        brief_rows = [line for line in brief_lines.decode("utf-8").splitlines() if line]
        self.assertEqual(len(rows), 9)
        self.assertEqual(len(brief_rows), 9)
        for row in rows:
            self.assertEqual(row["path"], "billing.py")
            self.assertGreater(row["line_num"], 0)
            self.assertTrue(row["typo"])
            self.assertTrue(row["corrections"])
        self.assertLess(len(ndjson), len(full_text))
        self.assertLess(len(unified_diff), len(ndjson))
        self.assertLess(len(brief_lines), len(unified_diff))


if __name__ == "__main__":
    unittest.main()
