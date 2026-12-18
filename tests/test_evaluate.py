import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import evaluate as ev  # noqa: E402

PROTOCOL = json.loads((ROOT / "config/eval_pilot.json").read_text(encoding="utf-8"))
PROTOCOL = {**PROTOCOL, "bootstrap": {**PROTOCOL["bootstrap"], "samples": 500}}


def segment(seg_id, video, start, end, asr="", ocr=""):
    return {"segment_id": seg_id, "video_id": video, "start": start, "end": end, "asr_text": asr, "ocr_text": ocr}


class FakeRetriever:
    """Returns a fixed ranking per (query, mode); counts calls for timing checks."""
    def __init__(self, records, rankings):
        self.records, self.rankings, self.calls = records, rankings, 0
        self.metadata = {"index_id": "fake"}

    def search(self, query, mode="both", top_k=5, *, deduplicate=None):
        self.calls += 1
        ids = self.rankings.get((query, mode), [])
        lookup = {row["segment_id"]: row for row in self.records}
        return [{**lookup[i], "score": 1 - n / 100, "score_speech": 0.0, "score_slide": 0.0}
                for n, i in enumerate(ids[:top_k])]


class JudgingTests(unittest.TestCase):
    def test_overlap_over_shorter_threshold(self):
        answer = {"video_id": "v01", "start": 70.0, "end": 145.0}
        self.assertTrue(ev.is_relevant(segment("a", "v01", 60, 90), answer, "overlap_over_shorter", 0.5))   # 20/30
        self.assertFalse(ev.is_relevant(segment("b", "v01", 50, 80), answer, "overlap_over_shorter", 0.5))  # 10/30
        self.assertFalse(ev.is_relevant(segment("c", "v02", 70, 100), answer, "overlap_over_shorter", 0.5))
        self.assertTrue(ev.is_relevant(segment("b", "v01", 50, 80), answer, "any_overlap", 0.0))

    def test_short_answer_inside_long_segment_counts(self):
        answer = {"video_id": "v01", "start": 100.0, "end": 110.0}
        self.assertTrue(ev.is_relevant(segment("a", "v01", 90, 120), answer, "overlap_over_shorter", 0.5))
        self.assertFalse(ev.is_relevant(segment("a", "v01", 90, 120), answer, "overlap_over_segment", 0.8))

    def test_touching_intervals_do_not_count(self):
        answer = {"video_id": "v01", "start": 30.0, "end": 60.0}
        self.assertFalse(ev.is_relevant(segment("a", "v01", 0, 30), answer, "any_overlap", 0.0))

    def test_metrics_first_hit_rank(self):
        answers = [{"video_id": "v01", "start": 100.0, "end": 130.0}]
        results = [segment("x", "v02", 0, 30), segment("y", "v01", 0, 30), segment("z", "v01", 100, 130)]
        metrics = ev.query_metrics(results, answers, PROTOCOL, "overlap_over_shorter", 0.5)
        self.assertEqual(metrics["first_hit_rank"], 3)
        self.assertEqual(metrics["success@1"], 0)
        self.assertEqual(metrics["success@5"], 1)
        self.assertAlmostEqual(metrics["rr@10"], 1 / 3)

    def test_miss_beyond_mrr_cutoff_is_zero(self):
        answers = [{"video_id": "v01", "start": 500.0, "end": 530.0}]
        results = [segment(str(i), "v01", i * 20, i * 20 + 30) for i in range(12)] + [segment("hit", "v01", 500, 530)]
        metrics = ev.query_metrics(results, answers, PROTOCOL, "overlap_over_shorter", 0.5)
        self.assertEqual(metrics["rr@10"], 0.0)

    def test_playback_window(self):
        answer = {"video_id": "v01", "start": 100.0, "end": 130.0}
        self.assertTrue(ev.playback_on_time(segment("a", "v01", 100, 130), answer, PROTOCOL))   # plays at 98
        self.assertTrue(ev.playback_on_time(segment("a", "v01", 97, 127), answer, PROTOCOL))    # plays at 95
        self.assertFalse(ev.playback_on_time(segment("a", "v01", 90, 120), answer, PROTOCOL))   # plays at 88
        self.assertEqual(ev.playback_point(segment("a", "v01", 1.5, 30), 2), 0)

    def test_bootstrap_ci_contains_mean(self):
        low, high = ev.bootstrap_ci([0, 1, 1, 0, 1], 1000, 1, 0.95)
        self.assertLessEqual(low, 0.6)
        self.assertGreaterEqual(high, 0.6)
        self.assertEqual(ev.bootstrap_ci([1, 1, 1], 100, 1, 0.95), (1.0, 1.0))


class RunTests(unittest.TestCase):
    def setUp(self):
        self.records = [segment("s1", "v01", 0, 30, "giới thiệu môn học", "Nội dung"),
                        segment("s2", "v01", 20, 50, "multimedia là gì", "Multimedia"),
                        segment("s3", "v01", 40, 70, "beauty media", "Spotify"),
                        segment("s4", "v02", 0, 30, "học máy", "Machine Learning")]
        self.queries = [{"query_id": "q1", "query": "Multimedia là gì?", "query_type": "keyword",
                         "evidence_source": "both", "answer_seconds": 30.0},
                        {"query_id": "q2", "query": "Spotify", "query_type": "keyword",
                         "evidence_source": "slide", "answer_seconds": 400.0}]
        self.answers = {"q1": [{"video_id": "v01", "start": 20.0, "end": 50.0}],
                        "q2": [{"video_id": "v01", "start": 40.0, "end": 440.0}]}
        tfidf = {("Multimedia là gì?", m): ["s2", "s1"] for m in ev.MODES}
        tfidf.update({("Spotify", "speech"): [], ("Spotify", "slide"): ["s3"], ("Spotify", "both"): ["s3"]})
        e5 = {("Multimedia là gì?", m): ["s4", "s1", "s2"] for m in ev.MODES}
        e5.update({("Spotify", m): ["s4", "s3"] for m in ev.MODES})
        self.retrievers = {"tfidf": FakeRetriever(self.records, tfidf), "e5": FakeRetriever(self.records, e5)}

    def test_evaluate_and_aggregate(self):
        run = ev.evaluate(self.retrievers, self.queries, self.answers, PROTOCOL)
        self.assertEqual(len(run["per_query"]), 2 * 3 * 2)
        row = next(r for r in run["per_query"] if r["method"] == "tfidf" and r["mode"] == "speech" and r["query_id"] == "q2")
        self.assertEqual((row["success@5"], row["returned"], row["long_answer"]), (0, 0, 1))
        error = next(e for e in run["errors"] if e["method"] == "tfidf" and e["mode"] == "speech")
        self.assertTrue(error["goi_y_tu_dong"].startswith("asr_hoac_tu_vung"))
        metrics = ev.aggregate(run["per_query"], run["timings"], PROTOCOL)
        tfidf_both = next(m for m in metrics if m["method"] == "tfidf" and m["mode"] == "both" and m["subset"] == "all")
        e5_both = next(m for m in metrics if m["method"] == "e5" and m["mode"] == "both" and m["subset"] == "all")
        self.assertEqual(tfidf_both["mrr@10"], 1.0)
        self.assertAlmostEqual(e5_both["mrr@10"], (1 / 3 + 1 / 2) / 2, places=4)
        short = next(m for m in metrics if m["method"] == "tfidf" and m["mode"] == "both" and m["subset"] == "short_answer")
        self.assertEqual(short["queries"], 1)
        comparison = {c["mode"]: c for c in ev.paired_comparison(run["per_query"], PROTOCOL)}
        self.assertEqual(comparison["both"]["tfidf_better"], 2)

    def test_timing_uses_warmup_and_repeats(self):
        ev.evaluate({"tfidf": self.retrievers["tfidf"]}, self.queries, self.answers, PROTOCOL, modes=("both",))
        warm, repeats = PROTOCOL["timing"]["warmup_queries"], PROTOCOL["timing"]["repeats"]
        # warm-up + repeats per query + one full ranking per query for diagnostics
        self.assertEqual(self.retrievers["tfidf"].calls, warm + len(self.queries) * (repeats + 1))

    def test_cli_writes_outputs_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "q.csv").write_text("query_id,query,video_id,start_seconds,end_seconds,query_type,evidence_source\n"
                "q1,Multimedia là gì?,v01,20,50,keyword,both\nq2,Spotify,v01,40,440,keyword,slide\n", encoding="utf-8")
            (tmp / "meta.csv").write_text("video_id,title,video_path,pdf_path,duration_seconds\n"
                "v01,A,a.mp4,a.pdf,1000\nv02,B,b.mp4,b.pdf,1000\n", encoding="utf-8")
            factory = lambda methods, *_: {m: self.retrievers[m] for m in methods}
            argv = ["--eval-id", "T1", "--queries", str(tmp / "q.csv"), "--reviews", str(tmp / "none.json"),
                    "--metadata", str(tmp / "meta.csv"), "--output-root", str(tmp / "out"), "--allow-unreviewed"]
            out = ev.main(argv, retriever_factory=factory)
            for name in ("pilot_predictions.csv", "pilot_metrics.csv", "pilot_errors.csv", "pilot_per_query.csv",
                         "summary.json", "BAO_CAO_DANH_GIA.md"):
                self.assertTrue((out / name).is_file(), name)
            summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
            self.assertTrue(summary["unreviewed_labels"])
            with (out / "pilot_metrics.csv").open(encoding="utf-8-sig") as stream:
                self.assertEqual(len(list(csv.DictReader(stream))), 2 * 3 * 3)  # all, short_answer, keyword
            with self.assertRaises(SystemExit):
                ev.main(argv, retriever_factory=factory)

    def test_cli_requires_reviewed_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "q.csv").write_text("query_id,query,video_id,start_seconds,end_seconds,query_type,evidence_source\n"
                "q1,Multimedia là gì?,v01,20,50,keyword,both\n", encoding="utf-8")
            (tmp / "meta.csv").write_text("video_id,title,video_path,pdf_path,duration_seconds\nv01,A,a.mp4,a.pdf,1000\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                ev.main(["--eval-id", "T2", "--queries", str(tmp / "q.csv"), "--reviews", str(tmp / "none.json"),
                         "--metadata", str(tmp / "meta.csv"), "--output-root", str(tmp / "out")],
                        retriever_factory=lambda *a: self.fail("must stop before loading indexes"))


if __name__ == "__main__":
    unittest.main()
