from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from asr_wer import edit_ops, normalize, score_files, score_pair  # noqa: E402


class WerTests(unittest.TestCase):
    def test_normalize_keeps_diacritics(self):
        self.assertEqual(normalize("Môn  HỌC, tính-toán!"), "môn học tính toán")

    def test_counts_substitution_deletion_insertion(self):
        self.assertEqual(edit_ops("a b c".split(), "a x c".split())["substitutions"], 1)
        self.assertEqual(edit_ops("a b c".split(), "a c".split())["deletions"], 1)
        self.assertEqual(edit_ops("a b".split(), "a b c".split())["insertions"], 1)

    def test_vietnamese_error_example(self):
        score = score_pair("các bạn trở lại với môn học", "các bạn trở lại với môn hồng")
        self.assertEqual((score["word_errors"], score["words"]), (1, 7))
        self.assertEqual(score_pair("multimedia", "beauty media")["word_errors"], 2)

    def test_repository_reference_files(self):
        result = score_files(sorted((ROOT / "results/asr").glob("v[0-9][0-9]_review.csv")))
        self.assertEqual(result["totals"]["all"]["clips"], 40)
        for i in range(1, 9):
            self.assertEqual(result["totals"][f"v{i:02}"]["clips"], 5)
        self.assertEqual(len({r["review_id"] for r in result["per_clip"]}), 40)
        self.assertLess(result["totals"]["all"]["wer"], 0.5)

    def test_original_reference_subset(self):
        paths = [ROOT / "results/asr" / f"v{i:02}_review.csv" for i in (1, 2)]
        total = score_files(paths)["totals"]["all"]
        self.assertEqual((total["clips"], total["word_errors"], total["words"]), (10, 82, 614))


if __name__ == "__main__":
    unittest.main()
