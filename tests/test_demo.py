"""Meaningful adapter and Streamlit integration checks on the actual pilot."""
import copy
import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import demo_backend as demo


class DemoAdapterTests(unittest.TestCase):
    def test_metadata_has_all_four_videos_and_actual_paths(self):
        settings = demo.load_settings()
        metadata = demo.load_metadata(settings["metadata_path"])
        self.assertEqual(set(metadata), {"v01", "v02", "v03", "v04"})
        for row in metadata.values():
            self.assertTrue(demo.project_path(row["video_path"]).is_file())

    def test_empty_metadata_and_duplicate_ids_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "metadata.csv"
            header = ["video_id", "title", "video_path", "pdf_path", "duration_seconds"]
            source.write_text(",".join(header) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(demo.DemoError, "Metadata"):
                demo.load_metadata("metadata.csv", root=root)
            with source.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(header)
                writer.writerows([["v01", "Title", "video.mp4", "slide.pdf", "100"]] * 2)
            with self.assertRaises(demo.DemoError):
                demo.load_metadata("metadata.csv", root=root)

    def test_missing_index_and_outside_paths_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with self.assertRaises(demo.DemoError):
                demo.index_context("index/not_built", root=root)
            with self.assertRaises(demo.DemoError):
                demo.project_path("../elsewhere.mp4", root=root, must_exist=False)

    def test_results_use_metadata_and_pre_roll_and_keep_raw_evidence(self):
        rows = json.loads((ROOT / "index/tfidf/TFIDF-v01-001/segments.json").read_text(encoding="utf-8"))
        metadata = demo.load_metadata("data/pilots/metadata.csv")
        selected = [rows[0], rows[19], rows[45], rows[-1]]
        prepared = demo.prepare_results(selected, metadata, 2)
        self.assertEqual([row["playback_start"] for row in prepared], [0, 378, 898, 978])
        for before, after in zip(selected, prepared):
            self.assertEqual(before["asr_text"], after["asr_text"])
            self.assertEqual(before["ocr_text"], after["ocr_text"])
            self.assertEqual(after["title"], metadata["v01"]["title"])
            self.assertTrue(Path(after["resolved_video"]).is_file())
            self.assertTrue(Path(after["resolved_thumbnail"]).is_file())

    def test_bad_metadata_video_and_time_rejected(self):
        row = json.loads((ROOT / "index/tfidf/TFIDF-v01-001/segments.json").read_text(encoding="utf-8"))[0]
        metadata = demo.load_metadata("data/pilots/metadata.csv")
        with self.assertRaises(demo.DemoError):
            demo.prepare_results([{**row, "video_path": "different.mp4"}], metadata, 2)
        with self.assertRaises(demo.DemoError):
            demo.prepare_results([{**row, "end": 10000}], metadata, 2)
        with self.assertRaises(demo.DemoError):
            demo.prepare_results([{**row, "start": float("nan")}], metadata, 2)
        absent = copy.deepcopy(metadata)
        absent["v01"]["video_path"] = "missing.mp4"
        with self.assertRaises(demo.DemoError):
            demo.prepare_results([{**row, "video_path": "missing.mp4"}], absent, 2)

    def test_cache_signature_changes_when_source_stat_changes(self):
        settings = demo.load_settings()
        first = demo.index_context(settings["indexes"]["tfidf"])
        self.assertEqual(first["signature"], demo.index_context(settings["indexes"]["tfidf"])["signature"])
        original = demo.file_stamp
        with patch.object(demo, "file_stamp", side_effect=lambda path: (*original(path)[:2], original(path)[2] + 1)):
            self.assertNotEqual(first["signature"], demo.index_context(settings["indexes"]["tfidf"])["signature"])


class DemoAppTests(unittest.TestCase):
    def setUp(self):
        baseline = json.loads((ROOT / "config/app_pilot_v01_baseline.json").read_text(encoding="utf-8"))
        self.settings_patch = patch.object(demo, "load_settings", return_value=baseline)
        self.settings_patch.start()
        self.addCleanup(self.settings_patch.stop)

    @classmethod
    def setUpClass(cls):
        import streamlit as st
        st.cache_resource.clear()

    def app(self):
        from streamlit.testing.v1 import AppTest
        return AppTest.from_file(ROOT / "src/app.py", default_timeout=60).run()

    def submit(self, app, query, method="tfidf", mode="both"):
        app.text_input(key="query_input").set_value(query)
        app.selectbox(key="method_input").set_value(method)
        app.selectbox(key="mode_input").set_value(mode)
        app.button[0].click().run()
        self.assertFalse(app.exception)
        return app

    def test_both_methods_three_modes_cached_and_player_replay(self):
        constructed = []
        original = demo.SearchResource
        def create(method, index_dir):
            constructed.append(method)
            return original(method, index_dir)
        with patch.object(demo, "SearchResource", side_effect=create):
            app = self.app()
            self.assertFalse(app.exception)
            self.assertFalse(app.get("video"))
            for method in ("tfidf", "e5"):
                for mode in ("both", "speech", "slide"):
                    self.submit(app, "Spotify", method, mode)
                    run = app.session_state["search_run"]
                    self.assertEqual((run["method"], run["mode"]), (method, mode))
                    self.assertEqual(run["results"][0]["start"], 900)
                    self.assertEqual(app.get("video")[0].proto.start_time, 898)
                    self.assertFalse(app.get("video")[0].proto.autoplay)
            self.assertEqual(constructed, ["tfidf", "e5"])
            before = app.session_state["playback_nonce"]
            app.button[1].click().run()
            self.assertFalse(app.exception)
            self.assertEqual(app.session_state["playback_nonce"], before + 1)
            self.assertTrue(app.get("video")[0].proto.autoplay)
            app.button[1].click().run()
            self.assertEqual(app.session_state["playback_nonce"], before + 2)
            self.assertEqual(constructed, ["tfidf", "e5"])

    def test_five_hits_source_evidence_selection_and_video_proto(self):
        app = self.app()
        predictions = json.loads((ROOT / "results/tfidf/TFIDF-v01-001/predictions.json").read_text(encoding="utf-8"))
        for query in predictions["queries"][:6]:
            if query["query"] == "Spotify":
                continue
            self.submit(app, query["query"])
            run = app.session_state["search_run"]
            self.assertTrue(run["results"])
            row = run["results"][0]
            expected = next(item for item in query["runs"] if item["mode"] == "both")["results"][0]
            self.assertEqual(row["segment_id"], expected["segment_id"])
            self.assertEqual(row["asr_text"], expected["asr_text"])
            self.assertEqual(row["ocr_text"], expected["ocr_text"])
            self.assertEqual(app.get("video")[0].proto.start_time, row["playback_start"])
            self.assertIn(".mp4", app.get("video")[0].proto.url)
            if len(run["results"]) > 1:
                app.button[2].click().run()
                self.assertEqual(app.session_state["selected_segment"], run["results"][1]["segment_id"])
                self.assertEqual(app.get("video")[0].proto.start_time, run["results"][1]["playback_start"])

    def test_empty_no_match_long_query_and_missing_data_messages(self):
        app = self.app()
        self.submit(app, "  ")
        self.assertTrue(app.warning)
        self.assertFalse(app.get("video"))
        self.submit(app, "zzqvxyzzqvunseenlexeme")
        self.assertEqual(app.session_state["search_run"]["results"], [])
        self.assertFalse(app.get("video"))
        self.submit(app, "alpha " * 600, method="e5")
        self.assertTrue(app.error)
        self.assertFalse(app.get("video"))
        with patch.object(demo, "index_context", side_effect=demo.DemoError("Chưa có chỉ mục cho phương pháp này.")):
            app.run()
            self.assertTrue(app.error)
            self.assertFalse(app.exception)
        with patch.object(demo, "load_metadata", side_effect=demo.DemoError("Metadata chưa có bài giảng.")):
            app.run()
            self.assertTrue(app.error)
            self.assertFalse(app.exception)
        app.run()  # Restore the normal page after the simulated metadata stop.
        self.submit(app, "multimedia")
        original_is_file = Path.is_file
        with patch.object(Path, "is_file", lambda path: False if path.suffix == ".jpg" else original_is_file(path)):
            app.run()
            self.assertFalse(app.exception)
            self.assertTrue(app.get("video"))
            self.assertTrue(app.info)


if __name__ == "__main__":
    unittest.main()
