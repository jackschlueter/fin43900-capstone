"""The Streamlit app runs end to end with no API key. Uses Streamlit's AppTest; no API calls."""

import os
import unittest
from unittest import mock

from streamlit.testing.v1 import AppTest


class AppTests(unittest.TestCase):
    def test_app_runs_without_key_and_shows_all_tabs(self):
        with mock.patch.dict(os.environ, {"GENAI_API_KEY": ""}):
            at = AppTest.from_file("app.py", default_timeout=120).run()
        self.assertFalse(at.exception, [e.value for e in at.exception])
        self.assertEqual([t.label for t in at.tabs],
                         ["Baseline", "Rate link and cross-check", "Locked experiment", "FCFF reconciliation"])
        text = " ".join(m.value for m in at.markdown)
        self.assertIn("**AI use.**", text)
        self.assertIn("**Education, not investment advice.**", text)
        self.assertTrue(any("Cross-component check: PASS" in s.value for s in at.success))
        self.assertTrue(any("saved: guard-verified run" in i.value for i in at.info))
        self.assertTrue(any("the gap is not resolved" in w.value for w in at.warning))


if __name__ == "__main__":
    unittest.main()
