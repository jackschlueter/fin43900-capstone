import copy
import json
import tempfile
import unittest
from pathlib import Path

from config import load_rate
from system import P1_WACC, check_consistency, costco_wacc, run_system

ROOT = Path(__file__).resolve().parent


class SharedRateLinkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rate = load_rate()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.result = run_system(cls.rate, Path(cls.tmp.name))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_config_rate(self):
        self.assertEqual((self.rate["decision_date"], self.rate["vintage"], self.rate["yield_pct"]),
                         ("2026-10-16", "2026-11-03", 5.09))

    def test_components_used_one_date_vintage_and_rate(self):
        check_consistency(self.result)  # raises on any mismatch

    def test_mismatch_fails_loudly(self):
        for name, field, bad in (("meridian", "rate", .0498), ("costco", "decision_date", "2026-10-29"),
                                 ("meridian", "vintage", "2026-10-31")):
            broken = copy.deepcopy(self.result)
            broken[name][field] = bad
            with self.assertRaises(AssertionError):
                check_consistency(broken)

    def test_costco_baseline_reproduces_project1(self):
        saved = json.loads(P1_WACC.read_text())
        rebuilt = costco_wacc(self.rate["rate"])
        for key in ("wacc_low_beta", "wacc_base", "wacc_high_beta"):
            self.assertAlmostEqual(rebuilt[key], saved[key], places=9)
        self.assertEqual(self.result["costco"]["value_per_share"],
                         {"low": 302.78, "base": 365.52, "high": 368.98})
        self.assertEqual(self.result["costco"]["checks"], "PASS")

    def test_meridian_base_case_unchanged(self):
        self.assertEqual(self.result["meridian"]["base_case"]["weights"], [0, .2, .25, .55])


if __name__ == "__main__":
    unittest.main()
