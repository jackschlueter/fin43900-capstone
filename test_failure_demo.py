"""The cross-component check fails on the rates the original projects used. No model runs."""

import unittest
from unittest import mock

import failure_demo
import system


class FailureDemoTests(unittest.TestCase):
    def test_original_projects_fail_with_date_vintage_and_rate_reasons(self):
        with mock.patch.object(system, "run_costco") as costco, mock.patch.object(system, "run_meridian") as meridian:
            demo = failure_demo.run_demo()
        costco.assert_not_called()
        meridian.assert_not_called()
        self.assertEqual(demo["verdict"], "FAIL")
        self.assertEqual(demo["reasons"], [
            "costco used vintage='none (U.S. Treasury daily par yield curve, read directly)'; config says '2026-11-03'",
            "meridian used decision_date='2026-10-31'; config says '2026-10-16'",
            "meridian used rate_observation_date='2026-10-29'; config says '2026-10-16'",
            "meridian used vintage='2026-10-31'; config says '2026-11-03'",
            "meridian used rate=0.0498; config says 0.0509",
        ])

    def test_inputs_are_the_original_projects_rates(self):
        self.assertEqual((failure_demo.ORIGINAL_INPUTS["costco"]["rate"],
                          failure_demo.ORIGINAL_INPUTS["costco"]["rate_observation_date"]), (0.0509, "2026-10-16"))
        self.assertEqual((failure_demo.ORIGINAL_INPUTS["meridian"]["rate"],
                          failure_demo.ORIGINAL_INPUTS["meridian"]["rate_observation_date"],
                          failure_demo.ORIGINAL_INPUTS["meridian"]["vintage"]), (0.0498, "2026-10-29", "2026-10-31"))

    def test_saved_record_matches_the_check(self):
        text = failure_demo.RECORD.read_text(encoding="utf-8")
        self.assertIn("**Verdict: FAIL**", text)
        for reason in failure_demo.run_demo()["reasons"]:
            self.assertIn(reason, text)


class FailureDemoWriteTests(unittest.TestCase):
    """Default run prints only; --write-record writes. The committed record is never touched here."""

    def test_default_run_writes_nothing(self):
        import contextlib, io
        before = failure_demo.RECORD.read_bytes()
        with mock.patch.object(failure_demo, "write_record") as write, contextlib.redirect_stdout(io.StringIO()) as out:
            demo = failure_demo.main([])
        write.assert_not_called()
        self.assertEqual(demo["verdict"], "FAIL")
        self.assertIn("Nothing written", out.getvalue())
        self.assertEqual(failure_demo.RECORD.read_bytes(), before)

    def test_write_record_flag_writes_the_record(self):
        import contextlib, io, tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "record.md"
            real_write = failure_demo.write_record
            with mock.patch.object(failure_demo, "write_record",
                                   side_effect=lambda demo: real_write(demo, "2026-12-09", target)) as write, \
                    contextlib.redirect_stdout(io.StringIO()):
                demo = failure_demo.main(["--write-record"])
            write.assert_called_once()
            text = target.read_text(encoding="utf-8")
        self.assertIn("**Verdict: FAIL**", text)
        for reason in demo["reasons"]:
            self.assertIn(reason, text)


if __name__ == "__main__":
    unittest.main()
