import json
import unittest

from measure_cli_compaction import pytest_suite_variants, ruff_diagnostics_fixture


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


if __name__ == "__main__":
    unittest.main()
