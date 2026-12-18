"""Find when each PDF page is on screen, then propose answer intervals for draft test questions.

Page of a slide state = the page number printed in the top-right box of the slide (read by OCR);
if that is missing, the PDF page whose words best overlap the state's OCR text. Retrieval rankings
are never used. Output is a DRAFT: people must check each interval against the video.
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
MIN_PIECE_SECONDS = 8
MERGE_GAP_SECONDS = 3


def words(text: str) -> set[str]:
    text = unicodedata.normalize("NFC", text or "").casefold()
    return {w for w in re.findall(r"[^\W\d_]{3,}", text)}


def pdf_pages(path: Path) -> list[set[str]]:
    import pypdfium2 as pdfium
    return [words(page.get_textpage().get_text_range()) for page in pdfium.PdfDocument(str(path))]


def page_from_box(state: dict, crop: list[float], width: int, height: int, pages: int) -> int | None:
    x1, y1, x2, y2 = crop[0] * width, crop[1] * height, crop[2] * width, crop[3] * height
    for line in state.get("lines", []):
        text = line["text"].strip()
        if not re.fullmatch(r"\d{1,2}", text) or not 1 <= int(text) <= pages:
            continue
        cx = sum(p[0] for p in line["polygon"]) / len(line["polygon"])
        cy = sum(p[1] for p in line["polygon"]) / len(line["polygon"])
        if cx >= x1 + 0.8 * (x2 - x1) and cy <= y1 + 0.2 * (y2 - y1):
            return int(text)
    return None


def containment(state_words: set[str], page: set[str]) -> float:
    """Share of the state's words found on the page; slide builds show only part of a page."""
    return len(state_words & page) / len(state_words) if state_words else 0.0


def page_from_text(state_words: set[str], page_words: list[set[str]]) -> tuple[int | None, float]:
    scores = [(containment(state_words, page), len(state_words & page) / max(1, len(state_words | page)), number)
              for number, page in enumerate(page_words, 1)]
    best = max(scores, default=(0.0, 0.0, None))
    return (best[2], best[0]) if best[0] >= 0.6 and len(state_words) >= 3 else (None, best[0])


def state_pages(video_id: str) -> list[dict]:
    with (ROOT / "data/pilots/metadata.csv").open(encoding="utf-8-sig", newline="") as stream:
        meta = next(row for row in csv.DictReader(stream) if row["video_id"] == video_id)
    page_words = pdf_pages(ROOT / meta["pdf_path"])
    ocr = json.loads((ROOT / f"processed/ocr/{video_id}.json").read_text(encoding="utf-8"))
    crop = ocr["ocr_config"]["crop_normalized"]
    rows = []
    for state in ocr["slides"]:
        width, height = state.get("original_frame_dimensions") or (1920, 1080)
        state_words = words(state.get("text", ""))
        boxed = page_from_box(state, crop, width, height, len(page_words))
        texted, text_score = page_from_text(state_words, page_words)
        if boxed is not None and (containment(state_words, page_words[boxed - 1]) >= 0.3 or texted is None):
            page, method, score = boxed, "page_number_box", round(containment(state_words, page_words[boxed - 1]), 3)
        elif texted is not None:
            page, method, score = texted, "text_containment" + ("_overrides_box" if boxed else ""), text_score
        else:
            page, method, score = None, "none", text_score
        rows.append({"video_id": video_id, "state_id": state["state_id"], "start": state["start"], "end": state["end"],
                     "page": page, "method": method, "score": round(score, 3)})
    return rows


def intervals_for(pages: list[int], states: list[dict]) -> list[tuple[float, float]]:
    pieces = sorted((s["start"], s["end"]) for s in states if s["page"] in pages)
    merged = []
    for start, end in pieces:
        if merged and start - merged[-1][1] <= MERGE_GAP_SECONDS:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return [(round(a), round(b)) for a, b in merged if b - a >= MIN_PIECE_SECONDS]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft", type=Path, default=ROOT / "data/pilots/queries_test_draft.json")
    parser.add_argument("--csv-out", type=Path, default=ROOT / "results/query_annotation/test_draft/page_intervals.csv", help="Page-based intervals; the narrowed answers live in data/pilots/queries_test.csv")
    parser.add_argument("--report", type=Path, default=ROOT / "results/query_annotation/test_draft/page_timeline.json")
    args = parser.parse_args()
    draft = json.loads(args.draft.read_text(encoding="utf-8"))
    videos = sorted(v for v in {q["video_id"] for q in draft["queries"]} if (ROOT / f"processed/ocr/{v}.json").exists())
    print(f"Videos with OCR: {videos}")
    states = {video_id: state_pages(video_id) for video_id in videos}
    rows, review = [], []
    for query in draft["queries"]:
        if query["video_id"] not in states:
            continue
        found = intervals_for(query["pages"], states[query["video_id"]])
        for start, end in found:
            rows.append({"query_id": query["query_id"], "query": query["query"], "video_id": query["video_id"],
                         "start_seconds": start, "end_seconds": end, "query_type": query["query_type"],
                         "evidence_source": query["evidence_source"]})
        review.append({"query_id": query["query_id"], "pages": query["pages"], "intervals": found,
                       "total_seconds": sum(b - a for a, b in found), "missing": not found})
    args.csv_out.parent.mkdir(parents=True, exist_ok=True)
    with args.csv_out.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["query_id", "query", "video_id", "start_seconds", "end_seconds",
                                                    "query_type", "evidence_source"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    coverage = {v: {"states": len(s), "by_method": {m: sum(r["method"] == m for r in s) for m in sorted({r["method"] for r in s})}}
                for v, s in states.items()}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps({"coverage": coverage, "queries": review, "states": states}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(coverage, ensure_ascii=False))
    print(f"{len(rows)} interval rows for {len(draft['queries'])} questions; missing: {[r['query_id'] for r in review if r['missing']]}")


if __name__ == "__main__":
    main()
