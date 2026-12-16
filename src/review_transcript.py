"""Validate a saved transcript and prepare five audio clips for human review."""

from __future__ import annotations

import argparse
from collections import Counter
import csv
import html
import json
from pathlib import Path
import re
import subprocess
import sys
import wave

from transcribe import ROOT, save_json, timestamp, validate_transcript


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video-id", default="v01")
    args = parser.parse_args()
    if Path(args.video_id).name != args.video_id or not args.video_id.replace("_", "").replace("-", "").isalnum():
        parser.error("Invalid video-id")
    transcript = ROOT / "processed/transcripts" / f"{args.video_id}.json"
    report = json.loads(transcript.read_text(encoding="utf-8"))
    validation = validate_transcript(report)
    if report["sample_offset_seconds"] != 0 or report["requested_duration_seconds"] is not None:
        raise ValueError("The review pack requires a full-video transcript")
    video = ROOT / report["video_path"]
    source = report["source_file"]
    if video.stat().st_size != source["size_bytes"] or video.stat().st_mtime_ns != source["mtime_ns"]:
        raise ValueError("Video has changed since transcription")
    audio = ROOT / report["audio_path"]
    with wave.open(str(audio), "rb") as wav:
        actual_duration = wav.getnframes() / wav.getframerate()
        if wav.getframerate() != 16000 or wav.getnchannels() != 1 or abs(actual_duration - report["audio_duration_seconds"]) > 0.001:
            raise ValueError("Saved WAV does not match the transcript")
    folder = ROOT / "results/asr"
    clips = folder / "clips"
    clips.mkdir(parents=True, exist_ok=True)
    # Keep filled review results intact when regenerating the HTML.
    review_path = folder / f"{args.video_id}_review.csv"
    fields = ["review_id", "video_id", "start_seconds", "end_seconds", "audio_path", "asr_text",
              "verified_text", "timestamp_ok", "status", "reviewer", "notes"]
    previous = {}
    if review_path.exists():
        with review_path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != fields:
                raise ValueError("Review CSV columns do not match the expected schema")
            saved_rows = list(reader)
            expected_ids = {f"{args.video_id}_review_{i:02d}" for i in range(1, 6)}
            if len(saved_rows) != 5 or {row["review_id"] for row in saved_rows} != expected_ids:
                raise ValueError("Review CSV must contain exactly the five unique review IDs")
            if any(row["video_id"] != args.video_id or row["status"] not in ("pending_listening", "passed", "has_errors") for row in saved_rows):
                raise ValueError("Review CSV contains an invalid video ID or review status")
            previous = {row["review_id"]: row for row in saved_rows}
    duration = report["video_duration_seconds"]
    starts = [max(0, min(duration - 20, value)) for value in (15, duration * 0.25, duration * 0.5, duration * 0.75, duration - 30)]
    rows, cards = [], []
    segments = report["segments"]
    for index, start in enumerate(starts, 1):
        start = round(start, 3)
        end = round(min(start + 20, duration), 3)
        review_id = f"{args.video_id}_review_{index:02d}"
        clip = clips / f"{review_id}.wav"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y", "-ss", str(start),
                        "-i", str(video), "-t", str(end - start), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(clip)], check=True)
        overlapping = [segment for segment in segments if segment["start"] < end and segment["end"] > start]
        # Word overlap avoids showing a complete long segment outside the audio excerpt.
        words = [word for segment in overlapping for word in segment["words"] if word["start"] < end and word["end"] > start]
        text = "".join(word["word"] for word in words).strip()
        row = dict(zip(fields, [review_id, args.video_id, start, end, clip.relative_to(ROOT).as_posix(), text,
                               "", "", "pending_listening", "", ""]))
        old = previous.get(review_id)
        if old and (old["asr_text"] != text or float(old["start_seconds"]) != start or float(old["end_seconds"]) != end):
            raise ValueError("Transcript or review time range changed. Preserve the old review CSV before regenerating.")
        if old and old["asr_text"] == text and float(old["start_seconds"]) == start and float(old["end_seconds"]) == end:
            for field in ("verified_text", "timestamp_ok", "status", "reviewer", "notes"):
                row[field] = old.get(field, "")
        rows.append(row)
        details = "".join(f"<li><code>{timestamp(s['start'])} – {timestamp(s['end'])}</code> {html.escape(s['text'].strip())}</li>" for s in overlapping)
        data = " ".join(f'data-{key.replace("_", "-")}="{html.escape(str(row[key]), quote=True)}"' for key in fields[:6])
        options = "".join(f'<option value="{value}" {"selected" if row["status"] == value else ""}>{label}</option>' for value, label in
                          [("pending_listening", "Chưa nghe"), ("passed", "Đã nghe, chấp nhận"), ("has_errors", "Đã nghe, có lỗi")])
        cards.append(f'''<section {data}>
<h2>Mốc {index}: {timestamp(start)} – {timestamp(end)}</h2>
<audio controls preload="none" src="clips/{clip.name}"></audio>
<p><a href="../../{html.escape(report['video_path'])}#t={start},{end}" target="_blank">Mở video gốc tại mốc này</a></p>
<p><b>Chữ ASR trong clip:</b> {html.escape(text)}</p>
<details><summary>Timestamp các câu liên quan</summary><ul>{details}</ul></details>
<label>Nội dung nghe được (giữ nguyên thuật ngữ)<textarea class="verified_text">{html.escape(row['verified_text'])}</textarea></label>
<label>Mốc phát đúng? (yes/no và độ lệch nếu có)<input class="timestamp_ok" value="{html.escape(row['timestamp_ok'], quote=True)}"></label>
<label>Kết quả<select class="status">{options}</select></label>
<label>Người kiểm tra<input class="reviewer" value="{html.escape(row['reviewer'], quote=True)}"></label>
<label>Ghi chú lỗi hoặc câu bị cắt ở biên clip<textarea class="notes">{html.escape(row['notes'])}</textarea></label>
</section>''')
    if not review_path.exists():
        write_csv(review_path, fields, rows)
    page = r'''<!doctype html><html lang="vi"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Đối chiếu ASR VIDEO_ID</title>
<style>body{font:17px/1.6 system-ui;max-width:1000px;margin:32px auto;padding:0 20px;background:#f5f7fa;color:#182333}section{background:white;border:1px solid #d5dce5;border-radius:12px;padding:24px;margin:24px 0}h1,h2{line-height:1.25}h2{font-size:22px}label{display:block;margin:12px 0}input,textarea,select{display:block;box-sizing:border-box;width:100%;padding:8px;font:inherit}textarea{min-height:70px}audio{width:100%}button{font:inherit;background:#1856a0;color:white;padding:12px 20px;border:0;border-radius:8px;cursor:pointer}code{white-space:nowrap;font-size:14px}a{color:#1856a0}</style>
<h1>Nghe đối chiếu ASR tại 5 mốc</h1>
<p>Nghe clip, đối chiếu chữ và mở video gốc để kiểm tra mốc phát. Hai phút đầu, giữa và cuối toàn bài vẫn nên xem thêm nếu phát hiện vấn đề. Đầu hoặc cuối clip có thể cắt ngang một câu; không tự tính đó là lỗi ASR.</p>
<p>Điền từng mốc, bấm nút cuối trang để tải CSV. Chép file tải về vào <code>results/asr/VIDEO_ID_review.csv</code>, thay file mẫu. Dữ liệu nhập trên trang chưa được lưu cho đến khi tải CSV. Transcript gốc không bị sửa.</p>
''' + "\n".join(cards) + r'''
<button id="download">Tải CSV kết quả đã điền</button><p id="message" role="status"></p>
<script>
const fields = FIELDS;
document.getElementById('download').onclick = () => {
  const lines = [fields];
  for (const section of document.querySelectorAll('section')) {
    const row = fields.map((field, index) => index < 6
      ? section.getAttribute('data-' + field.replaceAll('_', '-'))
      : section.querySelector('.' + field).value);
    lines.push(row);
  }
  const quote = value => '"' + String(value).replaceAll('"', '""') + '"';
  const csv = '\uFEFF' + lines.map(row => row.map(quote).join(',')).join('\r\n') + '\r\n';
  const url = URL.createObjectURL(new Blob([csv], {type:'text/csv;charset=utf-8'}));
  const link = document.createElement('a'); link.href=url; link.download='VIDEO_ID_review.csv';
  link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
  document.getElementById('message').textContent='Đã tạo file tải về. Hãy chép vào results/asr/ để lưu kết quả.';
};
</script></html>'''
    page = page.replace("FIELDS", json.dumps(fields)).replace("VIDEO_ID", args.video_id)
    (folder / f"{args.video_id}_review.html").write_text(page, encoding="utf-8")
    low_confidence = [{"segment_id": s["segment_id"], "start": w["start"], "end": w["end"],
                       "word": w["word"], "probability": w["probability"]}
                      for s in segments for w in s["words"] if w["probability"] < 0.5]
    gaps = []
    previous_end = 0.0
    for segment in segments:
        if segment["start"] - previous_end > 5:
            gaps.append({"start": previous_end, "end": segment["start"], "duration_seconds": round(segment["start"] - previous_end, 3)})
        previous_end = max(previous_end, segment["end"])
    if duration - previous_end > 5:
        gaps.append({"start": previous_end, "end": duration, "duration_seconds": round(duration - previous_end, 3)})
    reviewed = [row for row in rows if row["status"] in ("passed", "has_errors")]
    timestamp_values = [row["timestamp_ok"].strip().lower() for row in reviewed]
    timestamp_counts = {"yes": timestamp_values.count("yes"), "no": timestamp_values.count("no"),
                        "unspecified": sum(value not in ("yes", "no") for value in timestamp_values)}
    summary = {"video_id": args.video_id, "validation": validation, "audio_matches_transcript": True,
               "source_file_matches": True, "timing": report["timing"],
               "review_clip_count": len(rows), "listening_review_status": "complete" if all(r["status"] in ("passed", "has_errors") for r in rows) else "pending",
               "listening_review_counts": dict(Counter(row["status"] for row in rows)),
               "timestamp_review_counts": timestamp_counts,
               "timestamp_review_status": "reported_issues" if timestamp_counts["no"] else ("passed" if timestamp_counts["yes"] == len(rows) else "pending"),
               "reviewers": sorted({row["reviewer"].strip() for row in reviewed if row["reviewer"].strip()}),
               "review_csv": review_path.relative_to(ROOT).as_posix(),
               "low_probability_words": low_confidence, "transcript_gaps_over_5_seconds": gaps,
               "note": "Structural timestamp checks do not verify audible alignment. Human timestamp issues are recorded separately. Low probability/gaps are review hints. No WER measured; references cover only five clips."}
    save_json(folder / f"{args.video_id}_validation.json", summary)
    if args.video_id == "v01":
        # Contextual review hints only. Never apply these replacements to ASR output.
        hints = [(r"beauty media|minh tim video|mini media", "multimedia"),
                 (r"môn hồng", "môn học"), (r"giữ liệu", "dữ liệu"),
                 (r"tẩm quan", "tổng quan"), (r"tầm loạn|phần loạn", "phân loại"),
                 (r"thanh thức", "thách thức"), (r"khoa mé tính", "khoa học máy tính"),
                 (r"hỗn luệ", "huấn luyện")]
        candidates = []
        for pattern, suggestion in hints:
            matches = [s for s in segments if re.search(pattern, s["text"], re.IGNORECASE)]
            if not matches:
                continue
            first = matches[0]
            candidates.append({"error_id": f"v01_asr_hint_{len(candidates)+1:02d}", "component": "asr",
                               "video_id": args.video_id, "segment_id": first["segment_id"],
                               "start_seconds": first["start"], "end_seconds": first["end"],
                               "observed_text": first["text"].strip(), "suggested_reading": suggestion,
                               "matched_segment_count": len(matches), "status": "needs_listening",
                               "notes": "Gợi ý theo ngữ cảnh môn học; chưa xác nhận bằng nghe. Không tự sửa transcript."})
        candidate_path = folder / f"{args.video_id}_suspected_errors.csv"
        if candidates and not candidate_path.exists():
            write_csv(candidate_path, list(candidates[0]), candidates)
    print(f"Validated {len(segments)} segments; prepared {len(rows)} review clips. Listening review: {summary['listening_review_status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
