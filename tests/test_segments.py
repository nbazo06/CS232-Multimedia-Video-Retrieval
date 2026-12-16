"""Behavior checks for temporal assembly and the shared retrieval contract."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from build_segments import apply_ocr_timeline, build_records, choose_thumbnail, slide_evidence, speech_evidence, windows, validate_config
from segment_data import corpus_digest, load_search_documents, normalize_text, validate_corpus

CONFIG = json.loads((Path(__file__).resolve().parents[1] / "config/segments_pilot.json").read_text(encoding="utf-8"))


def speech(start, end, words):
    return {"segment_id": "test_asr_0", "video_id": "test", "start": start, "end": end,
            "text": "full source text", "words": words}


def slide(identifier, start, end, texts, kind="slide"):
    return {"state_id": identifier, "start": start, "end": end, "content_type": kind,
            "image_path": identifier + ".jpg", "representative_timestamp": (start + end) / 2,
            "lines": [{"text": text, "accepted": True} for text in texts]}


class SegmentsBehaviorTest(unittest.TestCase):
    def test_windows_cover_short_video_and_clip_last_fraction(self):
        self.assertEqual(list(windows(5.25, 30, 20)), [(0, 5.25)])
        self.assertEqual(list(windows(40, 30, 20)), [(0, 30), (20, 40)])
        self.assertEqual(list(windows(.3, .2, .1)), [(0, .2), (.1, .3), (.2, .3)])
        bad = dict(CONFIG, stride_seconds=31)
        with self.assertRaises(ValueError):
            validate_config(bad)
        for invalid in (0, float("inf"), float("nan"), True):
            with self.assertRaises(ValueError):
                validate_config(dict(CONFIG, window_seconds=invalid))

    def test_word_selection_excludes_boundary_only_contact_and_keeps_crossing_word(self):
        row = speech(18, 32, [{"start": 18, "end": 20, "word": " before"},
                              {"start": 19.9, "end": 20.1, "word": " crossing"},
                              {"start": 25, "end": 26, "word": " inside"},
                              {"start": 30, "end": 32, "word": " after"}])
        result = speech_evidence([row], 20, 30)
        self.assertEqual(result[0]["word_indices"], [1, 2])
        self.assertEqual(result[0]["text"], "crossing inside")
        self.assertEqual((result[0]["overlap_start"], result[0]["overlap_end"]), (20, 30))

    def test_zero_duration_word_at_source_end_is_kept_in_next_window(self):
        row = speech(18, 20, [{"start": 20, "end": 20, "word": " boundary"}])
        self.assertEqual(speech_evidence([row], 0, 20), [])
        result = speech_evidence([row], 20, 30)
        self.assertEqual(result[0]["word_indices"], [0])
        self.assertEqual((result[0]["overlap_start"], result[0]["overlap_end"]), (20, 20))

    def test_fallback_only_when_no_word_timestamps_exist(self):
        fallback = speech(10, 40, [])
        self.assertEqual(speech_evidence([fallback], 20, 30)[0]["selection"], "segment_fallback")
        timed = speech(10, 40, [{"start": 10, "end": 11, "word": " outside"}])
        self.assertEqual(speech_evidence([timed], 20, 30), [])

    def test_ocr_dedup_retains_all_sources_and_distinguishes_diacritics(self):
        first = slide("a", 0, 20, ["Nội   dung", "dữ liệu", "du lieu"])
        second = slide("b", 20, 40, ["NỘI DUNG", "dữ liệu"])
        second["lines"].append({"text": "discarded", "accepted": False})
        intro = slide("intro", 0, 40, ["copyright"], "non_lecture")
        original = copy.deepcopy([first, second, intro])
        evidence, lines = slide_evidence([first, second, intro], 10, 30)
        self.assertEqual([item["state_id"] for item in evidence], ["a", "b"])
        self.assertEqual([item["text"] for item in lines], ["Nội dung", "dữ liệu", "du lieu"])
        self.assertEqual(lines[0]["occurrences"], [{"state_id": "a", "line_index": 0}, {"state_id": "b", "line_index": 0}])
        self.assertEqual(len(lines[1]["occurrences"]), 2)
        self.assertEqual([first, second, intro], original)
        self.assertEqual(normalize_text("  Tiếng\nViệt\t  "), "Tiếng Việt")

    def test_thumbnail_stays_inside_window_even_if_source_representative_is_outside(self):
        frames = [{"frame_id": str(t), "timestamp_seconds": t, "image_path": f"{t}.jpg"} for t in range(60)]
        frame, state = choose_thumbnail(frames, list(range(60)), [slide("long", 0, 60, ["text"])], 0, 20)
        self.assertEqual(frame["timestamp_seconds"], 10)
        self.assertEqual(state, "long")
        # The dominant slide has no 1 Hz sample; fallback must reference the actual frame's state.
        frame, state = choose_thumbnail(frames[:1], [0], [slide("a", 0, .1, []), slide("b", .1, .9, [])], 0, 1)
        self.assertEqual((frame["timestamp_seconds"], state), (0, "a"))

    def test_reviewed_boundary_clip_prevents_outro_from_inheriting_slide_text(self):
        source = [slide("last", 0, 40, ["lecture"])]
        original = copy.deepcopy(source)
        override = {"overrides": [{"state_id": "last", "source_start": 0, "source_end": 40,
                                    "usable_start": 0, "usable_end": 25}]}
        effective = apply_ocr_timeline(source, override)
        self.assertEqual(source, original)
        evidence, _ = slide_evidence(effective, 20, 30)
        self.assertEqual((evidence[0]["source_end"], evidence[0]["effective_end"], evidence[0]["overlap_end"]), (40, 25, 25))
        self.assertEqual(slide_evidence(effective, 30, 40), ([], []))
        override["overrides"][0]["usable_end"] = 45
        with self.assertRaises(ValueError):
            apply_ocr_timeline(source, override)

    def test_missing_modality_and_shared_reader(self):
        frames = [{"frame_id": str(t), "timestamp_seconds": t, "image_path": f"{t}.jpg"} for t in range(50)]
        asr = [speech(0, 1, [{"start": 0, "end": 1, "word": " speech"}])]
        slides = [slide("intro", 0, 30, ["excluded"], "non_lecture"), slide("lesson", 30, 50, ["slide text"])]
        records = build_records("test", 50, asr, slides, frames, CONFIG)
        self.assertEqual([row["source_flags"] for row in records], [
            {"asr": True, "ocr": False}, {"asr": False, "ocr": True}, {"asr": False, "ocr": True}])
        self.assertEqual(len(build_records("test", 50, [], slides, frames, CONFIG)), 3)
        corpus = {"schema_version": 1, "video_id": "test", "duration_seconds": 50,
                  "config": CONFIG, "sources": {}, "segments": records}
        corpus["corpus_id"] = corpus_digest(corpus)
        validate_corpus(corpus)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "processed/segments/test.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps(corpus, ensure_ascii=False), encoding="utf-8")
            self.assertEqual(len(load_search_documents("test", "both", root=root)), 3)
            self.assertEqual(len(load_search_documents("test", "asr", root=root)), 1)
            self.assertEqual(len(load_search_documents("test", "ocr", root=root)), 2)
            with self.assertRaises(ValueError):
                load_search_documents("test", "invalid", root=root)
        corpus["segments"][0]["asr_text"] = "tampered"
        with self.assertRaises(ValueError):
            validate_corpus(corpus)


if __name__ == "__main__":
    unittest.main()
