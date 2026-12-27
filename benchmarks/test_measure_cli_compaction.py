import json
import unittest

from measure_cli_compaction import ruff_diagnostics_fixture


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


if __name__ == "__main__":
    unittest.main()
