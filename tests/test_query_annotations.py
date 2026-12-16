import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from query_annotations import csv_text, read_csv, save_working, validate, working_digest
import query_annotations as annotations


class AnnotationTests(unittest.TestCase):
    def seed(self):
        return {"schema_version": 1, "rows": read_csv((ROOT / "data/pilots/queries_dev.seed.csv").read_text(encoding="utf-8-sig")),
            "reviews": {}, "draft_manifest": json.loads((ROOT / "data/pilots/queries_dev_draft_manifest.json").read_text(encoding="utf-8"))}

    def row(self):
        return {"query_id": "q01", "query": "Câu hỏi, có dấu và \"ngoặc\"\nxuống dòng", "video_id": "v01",
            "start_seconds": "0", "end_seconds": "9.3", "query_type": "paraphrase", "evidence_source": "both"}

    def reviews(self):
        return {"q01": {"author": "A", "reviewer": "B", "human_question_confirmed": True,
            "source_video_verified": True, "cross_reviewed": True}}

    def test_csv_unicode_quotes_newlines_and_schema(self):
        row = self.row()
        self.assertEqual(read_csv("\ufeff" + csv_text([row])), [row])
        with self.assertRaises(ValueError):
            read_csv("query,video\na,b\n")

    def test_zero_start_is_valid_but_blank_zero_length_nan_and_outside_are_not(self):
        row = self.row()
        self.assertTrue(validate([row], self.reviews(), {"v01": 60}, expected_queries=1)["ready_for_evaluation"])
        for start, end in [("", ""), ("0", "0"), ("nan", "9"), ("-1", "9"), ("0", "61"), ("0", "inf")]:
            self.assertFalse(validate([{**row, "start_seconds": start, "end_seconds": end}], self.reviews(), {"v01": 60}, expected_queries=1)["ready_for_evaluation"])

    def test_human_and_different_reviewer_confirmations_are_required(self):
        row, reviews = self.row(), self.reviews()
        for field in ("human_question_confirmed", "source_video_verified", "cross_reviewed"):
            missing = copy.deepcopy(reviews)
            missing["q01"][field] = False
            self.assertFalse(validate([row], missing, {"v01": 60}, expected_queries=1)["ready_for_evaluation"])
        reviews["q01"]["reviewer"] = "a"
        self.assertFalse(validate([row], reviews, {"v01": 60}, expected_queries=1)["ready_for_evaluation"])

    def test_multiple_independent_intervals_allowed_but_duplicate_or_different_question_not(self):
        first = self.row()
        second = {**first, "start_seconds": "13.7", "end_seconds": "21.2", "evidence_source": "speech"}
        self.assertTrue(validate([first, second], self.reviews(), {"v01": 60}, expected_queries=1)["ready_for_evaluation"])
        self.assertFalse(validate([first, first], self.reviews(), {"v01": 60}, expected_queries=1)["ready_for_evaluation"])
        self.assertFalse(validate([first, {**second, "query": "Different"}], self.reviews(), {"v01": 60}, expected_queries=1)["ready_for_evaluation"])

    def test_provided_twenty_drafts_are_not_ready_ground_truth(self):
        rows = read_csv((ROOT / "data/pilots/queries_dev.seed.csv").read_text(encoding="utf-8-sig"))
        report = validate(rows, {}, {"v01": 1010, "v02": 1353, "v03": 983, "v04": 1226})
        self.assertEqual(report["query_count"], 20)
        self.assertEqual(report["query_types"], {"keyword": 10, "paraphrase": 10})
        self.assertFalse(report["ready_for_evaluation"])
        self.assertTrue(all(not row["start_seconds"] and not row["end_seconds"] and not row["evidence_source"] for row in rows))

    def test_backups_and_concurrent_session_conflicts(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            first = {"schema_version": 1, "rows": [self.row()], "reviews": {}}
            digest = save_working(first, None, root=root)
            self.assertEqual(working_digest(root), digest)
            second = {**first, "reviews": self.reviews()}
            second_digest = save_working(second, digest, root=root)
            history = list((root / "results/query_annotation/revisions").glob("*.json"))
            self.assertEqual(len(history), 1)
            self.assertEqual(json.loads(history[0].read_text(encoding="utf-8")), first)
            with self.assertRaises(ValueError):
                save_working(first, digest, root=root)
            self.assertEqual(working_digest(root), second_digest)

    def test_annotation_app_initially_blocks_final_exports(self):
        from streamlit.testing.v1 import AppTest
        with patch.object(annotations, "load_working", side_effect=self.seed):
            app = AppTest.from_file(ROOT / "src/label_app.py", default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertTrue(app.warning)
        self.assertEqual(len(app.get("video")), 1)
        downloads = app.get("download_button")
        self.assertEqual(len(downloads), 3)
        self.assertFalse(downloads[0].proto.disabled)
        self.assertTrue(downloads[1].proto.disabled)
        self.assertTrue(downloads[2].proto.disabled)

    def test_annotation_save_add_interval_and_invalidate_old_cross_review(self):
        from streamlit.testing.v1 import AppTest
        original_digest = annotations.working_digest
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch.object(annotations, "load_working", side_effect=self.seed), \
                    patch.object(annotations, "working_digest", side_effect=lambda root=ROOT: None if root == ROOT else original_digest(root)), \
                    patch.object(annotations, "save_working", side_effect=lambda value, digest: save_working(value, digest, root=root)):
                app = AppTest.from_file(ROOT / "src/label_app.py", default_timeout=30).run()
                app.number_input(key="start_dev01_0").set_value(0.0)
                app.number_input(key="end_dev01_0").set_value(8.5)
                app.selectbox(key="evidence_dev01_0").set_value("speech")
                next(item for item in app.text_input if item.label == "Người kiểm tra chéo").set_value("B")
                for item in app.checkbox:
                    if not item.label.startswith("Bỏ khoảng"):
                        item.check()
                next(item for item in app.button if item.label == "Lưu câu này").click().run()
                self.assertFalse(app.exception)
                saved = json.loads((root / "data/pilots/annotation_working.json").read_text(encoding="utf-8"))
                self.assertEqual(saved["rows"][0]["start_seconds"], 0.0)
                self.assertTrue(saved["reviews"]["dev01"]["cross_reviewed"])
                app.text_area[0].set_value("Một câu hỏi đã được sửa lại")
                next(item for item in app.button if item.label == "Lưu và thêm một khoảng đáp án").click().run()
                self.assertFalse(app.exception)
                saved = json.loads((root / "data/pilots/annotation_working.json").read_text(encoding="utf-8"))
                self.assertEqual(len([row for row in saved["rows"] if row["query_id"] == "dev01"]), 2)
                self.assertFalse(saved["reviews"]["dev01"]["cross_reviewed"])


if __name__ == "__main__":
    unittest.main()
