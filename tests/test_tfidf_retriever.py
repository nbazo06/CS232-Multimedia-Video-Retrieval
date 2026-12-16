"""Behavior checks for TF-IDF scores, persistence, source freshness and ranking."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unicodedata
import unittest
from unittest.mock import patch

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from retrieval_common import rank_candidates
from segment_data import ROOT, corpus_digest
from tfidf_retriever import TFIDFRetriever, build_index

CONFIG = json.loads((ROOT / "config/tfidf_pilot.json").read_text(encoding="utf-8"))
POLICY = json.loads((ROOT / "config/retrieval_pilot.json").read_text(encoding="utf-8"))


def row(identifier, start, end, speech, slide):
    return {"segment_id": identifier, "video_id": "test", "start": start, "end": end,
            "asr_text": speech, "ocr_text": slide, "search_text": "\n".join(t for t in (speech, slide) if t),
            "thumbnail": "image.jpg", "thumbnail_timestamp": start + 1,
            "thumbnail_frame_id": identifier + "_frame", "thumbnail_state_id": identifier + "_slide" if slide else None,
            "source_flags": {"asr": bool(speech), "ocr": bool(slide)},
            "asr_evidence": [], "ocr_evidence": [{"state_id": identifier + "_slide"}] if slide else [], "ocr_lines": []}


class TFIDFBehaviorTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.index = self.root / "index/tfidf/test_001"
        self.corpus_path = self.root / "processed/segments/test.json"
        self.corpus_path.parent.mkdir(parents=True)
        self.corpus = {"schema_version": 1, "video_id": "test", "title": "Test lecture", "video_path": "test.mp4",
            "duration_seconds": 105, "config": {}, "sources": {}, "segments": [
                row("a", 0, 30, "alpha", ""), row("b", 20, 50, "", "beta"),
                row("c", 60, 90, "dữ liệu", "dữ liệu"), row("empty", 100, 105, "", "")]}
        self.save_corpus()

    def save_corpus(self):
        self.corpus["corpus_id"] = corpus_digest(self.corpus)
        self.corpus_path.write_text(json.dumps(self.corpus, ensure_ascii=False), encoding="utf-8")

    def build(self):
        build_index(["test"], index_dir=self.index, root=self.root, config=CONFIG, policy=POLICY)
        return TFIDFRetriever(self.index, root=self.root)

    def test_separate_modalities_and_missing_source_contributes_zero(self):
        retriever = self.build()
        self.assertEqual([r["segment_id"] for r in retriever.records], ["a", "b", "c"])
        self.assertEqual(retriever.search("alpha", "slide"), [])
        speech = retriever.search("alpha", "speech")[0]
        both = retriever.search("alpha", "both")[0]
        self.assertEqual(both["segment_id"], "a")
        self.assertAlmostEqual(speech["score"], 1)
        self.assertEqual(both["score_slide"], 0)
        self.assertAlmostEqual(both["score"], .5 * speech["score"])
        self.assertAlmostEqual(retriever.search("beta", "both")[0]["score"], .5)

    def test_unicode_case_and_bigram_query_use_same_fitted_vocabulary(self):
        retriever = self.build()
        vocab = retriever.vectorizers["slide"].vocabulary_
        self.assertIn("dữ liệu", vocab)
        expected = retriever.search("dữ liệu", "slide")[0]
        actual = retriever.search(unicodedata.normalize("NFD", "  DỮ\nLIỆU  "), "slide")[0]
        self.assertEqual(actual["segment_id"], expected["segment_id"])
        self.assertAlmostEqual(actual["score"], expected["score"])
        self.assertEqual(retriever.search("du lieu", "slide"), [])

    def test_reload_does_not_fit_and_query_does_not_mutate_index_or_returned_data(self):
        first = self.build()
        expected = first.search("dữ liệu", "both")
        with patch.object(TfidfVectorizer, "fit", side_effect=AssertionError("Unexpected query fit")), \
                patch.object(TfidfVectorizer, "fit_transform", side_effect=AssertionError("Unexpected query fit")):
            loaded = TFIDFRetriever(self.index, root=self.root)
            before = loaded.vectorizers["speech"].idf_.copy()
            actual = loaded.search("dữ liệu", "both")
            loaded.search("newunknownlexeme", "both")
            np.testing.assert_array_equal(before, loaded.vectorizers["speech"].idf_)
        self.assertEqual(actual, expected)
        actual[0]["ocr_evidence"].clear()
        self.assertTrue(loaded.search("dữ liệu", "both")[0]["ocr_evidence"])

    def test_empty_unknown_and_invalid_queries(self):
        retriever = self.build()
        for query in ("", "  \n ", "zzqvxyzzqv", "!!!"):
            self.assertEqual(retriever.search(query), [])
        for kwargs in ({"mode": "asr"}, {"top_k": 0}, {"top_k": -1}, {"top_k": True}):
            with self.assertRaises(ValueError):
                retriever.search("alpha", **kwargs)

    def test_all_slide_text_missing_is_supported(self):
        for record in self.corpus["segments"]:
            record["ocr_text"] = ""
            record["ocr_evidence"] = []
            record["search_text"] = record["asr_text"]
            record["source_flags"]["ocr"] = False
        self.save_corpus()
        retriever = self.build()
        self.assertIsNone(retriever.vectorizers["slide"])
        self.assertEqual(retriever.search("alpha", "slide"), [])
        self.assertAlmostEqual(retriever.search("alpha", "both")[0]["score"], .5)

    def test_changed_corpus_and_tampered_artifacts_are_rejected(self):
        self.build()
        source_bytes = self.corpus_path.read_bytes()
        self.corpus["segments"][0]["asr_text"] = "new speech"
        self.corpus["segments"][0]["search_text"] = "new speech"
        self.save_corpus()
        with self.assertRaisesRegex(ValueError, "Corpus changed"):
            TFIDFRetriever(self.index, root=self.root)
        self.corpus_path.write_bytes(source_bytes)
        with (self.index / "speech_matrix.npz").open("ab") as file:
            file.write(b"changed")
        with self.assertRaisesRegex(ValueError, "Index artifact changed"):
            TFIDFRetriever(self.index, root=self.root)

    def test_existing_index_is_preserved(self):
        self.build()
        before = (self.index / "metadata.json").read_bytes()
        with self.assertRaises(FileExistsError):
            build_index(["test"], index_dir=self.index, root=self.root, config=CONFIG, policy=POLICY)
        self.assertEqual((self.index / "metadata.json").read_bytes(), before)

    def test_overlap_and_same_slide_collapse_preserve_revisits_and_speech(self):
        def candidate(identifier, start, state, speech=.1, slide=.9, video="v01"):
            return {"segment_id": identifier, "video_id": video, "start": start, "end": start + 30,
                    "score": .5 * speech + .5 * slide, "score_speech": speech, "score_slide": slide,
                    "ocr_state_ids": [state]}
        candidates = [candidate("a", 0, "state1"), candidate("b", 20, "state1"),
                      candidate("c", 60, "state1"), candidate("revisit", 100, "state2"),
                      candidate("other_video", 0, "state1", video="v02")]
        selected = rank_candidates(candidates, "slide", 5, POLICY)
        self.assertEqual([r["segment_id"] for r in selected], ["a", "revisit", "other_video"])
        self.assertEqual(len(rank_candidates(candidates, "slide", 5, POLICY, deduplicate=False)), 5)
        speech_dominated = copy.deepcopy(candidates)
        for record in speech_dominated:
            record["score_speech"], record["score_slide"] = .9, .1
        self.assertIn("c", [r["segment_id"] for r in rank_candidates(speech_dominated, "both", 5, POLICY)])


if __name__ == "__main__":
    unittest.main()
