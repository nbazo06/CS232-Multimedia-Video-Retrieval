"""Word/character error rate of ASR text against the team's listened reference transcripts.

Unit: Vietnamese syllables separated by spaces (no word segmentation). Normalisation:
NFC, lowercase, punctuation -> space, collapse spaces. Diacritics are kept.
Only rows whose verified_text is filled are scored. Reference text is never fed to ASR.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text or "").casefold()
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


def edit_ops(reference: list, hypothesis: list) -> dict:
    """Levenshtein alignment counts: substitutions, deletions, insertions."""
    rows, cols = len(reference) + 1, len(hypothesis) + 1
    cost = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        cost[i][0] = i
    for j in range(cols):
        cost[0][j] = j
    for i in range(1, rows):
        for j in range(1, cols):
            same = reference[i - 1] == hypothesis[j - 1]
            cost[i][j] = min(cost[i - 1][j - 1] + (0 if same else 1), cost[i - 1][j] + 1, cost[i][j - 1] + 1)
    i, j, subs, dels, ins = len(reference), len(hypothesis), 0, 0, 0
    while i > 0 or j > 0:
        if i > 0 and j > 0 and cost[i][j] == cost[i - 1][j - 1] + (reference[i - 1] != hypothesis[j - 1]):
            subs += reference[i - 1] != hypothesis[j - 1]
            i, j = i - 1, j - 1
        elif i > 0 and cost[i][j] == cost[i - 1][j] + 1:
            dels, i = dels + 1, i - 1
        else:
            ins, j = ins + 1, j - 1
    return {"substitutions": subs, "deletions": dels, "insertions": ins, "reference_length": len(reference)}


def score_pair(reference: str, hypothesis: str) -> dict:
    ref, hyp = normalize(reference), normalize(hypothesis)
    words = edit_ops(ref.split(), hyp.split())
    chars = edit_ops(list(ref.replace(" ", "")), list(hyp.replace(" ", "")))
    errors = lambda ops: ops["substitutions"] + ops["deletions"] + ops["insertions"]
    return {"word_errors": errors(words), "words": words["reference_length"], **{f"word_{k}": v for k, v in words.items() if k != "reference_length"},
            "char_errors": errors(chars), "chars": chars["reference_length"]}


def score_files(paths: list[Path], hypothesis_column: str = "asr_text") -> dict:
    per_clip, totals = [], {}
    for path in paths:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                if not row.get("verified_text", "").strip():
                    continue
                result = {"review_id": row["review_id"], "video_id": row["video_id"], **score_pair(row["verified_text"], row[hypothesis_column])}
                result["wer"] = round(result["word_errors"] / max(1, result["words"]), 4)
                result["cer"] = round(result["char_errors"] / max(1, result["chars"]), 4)
                per_clip.append(result)
    for row in per_clip:
        for key in ("all", row["video_id"]):
            bucket = totals.setdefault(key, {"clips": 0, "word_errors": 0, "words": 0, "char_errors": 0, "chars": 0})
            bucket["clips"] += 1
            for name in ("word_errors", "words", "char_errors", "chars"):
                bucket[name] += row[name]
    for bucket in totals.values():
        bucket["wer"] = round(bucket["word_errors"] / max(1, bucket["words"]), 4)
        bucket["cer"] = round(bucket["char_errors"] / max(1, bucket["chars"]), 4)
    return {"unit": "space-separated Vietnamese syllables; NFC, lowercase, punctuation removed, diacritics kept",
            "hypothesis_column": hypothesis_column, "totals": totals, "per_clip": per_clip}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviews", nargs="+", type=Path,
                        default=sorted((ROOT / "results/asr").glob("v[0-9][0-9]_review.csv")))
    parser.add_argument("--hypothesis-column", default="asr_text")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = score_files(args.reviews, args.hypothesis_column)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n", encoding="utf-8")
    print(json.dumps(result["totals"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
