import json
import unittest
from pathlib import Path

from shared_rate import observation_on, shared_rate

PROJECT1_WACC = Path(__file__).resolve().parent / "project1" / "data" / "wacc_inputs.json"
PROJECT2_SIGNAL_PCT = 4.98  # Project 2 README: 2026-10-31 vintage, 2026-10-29 observation


class SharedRateTests(unittest.TestCase):
    def test_project2_signal_reproduces(self):
        r = shared_rate("2026-10-31", "2026-10-31")
        self.assertEqual((r["observation_date"], r["yield_pct"]), ("2026-10-29", PROJECT2_SIGNAL_PCT))

    def test_project1_rate_is_same_series(self):
        saved = json.loads(PROJECT1_WACC.read_text())
        self.assertEqual(saved["risk_free_rate_date"], "2026-10-16")
        self.assertAlmostEqual(observation_on("2026-10-16", "2026-10-31") / 100, saved["risk_free_rate"])

    def test_later_vintage_adds_dates(self):
        r = shared_rate("2026-11-03", "2026-11-03")
        self.assertEqual(r["observation_date"], "2026-11-02")

    def test_refuses_vintage_after_decision_date(self):
        with self.assertRaises(ValueError):
            shared_rate("2026-10-16", "2026-10-31")

    def test_refuses_unknown_vintage(self):
        with self.assertRaises(ValueError):
            shared_rate("2026-12-01", "2026-12-01")


if __name__ == "__main__":
    unittest.main()
