"""RRF hybrid and lecture filter: same rankings as the locked retrievers where they overlap."""
import csv
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

TFIDF = ROOT / "index/tfidf/TFIDF-pilot8-small-001"
E5 = ROOT / "index/embeddings/E5-pilot8-small-001"
QUERY_FILES = ("data/pilots/queries_dev.csv", "data/pilots/queries_test.csv")


def load_queries():
    texts = []
    for name in QUERY_FILES:
        with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
            texts += [row["query"] for row in csv.DictReader(stream)]
    return list(dict.fromkeys(texts)) + ["", "   ", "zzzz qqqq xyzw"]


def key(rows):
    return [(row["segment_id"], round(row["score"], 9), round(row["score_speech"], 9), round(row["score_slide"], 9))
            for row in rows]


@unittest.skipUnless(TFIDF.is_dir() and E5.is_dir(), "8-video indexes not built")
class HybridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tfidf_retriever import TFIDFRetriever
        from semantic_retriever import SemanticRetriever
        from hybrid_retriever import HybridRetriever, e5_model_dir
        cls.tfidf = TFIDFRetriever(TFIDF)
        cls.e5 = SemanticRetriever(E5, model_dir=e5_model_dir(E5))
        cls.hybrid = HybridRetriever(cls.tfidf, cls.e5)
        cls.queries = load_queries()
        cls.videos = sorted({row["video_id"] for row in cls.tfidf.records})

    def test_scoped_search_without_filter_equals_original(self):
        from hybrid_retriever import scoped_search
        for retriever in (self.tfidf, self.e5):
            for query in self.queries:
                for mode in ("speech", "slide", "both"):
                    for dedup in (None, False):
                        with self.subTest(method=retriever.metadata["method"], query=query, mode=mode, dedup=dedup):
                            original = retriever.search(query, mode, 10, deduplicate=dedup)
                            mine = scoped_search(retriever, query, mode, 10, deduplicate=dedup)
                            self.assertEqual(key(mine), key(original))
                            if retriever is self.tfidf and original:
                                self.assertEqual(mine[0]["matched_terms"], original[0]["matched_terms"])

    def test_lecture_filter_equals_full_ranking_restricted(self):
        from hybrid_retriever import scoped_search
        for retriever in (self.tfidf, self.e5):
            for query in self.queries[:25]:
                for mode in ("speech", "both"):
                    full = retriever.search(query, mode, len(retriever.records))
                    for video in ("v02", "v07"):
                        with self.subTest(query=query, mode=mode, video=video):
                            expected = [row for row in full if row["video_id"] == video][:5]
                            self.assertEqual(key(scoped_search(retriever, query, mode, 5, video_ids=[video])), key(expected))

    def test_rrf_scores_match_definition(self):
        from hybrid_retriever import scoped_search
        k = self.hybrid.k
        self.assertEqual(k, json.loads((ROOT / "config/hybrid_rrf.json").read_text(encoding="utf-8"))["k"])
        for query in self.queries[:30]:
            for mode in ("speech", "slide", "both"):
                with self.subTest(query=query, mode=mode):
                    rank_of = {}
                    for name, retriever in (("tfidf", self.tfidf), ("e5", self.e5)):
                        raw = scoped_search(retriever, query, mode, len(retriever.records), deduplicate=False)
                        rank_of[name] = {row["segment_id"]: position for position, row in enumerate(raw, 1)}
                    results = self.hybrid.search(query, mode, 10, deduplicate=False)
                    if not query.strip():
                        self.assertEqual(results, [])
                        continue
                    for row in results:
                        expected = sum(1 / (k + ranks[row["segment_id"]]) for ranks in rank_of.values() if row["segment_id"] in ranks)
                        self.assertAlmostEqual(row["score"], expected, places=12)
                        for name in ("tfidf", "e5"):
                            self.assertEqual(row["components"][name]["rank"], rank_of[name].get(row["segment_id"]))
                    self.assertEqual([row["score"] for row in results], sorted((row["score"] for row in results), reverse=True))

    def test_hybrid_filter_and_dedup(self):
        from retrieval_common import overlap_over_shorter
        for query in self.queries[:20]:
            for video in self.videos:
                results = self.hybrid.search(query, "both", 5, video_ids=[video])
                self.assertTrue(all(row["video_id"] == video for row in results))
                for i, first in enumerate(results):
                    for second in results[i + 1:]:
                        self.assertLess(overlap_over_shorter(first, second), self.hybrid.policy["deduplication"]["overlap_over_shorter_threshold"])
        with self.assertRaises(ValueError):
            self.hybrid.search("entropy", "both", 5, video_ids=["v99"])
        with self.assertRaises(ValueError):
            self.hybrid.search("entropy", "both", 5, video_ids=[])

    def test_lecture_scoped_adapter(self):
        from hybrid_retriever import LectureScoped
        scoped = LectureScoped(self.hybrid, {"Spotify": ["v01"]})
        self.assertTrue(all(row["video_id"] == "v01" for row in scoped.search("Spotify", "both", 5)))
        with self.assertRaises(KeyError):
            scoped.search("không có trong bảng", "both", 5)


if __name__ == "__main__":
    unittest.main()
