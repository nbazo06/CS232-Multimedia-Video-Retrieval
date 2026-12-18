"""Demo: RRF hybrid method and the lecture filter, on the active app config."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


class DemoHybridTests(unittest.TestCase):
    def test_hybrid_and_lecture_filter(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file(ROOT / "src/app.py", default_timeout=120).run()
        self.assertFalse(app.exception)
        self.assertIn("Lai TF-IDF + E5 (RRF)", app.selectbox(key="method_input").options)
        lectures = app.selectbox(key="lecture_input").options
        self.assertEqual(lectures[0], "Tất cả bài giảng")
        app.text_input(key="query_input").set_value("hồi quy tuyến tính")
        app.selectbox(key="method_input").set_value("rrf")
        app.selectbox(key="mode_input").set_value("both")
        app.button[0].click().run()
        self.assertFalse(app.exception, app.exception)
        run = app.session_state["search_run"]
        self.assertEqual(run["method"], "rrf")
        self.assertTrue(run["results"])
        self.assertTrue(all("components" in row for row in run["results"]))
        everywhere = {row["video_id"] for row in run["results"]}
        for method in ("tfidf", "e5", "rrf"):
            app.selectbox(key="method_input").set_value(method)
            app.selectbox(key="lecture_input").set_value("v01")
            app.button[0].click().run()
            self.assertFalse(app.exception, app.exception)
            run = app.session_state["search_run"]
            self.assertEqual(run["lecture"], "v01")
            self.assertTrue(run["results"])
            self.assertEqual({row["video_id"] for row in run["results"]}, {"v01"}, method)
            self.assertTrue(any("Chỉ bài v01" in c.value for c in app.caption))
        self.assertTrue(everywhere)


if __name__ == "__main__":
    unittest.main()
