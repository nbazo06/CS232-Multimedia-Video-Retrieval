"""Validate saved frame/OCR outputs and build a local image/text review page."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
import hashlib
import html
import math
import os
from pathlib import Path
import sys

import yaml

from video_common import ROOT, load_json, save_json, read_image
from detect_slides import feature, group_states


def relative_url(path, folder):
    return html.escape(os.path.relpath(path, folder).replace("\\", "/"), quote=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video-id", default="v01")
    args = parser.parse_args()
    video_id = args.video_id
    manifest = load_json(ROOT / f"processed/frames/{video_id}/manifest.json")
    ocr = load_json(ROOT / f"processed/ocr/{video_id}.json")
    engine = ocr.get("engine", "paddle")
    slides = ocr["slides"]
    folder = ROOT / f"results/ocr/{video_id}"
    frames = manifest["frames"]
    duration = manifest["duration_seconds"]
    video = ROOT / manifest["video_path"]
    assert video.stat().st_size == manifest["source_file"]["size_bytes"]
    assert video.stat().st_mtime_ns == manifest["source_file"]["mtime_ns"]
    frame_lookup = {row["frame_id"]: row for row in frames}
    assert len({row["frame_id"] for row in frames}) == len(frames)
    for index, row in enumerate(frames):
        exact = float(row["pts"] * Fraction(row["time_base"]))
        assert abs(exact - row["timestamp_seconds"]) < 1e-6
        assert 0 <= exact < duration and (ROOT / row["image_path"]).is_file()
        if index:
            assert row["timestamp_seconds"] > frames[index-1]["timestamp_seconds"]
    assert slides[0]["start"] == 0 and slides[-1]["end"] == duration
    assert len({row["state_id"] for row in slides}) == len(slides)
    cards = []
    for index, row in enumerate(slides):
        assert 0 <= row["start"] < row["end"] <= duration
        assert row["start"] <= row["representative_timestamp"] < row["end"]
        original = frame_lookup[row["representative_frame_id"]]
        assert original["image_path"] == row["image_path"] and original["timestamp_seconds"] == row["representative_timestamp"]
        assert index == 0 or slides[index-1]["end"] == row["start"]
        assert (ROOT / row["image_path"]).is_file() and (ROOT / row["input_image_path"]).is_file()
        expected_text = "\n".join(line["text"] for line in row["lines"] if line["accepted"])
        assert row["text"] == expected_text
        if row["content_type"] == "slide":
            assert row["text"].strip(), f"No OCR text for {row['state_id']}"
        polygons = []
        for line in row["lines"]:
            assert math.isfinite(line["confidence"]) and 0 <= line["confidence"] <= 1
            for x, y in line["polygon"]:
                assert 0 <= x <= manifest["width"] and 0 <= y <= manifest["height"]
            points = " ".join(f"{x},{y}" for x, y in line["polygon"])
            polygons.append(f'<polygon points="{points}" fill="none" stroke="{"#188640" if line["accepted"] else "#d76d19"}" stroke-width="2"/>')
        image = relative_url(ROOT / row["image_path"], folder)
        link = relative_url(ROOT / manifest["video_path"], folder) + f"#t={row['start']},{row['end']}"
        cards.append(f'''<section id="{row['state_id']}"><h2>{row['state_id']} · {row['start']:.3f}–{row['end']:.3f}s</h2>
<p>Loại: <b>{row['content_type']}</b> · Ảnh đại diện: {row['representative_timestamp']:.3f}s · <a href="{link}">Mở video</a> · <a href="{image}">Ảnh gốc</a></p>
<div class="pair"><div><img loading="lazy" src="{image}" alt="{row['state_id']}">
<details><summary>Vị trí chữ: xanh = giữ, cam = lọc</summary><svg viewBox="0 0 {manifest['width']} {manifest['height']}"><image href="{image}" width="{manifest['width']}" height="{manifest['height']}"/>{''.join(polygons)}</svg></details></div>
<pre>{html.escape(row['text']) or '(Không có chữ vượt bộ lọc)'}</pre></div></section>''')
    page = f'''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kiểm tra OCR {video_id}</title><style>body{{font:16px/1.6 system-ui;margin:30px auto;max-width:1450px;padding:0 20px;background:#f5f7fa;color:#182333}}section{{background:white;padding:20px;border:1px solid #d4dce7;border-radius:10px;margin:20px 0}}h2{{font-size:20px}}.pair{{display:grid;grid-template-columns:1.2fr 1fr;gap:20px}}img,svg{{width:100%;height:auto}}pre{{white-space:pre-wrap;font:15px/1.55 system-ui;max-height:650px;overflow:auto}}a{{color:#1856a0}}@media(max-width:800px){{.pair{{grid-template-columns:1fr}}}}</style>
<h1>Kiểm tra ảnh và chữ OCR: {video_id}</h1><p>{len(frames)} frame → {len(slides)} trạng thái hình ảnh. Xem ảnh gốc cạnh chữ, mở các hộp chữ khi cần. <code>non_lecture</code> là mở đầu/kết thúc, cần bỏ qua khi tạo đoạn tìm kiếm.</p>
<p>Bộ nhận dạng hiện tại: <b>{engine}</b>. Bản kết hợp dùng Paddle cho vị trí chữ/nhãn tiếng Anh và Tesseract vie+eng cho các dòng nhận được ký tự tiếng Việt đặc trưng. Tiếng Việt đã cải thiện nhưng vẫn có lỗi dấu, từ và chữ nhỏ. Confidence cao không bảo đảm chữ đúng. Mốc trạng thái là ước lượng từ mẫu 1 giây; chưa đo CER/WER trên toàn bộ slide.</p>
<p><a href="engine_comparison/review.html">So sánh các bộ nhận dạng trên cùng 10 ảnh</a> · <a href="review_paddle.html">Bản Paddle ban đầu</a></p>
<p><a href="sample_comparison.html">So sánh 10 ảnh: nguyên khung và crop</a></p>{''.join(cards)}</html>'''
    (folder / "review.html").write_text(page, encoding="utf-8")
    comparison = load_json(folder / "sample_comparison.json")
    samples = comparison["samples"]
    assert len(samples) == 20
    pairs = []
    for timestamp in sorted({row["timestamp_seconds"] for row in samples}):
        pair = [row for row in samples if row["timestamp_seconds"] == timestamp]
        assert {row["input_mode"] for row in pair} == {"full", "crop"}
        parts = []
        for row in pair:
            path = ROOT / row["input_image_path"]
            assert path.is_file()
            parts.append(f'<div><h3>{row["input_mode"]}: {len(row["lines"])} dòng · {row["inference_seconds"]:.3f}s</h3><img loading="lazy" src="{relative_url(path,folder)}"><pre>{html.escape(row["text"])}</pre></div>')
        pairs.append(f'<section><h2>{timestamp:.3f}s</h2><div class="pair">{"".join(parts)}</div></section>')
    (folder / "sample_comparison.html").write_text(page[:page.index("<h1>")] + '<h1>So sánh nguyên khung / crop</h1><p>Đã chọn nguyên khung để giữ chữ và nhãn sát mép ảnh. Số dòng/confidence không phải độ chính xác OCR.</p>' + "".join(pairs) + "</html>", encoding="utf-8")
    # Test a revisit using actual slide images: A -> B -> A must remain three states.
    lecture = [row for row in slides if row["content_type"] == "slide"]
    a = feature(read_image(ROOT / lecture[2]["image_path"]), ocr["ocr_config"])
    b = feature(read_image(ROOT / lecture[3]["image_path"]), ocr["ocr_config"])
    revisit_starts, _ = group_states([a, a, b, b, a, a], ocr["ocr_config"])
    assert revisit_starts == [0, 2, 4], revisit_starts
    env = ocr["environment"]
    dictionary_path = Path(env["model_cache_root"]) / "paddlex/official_models" / env["ocr_recognition_model"] / "inference.yml"
    characters = yaml.safe_load(dictionary_path.read_text(encoding="utf-8"))["PostProcess"]["character_dict"]
    missing = [chr(codepoint) for codepoint in range(0x1EA0, 0x1EFA) if chr(codepoint) not in characters]
    save_json(folder / "dictionary_audit.json", {"model": env["ocr_recognition_model"], "dictionary_path": str(dictionary_path),
        "sha256": hashlib.sha256(dictionary_path.read_bytes()).hexdigest(), "character_count": len(characters),
        "checked_range": "U+1EA0..U+1EF9", "missing_characters": missing,
        "note": "Local model vocabulary limitation; do not insert missing characters into its dictionary without retraining weights.",
        "related_issue": "https://github.com/PaddlePaddle/PaddleOCR/issues/16339"})
    with (ROOT / "data/pilots/slide_alignment.csv").open(encoding="utf-8-sig", newline="") as handle:
        alignment = [row for row in csv.DictReader(handle) if row["video_id"] == video_id and row["status"] == "in_video"]
    matches = []
    for page in alignment:
        start, end = float(page["start_seconds"]), float(page["end_seconds"])
        matched = [row["state_id"] for row in lecture if min(end, row["end"]) - max(start, row["start"]) > 0]
        matches.append({"pdf_page": int(page["pdf_page"]), "manual_start": start, "manual_end": end, "overlapping_states": matched})
    save_json(folder / "alignment_comparison.json", {"pages": matches,
        "note": "Alignment used only for post-processing review, not frame detection or OCR. Overlap does not establish exact boundary accuracy."})
    summary = {"status": "passed", "video_id": video_id, "frame_count": len(frames), "state_count": len(slides),
               "content_types": dict(Counter(row["content_type"] for row in slides)),
               "ocr_lines": sum(len(row["lines"]) for row in slides),
               "accepted_ocr_lines": sum(sum(line["accepted"] for line in row["lines"]) for row in slides),
               "sample_comparison_runs": len(samples), "revisit_A_B_A": "passed",
               "ocr_engine": engine,
               "paddle_dictionary_missing_vietnamese_characters": len(missing),
               "frame_extraction_seconds": manifest["elapsed_seconds"],
               "ocr_recorded_inference_seconds": ocr["total_recorded_inference_seconds"],
               "visual_review": load_json(folder / "visual_review.json") if (folder / "visual_review.json").exists() else {"status": "pending"},
               "note": "Passed means output/timeline validation; OCR is imperfect. See visual review and dictionary audit."}
    save_json(folder / "validation.json", summary)
    print(f"Validated {len(frames)} frames, {len(slides)} states; revisit test passed. Missing Vietnamese glyphs: {len(missing)}. Review page ready.")


if __name__ == "__main__":
    main()
