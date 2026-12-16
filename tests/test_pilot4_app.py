"""The active app uses both four-video indexes; v01 regression tests stay separate."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


class Pilot4AppTests(unittest.TestCase):
    def test_active_four_video_search_and_source_switch(self):
        from streamlit.testing.v1 import AppTest
        from demo_backend import load_settings
        settings = load_settings()
        self.assertEqual(settings["indexes"]["tfidf"], "index/tfidf/TFIDF-pilot4-001")
        self.assertEqual(settings["indexes"]["e5"], "index/embeddings/E5-pilot4-001")
        records = json.loads((ROOT / settings["indexes"]["tfidf"] / "segments.json").read_text(encoding="utf-8"))
        lookup = {row["segment_id"]: row for row in records}
        self.assertEqual({row["video_id"] for row in records}, {"v01", "v02", "v03", "v04"})
        app = AppTest.from_file(ROOT / "src/app.py", default_timeout=60).run()
        self.assertFalse(app.exception)
        self.assertTrue(any("4 bài giảng" in row.value for row in app.caption))
        videos, urls = set(), set()
        for query in ("Spotify", "Sampling", "Linear regression", "Machine Learning"):
            app.text_input(key="query_input").set_value(query)
            app.selectbox(key="method_input").set_value("tfidf")
            app.selectbox(key="mode_input").set_value("slide")
            app.button[0].click().run()
            self.assertFalse(app.exception)
            result = app.session_state["search_run"]["results"][0]
            source = lookup[result["segment_id"]]
            self.assertEqual(result["asr_text"], source["asr_text"])
            self.assertEqual(result["ocr_text"], source["ocr_text"])
            self.assertTrue(Path(result["resolved_video"]).is_file())
            self.assertEqual(app.get("video")[0].proto.start_time, max(0, int(result["start"] - 2)))
            videos.add(result["video_id"])
            urls.add(app.get("video")[0].proto.url)
        self.assertGreaterEqual(len(videos), 2)
        self.assertGreaterEqual(len(urls), 2)
        app.text_input(key="query_input").set_value("Spotify")
        app.selectbox(key="method_input").set_value("e5")
        app.selectbox(key="mode_input").set_value("both")
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertTrue(app.session_state["search_run"]["results"])


if __name__ == "__main__":
    unittest.main()
