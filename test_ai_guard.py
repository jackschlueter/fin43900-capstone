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
            summary = run_fcff_gap_review(call=fake, runs_dir=Path(tmp), adjustments=[])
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


class AnalystAdjustmentTests(unittest.TestCase):
    """The recorded tax adjustment. No API calls."""
    FIGURES = {"fy2026_actual_fcff": 9491.2, "fy2027_forecast_fcff": 6004.58, "gap": 3486.62}
    TAX_ITEM = {"category": "tax", "direction": "raises_fy2026", "amount_usd_millions": 83,
                "quote": "The effective tax rate for 2026 was favorably impacted by net discrete tax benefits of $83 and $72",
                "page": 28}
    RUN = "20261209T214254Z"

    def setUp(self):
        self.adjustments = fcff_gap.load_adjustments()
        self.verified = guard(reply(GOOD_ITEM, self.TAX_ITEM), TEXT)
        self.assertTrue(self.verified["passed"], self.verified["reasons"])

    def test_recorded_adjustment_is_the_tax_entry(self):
        self.assertEqual(len(self.adjustments), 1)
        adj = self.adjustments[0]
        self.assertEqual((adj["target"]["category"], adj["method"], adj["reviewer"]),
                         ("tax", "provision_vs_forecast_rate", "Jack Schlueter"))

    def test_amount_computed_from_saved_inputs(self):
        income = json.loads(fcff_gap.REPORTED.read_text())["income_statement"]
        rate = json.loads(fcff_gap.ASSUMPTIONS.read_text())["base_assumptions"]["TAX_RATE"]
        expected = round(rate * income["income_before_income_taxes"] - income["provision_for_income_taxes"], 2)
        self.assertEqual(fcff_gap.provision_vs_forecast_rate(), expected)
        self.assertEqual(expected, 37.75)

    def test_adjustment_applies_once(self):
        r = reconcile(self.verified, self.FIGURES, self.adjustments)
        self.assertEqual(len(r["adjustments_applied"]), 1)
        a = r["adjustments_applied"][0]
        self.assertEqual((a["original_ai_amount"], a["adjusted_amount"]), (83, 37.75))
        self.assertEqual(r["by_category"]["tax"]["net"], 83)              # pre-adjustment kept
        self.assertEqual(r["adjusted"]["by_category"]["tax"]["net"], 37.75)
        self.assertEqual(self.verified["items"][1]["amount_usd_millions"], 83)  # input not mutated
        self.assertEqual(reconcile(self.verified, self.FIGURES, self.adjustments), r)  # repeatable
        with self.assertRaises(ValueError):                                # a second copy cannot re-apply
            reconcile(self.verified, self.FIGURES, self.adjustments * 2)

    def test_status_shows_original_adjusted_and_both_totals(self):
        status = reconcile(self.verified, self.FIGURES, self.adjustments)["status"]
        for text in ("83.00 -> 37.75", "After adjustment", "not resolved", "2,838.00",
                     "Reason: " + self.adjustments[0]["reason"]):
            self.assertIn(text, status)

    def test_missing_target_fails_loudly(self):
        no_tax = guard(reply(GOOD_ITEM), TEXT)
        with self.assertRaisesRegex(ValueError, "found 0"):
            reconcile(no_tax, self.FIGURES, self.adjustments)
        two_tax = guard(reply(GOOD_ITEM, self.TAX_ITEM, self.TAX_ITEM), TEXT)
        with self.assertRaisesRegex(ValueError, "found 2"):
            reconcile(two_tax, self.FIGURES, self.adjustments)

    def test_mismatched_target_fails_loudly(self):
        other = guard(reply(dict(self.TAX_ITEM, amount_usd_millions=72)), TEXT)
        with self.assertRaisesRegex(ValueError, "recorded target is 83"):
            reconcile(other, self.FIGURES, self.adjustments)
        bad_method = [dict(self.adjustments[0], method="guess")]
        with self.assertRaisesRegex(ValueError, "unknown method"):
            reconcile(self.verified, self.FIGURES, bad_method)

    def test_ai_output_files_never_modified(self):
        import hashlib, shutil
        originals = sorted(fcff_gap.RUNS.glob(f"{self.RUN}_attempt*"))
        self.assertTrue(originals)
        digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
        before = {p.name: digest(p) for p in originals}
        with tempfile.TemporaryDirectory() as tmp:
            for p in originals:
                shutil.copy(p, tmp)
            fcff_gap.reconcile_saved_run(self.RUN, Path(tmp))
            self.assertEqual({n: digest(Path(tmp) / n) for n in before}, before)
        self.assertEqual({p.name: digest(p) for p in originals}, before)


class SavedRunGuardRerunTests(unittest.TestCase):
    """reconcile_saved_run() re-runs guard() on the saved raw output. Temp copies only; no API calls."""
    RUN = "20261209T214254Z"

    def copy_run(self, tmp):
        import shutil
        for p in fcff_gap.RUNS.glob(f"{self.RUN}_*"):
            shutil.copy(p, tmp)
        return Path(tmp) / f"{self.RUN}_attempt1_raw.txt"

    def test_untampered_copy_passes_guard_rerun(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.copy_run(tmp)
            result = fcff_gap.reconcile_saved_run(self.RUN, Path(tmp))
        self.assertIn("PASSED", result["guard_rerun"])
        self.assertEqual(result["adjusted"]["unexplained"], 1662.87)

    def test_tampered_raw_output_fails_loudly(self):
        tampers = {
            "invented quote": ("we began filing for refunds", "we began filing for rebates"),
            "invented number": ('"amount_usd_millions": 2755', '"amount_usd_millions": 2855'),
            "wrong page": ('"page": 41', '"page": 40'),
            "malformed JSON": ('"items": [', '"items": [[['),
        }
        for name, (old, new) in tampers.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                raw = self.copy_run(tmp)
                text = raw.read_text(encoding="utf-8")
                self.assertIn(old, text)
                raw.write_text(text.replace(old, new, 1), encoding="utf-8")
                with self.assertRaises(fcff_gap.GuardRejected):
                    fcff_gap.reconcile_saved_run(self.RUN, Path(tmp))

    def test_saved_guard_file_is_not_trusted(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = self.copy_run(tmp)
            raw.write_text(raw.read_text(encoding="utf-8").replace('"page": 41', '"page": 40', 1), encoding="utf-8")
            guard_file = Path(tmp) / f"{self.RUN}_attempt1_guard.json"
            self.assertTrue(json.loads(guard_file.read_text())["passed"])  # saved file still says PASSED
            with self.assertRaises(fcff_gap.GuardRejected):
                fcff_gap.reconcile_saved_run(self.RUN, Path(tmp))


if __name__ == "__main__":
    unittest.main()
