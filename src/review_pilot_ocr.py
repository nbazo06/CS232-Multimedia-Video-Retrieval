"""Review new-video OCR without inventing the v01-only crop benchmark."""
import argparse
from collections import Counter
from fractions import Fraction
import html
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video-id", required=True, choices=["v02", "v03", "v04"])
    args = parser.parse_args()
    video_id = args.video_id
    def read(path):
        return json.loads((ROOT / path).read_text(encoding="utf-8"))
    manifest = read(f"processed/frames/{video_id}/manifest.json")
    document = read(f"processed/ocr/{video_id}.json")
    states = read(f"processed/frames/{video_id}/slide_states.json")["states"]
    assert len(states) == len(document["slides"])
    duration = manifest["duration_seconds"]
    frames = {frame["frame_id"]: frame for frame in manifest["frames"]}
    assert len(frames) == len(manifest["frames"])
    previous = -1
    for frame in frames.values():
        seconds = frame["timestamp_seconds"]
        assert previous < seconds < duration
        assert abs(float(frame["pts"] * Fraction(frame["time_base"])) - seconds) < 1e-6
        assert (ROOT / frame["image_path"]).is_file()
        previous = seconds
    folder = ROOT / f"results/ocr/{video_id}"
    if (folder / "review.html").exists():
        raise FileExistsError("Preserve the previous review before regeneration")
    def link(path):
        return html.escape(os.path.relpath(ROOT / path, folder).replace("\\", "/"), quote=True)
    cards = []
    end = 0
    for expected, row in zip(states, document["slides"]):
        for key in ("state_id", "start", "end", "image_path", "representative_frame_id", "representative_timestamp"):
            assert row[key] == expected[key]
        assert row["start"] == end and row["start"] < row["end"] <= duration
        end = row["end"]
        frame = frames[row["representative_frame_id"]]
        assert row["start"] <= frame["timestamp_seconds"] < row["end"]
        assert (ROOT / row["input_image_path"]).is_file()
        assert row["text"] == "\n".join(line["text"] for line in row["lines"] if line["accepted"])
        assert row["text"].strip() or row["content_type"] == "non_lecture"
        for line in row["lines"]:
            assert 0 <= line["confidence"] <= 1
            for x, y in line["polygon"]:
                assert 0 <= x <= manifest["width"] and 0 <= y <= manifest["height"]
        cards.append(f'''<section id="{row['state_id']}"><h2>{row['state_id']} · {row['start']:.3f}–{row['end']:.3f}s</h2>
<p><a href="{link(manifest['video_path'])}#t={row['start']},{row['end']}">Mở video tại mốc</a> · <a href="{link(row['image_path'])}">Ảnh nguyên khung</a></p>
<div class="pair"><img loading="lazy" src="{link(row['input_image_path'])}"><pre>{html.escape(row['text'])}</pre></div></section>''')
    assert end == duration
    page = f'''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Đối chiếu OCR {video_id}</title><style>body{{font:16px/1.6 system-ui;max-width:1400px;margin:24px auto;padding:16px;background:#f4f6fa;color:#17223b}}section{{background:white;border:1px solid #ddd;border-radius:12px;margin:20px 0;padding:20px}}.pair{{display:grid;grid-template-columns:1fr 1fr;gap:24px}}img{{width:100%;height:auto}}pre{{font:15px/1.6 system-ui;white-space:pre-wrap}}@media(max-width:800px){{.pair{{grid-template-columns:1fr}}}}</style>
<h1>Đối chiếu ảnh và OCR {video_id}</h1><p>{len(frames)} frame, {len(states)} trạng thái; {document['engine']}. Ảnh là vùng slide thực trong video, không lấy chữ PDF. Trang này không có phép so sánh nguyên khung/crop hoặc nhãn CER/WER. Kiểm tra kỹ thuật không xác nhận chữ đúng; đối chiếu mẫu bằng mắt và nghe vẫn cần ghi riêng.</p>{''.join(cards)}</html>'''
    (folder / "review.html").write_text(page, encoding="utf-8")
    report = {"status": "passed", "scope": "frame_pts_timeline_evidence_polygon_and_text_consistency", "video_id": video_id,
        "frame_count": len(frames), "state_count": len(states), "content_types": dict(Counter(row["content_type"] for row in document["slides"])),
        "ocr_lines": sum(len(row["lines"]) for row in document["slides"]),
        "accepted_ocr_lines": sum(line["accepted"] for row in document["slides"] for line in row["lines"]),
        "full_crop_accuracy_comparison": "not_run", "human_review": "pending", "CER_WER": None,
        "note": "No PDF text/alignment labels or relevance queries used for OCR. Passed is structural consistency only."}
    (folder / "validation.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
