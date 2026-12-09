"""Guard tests with fabricated model outputs. No test calls the GenAI API."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "ai"))
import fcff_gap  # noqa: E402
from fcff_gap import EXCERPT, guard, reconcile, run_fcff_gap_review  # noqa: E402

TEXT = EXCERPT.read_text(encoding="utf-8")
GOOD_ITEM = {"category": "working_capital_timing", "direction": "raises_fy2026",
             "amount_usd_millions": 2755, "quote": "Accounts payable 2,755 404 1,938", "page": 41}
CAPEX_ITEM = {"category": "capex_timing", "direction": "lowers_fy2026",
              "amount_usd_millions": 6435, "quote": "In 2026, we spent $6,435 on capital expenditures", "page": 29}


def reply(*items):
    return json.dumps({"items": list(items)})


class GuardTests(unittest.TestCase):
    def assert_rejected(self, raw, fragment):
        result = guard(raw, TEXT)
        self.assertFalse(result["passed"])
        self.assertEqual(result["items"], [])
        self.assertTrue(any(fragment in r for r in result["reasons"]), result["reasons"])

    def test_valid_output_passes(self):
        result = guard(reply(GOOD_ITEM, CAPEX_ITEM), TEXT)
        self.assertTrue(result["passed"], result["reasons"])
        self.assertEqual(len(result["items"]), 2)

    def test_json_in_code_fence_passes(self):
        self.assertTrue(guard(f"```json\n{reply(GOOD_ITEM)}\n```", TEXT)["passed"])

    def test_invented_quote_rejected(self):
        bad = dict(GOOD_ITEM, quote="Costco recorded a one-time windfall from supplier rebates")
        self.assert_rejected(reply(bad), "not a verbatim substring")

    def test_paraphrased_quote_rejected(self):
        bad = dict(GOOD_ITEM, quote="In 2026 we spent $6,435 on capital expenditures")  # comma dropped
        self.assert_rejected(reply(bad), "not a verbatim substring")

    def test_invented_number_rejected(self):
        self.assert_rejected(reply(dict(GOOD_ITEM, amount_usd_millions=3486.62)), "does not appear in the excerpt")

    def test_wrong_page_rejected(self):
        self.assert_rejected(reply(dict(GOOD_ITEM, page=99)), "does not exist in the excerpt")

    def test_quote_on_other_page_rejected(self):
        self.assert_rejected(reply(dict(GOOD_ITEM, page=29)), "not on cited page 29")

    def test_malformed_json_rejected(self):
        self.assert_rejected('{"items": [{"category": "tax", ', "malformed JSON")

    def test_bad_category_rejected(self):
        self.assert_rejected(reply(dict(GOOD_ITEM, category="tariff")), "category 'tariff'")

    def test_extra_key_such_as_a_model_total_rejected(self):
        self.assert_rejected(json.dumps({"items": [GOOD_ITEM], "total_explained": 2755}), "schema")
        self.assert_rejected(reply(dict(GOOD_ITEM, share_of_gap=0.79)), "schema")

    def test_long_quote_rejected(self):
        long_quote = ("Our cash flow provided by operations is primarily from net sales and membership fees. "
                      "Cash flow used in operations generally consists of payments to merchandise suppliers, "
                      "warehouse operating costs, including wages")
        self.assertIn(long_quote, TEXT)
        self.assert_rejected(reply(dict(GOOD_ITEM, quote=long_quote, page=29)), "max 30")

    def test_one_bad_item_rejects_whole_output(self):
        result = guard(reply(GOOD_ITEM, dict(CAPEX_ITEM, page=99)), TEXT)
        self.assertFalse(result["passed"])
        self.assertEqual(result["items"], [])

    def test_null_response_rejected(self):
        self.assert_rejected(None, "null or empty")


class RunAndArithmeticTests(unittest.TestCase):
    FIGURES = {"fy2026_actual_fcff": 9491.2, "fy2027_forecast_fcff": 6004.58, "gap": 3486.62}

    def run_with(self, replies):
        calls = []

        def fake(messages):
            calls.append(messages)
            return replies[len(calls) - 1]
        with tempfile.TemporaryDirectory() as tmp:
            summary = run_fcff_gap_review(call=fake, runs_dir=Path(tmp))
            saved = sorted(p.name for p in Path(tmp).iterdir())
        return summary, calls, saved

    def test_null_then_valid_retries_and_saves_every_attempt(self):
        summary, calls, saved = self.run_with([None, reply(GOOD_ITEM)])
        self.assertEqual(len(calls), 2)
        self.assertTrue(summary["guard_passed"])
        self.assertEqual(sum(n.endswith("_raw.txt") for n in saved), 2)
        self.assertEqual(sum(n.endswith("_guard.json") for n in saved), 2)

    def test_at_most_two_retries_then_rejected(self):
        summary, calls, saved = self.run_with(["not json"] * 5)
        self.assertEqual(len(calls), 3)
        self.assertFalse(summary["guard_passed"])
        self.assertTrue(summary["status"].startswith("UNRECONCILED"))
        self.assertEqual(summary["unexplained"], 3486.62)

    def test_code_does_the_arithmetic_and_never_says_resolved(self):
        result = guard(reply(GOOD_ITEM, CAPEX_ITEM), TEXT)
        r = reconcile(result, self.FIGURES)
        self.assertEqual(r["by_category"]["working_capital_timing"]["net"], 2755)
        self.assertEqual(r["by_category"]["capex_timing"]["net"], -6435)
        self.assertEqual(r["explained_net"], -3680)
        self.assertEqual(r["unexplained"], round(3486.62 + 3680, 2))
        self.assertTrue(r["status"].startswith("OPEN"))
        self.assertIn("not resolved", r["status"])

    def test_figures_match_the_saved_fcff_record(self):
        self.assertEqual(fcff_gap.fcff_figures(), self.FIGURES)


if __name__ == "__main__":
    unittest.main()
