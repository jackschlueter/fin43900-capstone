"""The Streamlit app runs end to end with no API key. Uses Streamlit's AppTest; no API calls."""

import os
import unittest
from pathlib import Path
from unittest import mock

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parent


class AppTests(unittest.TestCase):
    def test_app_runs_without_key_and_shows_all_tabs(self):
        with mock.patch.dict(os.environ, {"GENAI_API_KEY": ""}):
            at = AppTest.from_file("app.py", default_timeout=120).run()
        self.assertFalse(at.exception, [e.value for e in at.exception])
        self.assertEqual([t.label for t in at.tabs],
                         ["Baseline", "Rate link and cross-check", "Locked experiment", "FCFF reconciliation"])
        text = " ".join(m.value for m in at.markdown)
        memo = (ROOT / "docs" / "decision-memo.md").read_text(encoding="utf-8").split("\n")
        ai_statement, education = memo[8], memo[10]
        self.assertTrue(ai_statement.startswith("I used Claude Code") and education.startswith("Education, not"))
        self.assertIn(ai_statement + "\n\n" + education, [m.value for m in at.markdown])  # word for word
        readme = (ROOT / "README.md").read_text(encoding="utf-8").split("\n")
        self.assertIn(ai_statement, readme)
        self.assertIn(education, readme)
        self.assertTrue(any("Cross-component check: PASS" in s.value for s in at.success))
        failure = [e.value for e in at.tabs[1].error]
        self.assertTrue(failure and failure[0].startswith("Cross-component check: FAIL"), failure)
        self.assertIn("meridian used rate=0.0498; config says 0.0509", failure[0])
        self.assertTrue(any("saved: guard-verified run" in i.value for i in at.info))
        self.assertTrue(any("the gap is not resolved" in w.value for w in at.warning))
        self.assertTrue(any("guard re-run: PASSED" in m.value for m in at.markdown))
        items = at.tabs[3].table[0].value  # st.table wraps the full verbatim quotes
        self.assertIn("Verbatim quote", items.columns)
        self.assertEqual(list(items["AI amount ($M)"]), ["184.00", "83.00", "2,755.00", "1,153.00"])
        self.assertEqual(list(items["Used amount ($M)"]), ["184.00", "37.75", "2,755.00", "1,153.00"])
        totals = at.tabs[3].dataframe[0].value.set_index("Category")
        self.assertEqual(totals.loc["Not accounted for"].tolist(), ["1,617.62", "1,662.87"])
        self.assertEqual(totals.loc["Verified items, net"].tolist(), ["1,869.00", "1,823.75"])
        statements_index = next(i for i, m in enumerate(at.main) if getattr(m, "value", "").startswith("I used Claude Code"))
        tabs_index = next(i for i, m in enumerate(at.main) if type(m).__name__ == "Tab")
        self.assertLess(statements_index, tabs_index)  # statements sit above the tabs


if __name__ == "__main__":
    unittest.main()
