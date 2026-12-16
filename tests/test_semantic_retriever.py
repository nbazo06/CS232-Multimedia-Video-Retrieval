"""E5 mechanics with a deterministic test encoder; real model checks run separately."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from e5_backend import E5Encoder, masked_mean_normalize
from segment_data import ROOT, corpus_digest
from semantic_retriever import SemanticRetriever, build_index, collect_records, validate_vectors
from tfidf_retriever import collect_records as collect_tfidf_records

CONFIG = json.loads((ROOT / "config/e5_pilot.json").read_text(encoding="utf-8"))
POLICY = json.loads((ROOT / "config/retrieval_pilot.json").read_text(encoding="utf-8"))


class FakeEncoder:
    def __init__(self):
        self.identity = {"model": "unit-fixture-only", "revision": "1"}
        self.calls = []

    def encode(self, texts, *, kind):
        self.calls.append((kind, list(texts)))
        values = np.zeros((len(texts), 384), dtype=np.float32)
        for index, text in enumerate(texts):
            for token in text.lower().split():
                values[index, {"alpha": 0, "beta": 1, "dữ": 2, "liệu": 2}.get(token, 3)] += 1
            norm = np.linalg.norm(values[index])
            if norm:
                values[index] /= norm
        return values, [len(text.split()) + 3 for text in texts]


def make_row(identifier, start, speech, slide):
    return {"segment_id": identifier, "video_id": "test", "start": start, "end": start + 10,
        "asr_text": speech, "ocr_text": slide, "search_text": "\n".join(t for t in (speech, slide) if t),
        "thumbnail": "image.jpg", "thumbnail_timestamp": start + 1, "thumbnail_frame_id": identifier,
        "thumbnail_state_id": identifier if slide else None,
        "source_flags": {"asr": bool(speech), "ocr": bool(slide)}, "asr_evidence": [],
        "ocr_evidence": [{"state_id": identifier}] if slide else [], "ocr_lines": []}


class SemanticBehaviorTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.index = self.root / "index/embeddings/test001"
        self.corpus_path = self.root / "processed/segments/test.json"
        self.corpus_path.parent.mkdir(parents=True)
        self.corpus = {"schema_version": 1, "video_id": "test", "title": "Test", "video_path": "test.mp4",
            "duration_seconds": 100, "config": {}, "sources": {}, "segments": [
                make_row("a", 0, "alpha", ""), make_row("b", 20, "", "beta"),
                make_row("c", 40, "dữ liệu", "dữ liệu"), make_row("empty", 80, "", "")]}
        self.save_corpus()
        self.encoder = FakeEncoder()

    def save_corpus(self):
        self.corpus["corpus_id"] = corpus_digest(self.corpus)
        self.corpus_path.write_text(json.dumps(self.corpus, ensure_ascii=False), encoding="utf-8")

    def build(self):
        build_index(["test"], index_dir=self.index, config=CONFIG, policy=POLICY,
                    root=self.root, encoder=self.encoder)
        return SemanticRetriever(self.index, root=self.root, encoder=self.encoder)

    def test_shared_rows_and_weighted_missing_modalities(self):
        retriever = self.build()
        self.assertEqual(collect_records(["test"], self.root), collect_tfidf_records(["test"], self.root))
        self.assertEqual(len(retriever.records), 3)
        self.assertEqual(retriever.search("alpha", "slide"), [])
        self.assertAlmostEqual(retriever.search("alpha", "speech")[0]["score"], 1)
        result = retriever.search("alpha", "both")[0]
        self.assertAlmostEqual(result["score"], .5)
        self.assertEqual(result["score_slide"], 0)

    def test_reload_and_search_never_encode_corpus_again(self):
        first = self.build()
        expected = first.search("dữ liệu")
        before = len(self.encoder.calls)
        loaded = SemanticRetriever(self.index, root=self.root, encoder=self.encoder)
        self.assertEqual(len(self.encoder.calls), before)
        actual = loaded.search("dữ liệu")
        self.assertEqual(actual, expected)
        self.assertTrue(all(kind == "query" for kind, _ in self.encoder.calls[before:]))
        actual[0]["ocr_evidence"].clear()
        self.assertTrue(loaded.search("dữ liệu")[0]["ocr_evidence"])

    def test_empty_query_and_invalid_arguments(self):
        retriever = self.build()
        before = len(self.encoder.calls)
        self.assertEqual(retriever.search(" \n "), [])
        self.assertEqual(len(self.encoder.calls), before)
        for kwargs in ({"mode": "asr"}, {"top_k": 0}, {"top_k": True}):
            with self.assertRaises(ValueError):
                retriever.search("alpha", **kwargs)

    def test_all_slide_sources_missing_remain_zero(self):
        for row in self.corpus["segments"]:
            row["ocr_text"], row["ocr_evidence"] = "", []
            row["source_flags"]["ocr"] = False
            row["search_text"] = row["asr_text"]
        self.save_corpus()
        retriever = self.build()
        self.assertFalse(retriever.matrices["slide"].any())
        self.assertEqual(retriever.search("alpha", "slide"), [])
        self.assertAlmostEqual(retriever.search("alpha")[0]["score"], .5)

    def test_source_model_and_artifact_mismatch_are_rejected(self):
        self.build()
        bad_encoder = FakeEncoder()
        bad_encoder.identity["revision"] = "different"
        with self.assertRaisesRegex(ValueError, "Query model/tokenizer differs"):
            SemanticRetriever(self.index, root=self.root, encoder=bad_encoder)
        original = self.corpus_path.read_bytes()
        self.corpus["segments"][0]["asr_text"] = "beta"
        self.corpus["segments"][0]["search_text"] = "beta"
        self.save_corpus()
        with self.assertRaisesRegex(ValueError, "Corpus changed"):
            SemanticRetriever(self.index, root=self.root, encoder=self.encoder)
        self.corpus_path.write_bytes(original)
        with (self.index / "speech_vectors.npy").open("ab") as stream:
            stream.write(b"tampered")
        with self.assertRaisesRegex(ValueError, "Index artifact changed"):
            SemanticRetriever(self.index, root=self.root, encoder=self.encoder)

    def test_existing_index_is_preserved(self):
        self.build()
        original = (self.index / "metadata.json").read_bytes()
        with self.assertRaises(FileExistsError):
            build_index(["test"], index_dir=self.index, root=self.root, config=CONFIG, policy=POLICY, encoder=self.encoder)
        self.assertEqual((self.index / "metadata.json").read_bytes(), original)

    def test_bad_vectors_are_rejected(self):
        for matrix in (np.zeros((1, 384), dtype=np.float32), np.full((1, 384), np.nan, dtype=np.float32)):
            with self.assertRaises(ValueError):
                validate_vectors(matrix, [True], 384)
        with self.assertRaises(ValueError):
            validate_vectors(np.ones((1, 384), dtype=np.float32), [False], 384)

    def test_ranking_policy_is_shared_with_tfidf(self):
        retriever = self.build()
        self.assertEqual(retriever.policy, POLICY)
        result = retriever.search("alpha", "both", deduplicate=False)[0]
        self.assertEqual(result["ocr_state_ids"], [])
        self.assertEqual(result["segment_id"], "a")


class EncoderBehaviorTest(unittest.TestCase):
    def test_prefixes_unicode_and_token_limit_are_checked_without_truncation(self):
        class Tokenizer:
            def __call__(self, texts, **kwargs):
                self.formatted, self.options = texts, kwargs
                return {"input_ids": [[0] * (len(text.split()) + 2) for text in texts]}
        encoder = E5Encoder.__new__(E5Encoder)
        encoder.config, encoder.tokenizer = copy.deepcopy(CONFIG), Tokenizer()
        text, counts = encoder.prepare(["  DỮ\nLIỆU  "], "query")
        self.assertEqual(text, ["query: DỮ LIỆU"])
        self.assertEqual(counts, [5])
        self.assertFalse(encoder.tokenizer.options["truncation"])
        self.assertEqual(encoder.prepare(["alpha"], "passage")[0], ["passage: alpha"])
        self.assertEqual(encoder.prepare([" ".join(["alpha"] * 509)], "query")[1], [512])
        with self.assertRaisesRegex(ValueError, "exceeds 512"):
            encoder.prepare([" ".join(["alpha"] * 510)], "query")
        with self.assertRaises(ValueError):
            encoder.prepare([" "], "passage")

    def test_mean_pooling_ignores_padding_and_normalizes(self):
        import torch
        hidden = torch.tensor([[[3., 0.], [0., 4.], [9999., 9999.]]])
        mask = torch.tensor([[1, 1, 0]])
        actual = masked_mean_normalize(hidden, mask).numpy()
        np.testing.assert_allclose(actual, [[.6, .8]], atol=1e-6)


if __name__ == "__main__":
    unittest.main()
