"""Independently verify the shared search corpus and render a local review page."""

from __future__ import annotations

import argparse
from collections import Counter
import csv
from fractions import Fraction
import hashlib
import html
from html.parser import HTMLParser
import json
import math
import os
from pathlib import Path
import sys
import unicodedata
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")


def normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def require(condition, description):
    if not condition:
        raise ValueError(description)


def near(actual, expected, description):
    require(isinstance(actual, (int, float)) and not isinstance(actual, bool)
            and math.isfinite(actual) and abs(actual - expected) < 0.000001,
            f"{description}: {actual!r} != {expected!r}")


def same(actual, expected, description):
    require(actual == expected, f"{description}: actual={actual!r}; expected={expected!r}")


def source_file(source, name):
    require(isinstance(source, dict) and "path" in source and "sha256" in source,
            f"Missing source reference: {name}")
    path = ROOT / source["path"]
    require(path.is_file(), f"Missing source file: {path}")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    same(source["sha256"], digest, f"Source SHA256 ({name})")
    return path


def expected_asr(rows, start, end):
    """Reconstruct selection directly from source word intervals, without builder imports."""
    evidence = []
    selected_words = set()
    fallback_ids = set()
    for row in rows:
        words = row.get("words")
        if words:
            indices = []
            for index, word in enumerate(words):
                ws, we = word["start"], word["end"]
                overlaps = ws < end and we > start if ws < we else start <= ws < end
                if overlaps:
                    indices.append(index)
                    selected_words.add((row["segment_id"], index))
            if not indices:
                continue
            text = normalize("".join(words[index]["word"] for index in indices))
            selection = "word_overlap"
        else:
            if not (row["start"] < end and row["end"] > start):
                continue
            indices = []
            text = normalize(row["text"])
            selection = "segment_fallback"
            fallback_ids.add(row["segment_id"])
        evidence.append({
            "segment_id": row["segment_id"],
            "source_start": row["start"], "source_end": row["end"],
            "overlap_start": max(start, row["start"]),
            "overlap_end": min(end, row["end"]),
            "selection": selection, "word_indices": indices, "text": text,
        })
    return evidence, normalize(" ".join(item["text"] for item in evidence)), selected_words, fallback_ids


def expected_ocr(rows, start, end, content_types, timeline=None):
    evidence, lines = [], []
    positions = {}
    for row in rows:
        low, high = (timeline or {}).get(row["state_id"], (row["start"], row["end"]))
        if row["content_type"] not in content_types or not (low < end and high > start):
            continue
        accepted = [(index, normalize(line["text"])) for index, line in enumerate(row["lines"])
                    if line["accepted"] and normalize(line["text"])]
        evidence.append({
            "state_id": row["state_id"],
            "source_start": row["start"], "source_end": row["end"],
            "effective_start": low, "effective_end": high,
            "overlap_start": max(start, low), "overlap_end": min(end, high),
            "image_path": row["image_path"], "representative_timestamp": row["representative_timestamp"],
            "line_indices": [index for index, _ in accepted],
            "text": "\n".join(text for _, text in accepted),
        })
        for index, text in accepted:
            key = text.casefold()
            if key not in positions:
                positions[key] = len(lines)
                lines.append({"text": text, "occurrences": []})
            lines[positions[key]]["occurrences"].append({"state_id": row["state_id"], "line_index": index})
    return evidence, lines, "\n".join(line["text"] for line in lines)


def expected_thumbnail(frames, slides, start, end, content_types, timeline=None):
    candidates = []
    for row in slides:
        low, high = (timeline or {}).get(row["state_id"], (row["start"], row["end"]))
        if row["content_type"] in content_types and low < end and high > start:
            candidates.append((row, low, high))
    selected = min(candidates, key=lambda item: (-(min(end, item[2]) - max(start, item[1])), item[1])) if candidates else None
    state = selected[0] if selected else None
    low, high = (max(start, selected[1]), min(end, selected[2])) if selected else (start, end)
    eligible = [frame for frame in frames if low <= frame["timestamp_seconds"] < high]
    # Very short states can fall between samples. Keep the image in the window even then.
    if not eligible:
        eligible = [frame for frame in frames if start <= frame["timestamp_seconds"] < end]
        state = None
        low, high = start, end
    require(eligible, f"No sampled frame exists within [{start}, {end})")
    midpoint = (low + high) / 2
    frame = min(eligible, key=lambda frame: (abs(frame["timestamp_seconds"] - midpoint), frame["timestamp_seconds"]))
    if state is None:
        state = next((item[0] for item in candidates if item[1] <= frame["timestamp_seconds"] < item[2]), None)
    return frame, state


def checked_timeline(document, video_id, source_ocr_sha256, slides, frames):
    """Validate a separately recorded usable-time subset; never replace raw source times."""
    same(document["schema_version"], 1, "OCR timeline schema")
    same(document["video_id"], video_id, "OCR timeline video ID")
    same(document["source_ocr_sha256"], source_ocr_sha256, "OCR timeline source binding")
    state_lookup = {row["state_id"]: row for row in slides}
    frame_lookup = {row["frame_id"]: row for row in frames}
    frame_indices = {row["frame_id"]: index for index, row in enumerate(frames)}
    if document.get("evidence_contact"):
        require((ROOT / document["evidence_contact"]).is_file(), "Missing timeline boundary contact sheet")
    intervals = {}
    for override in document["overrides"]:
        state_id = override["state_id"]
        require(state_id in state_lookup and state_id not in intervals, f"Unknown or repeated OCR timeline override: {state_id}")
        row = state_lookup[state_id]
        same(row["content_type"], "slide", "Timeline override lecture-state type")
        near(override["source_start"], row["start"], "Timeline override raw start")
        near(override["source_end"], row["end"], "Timeline override raw end")
        low, high = override["usable_start"], override["usable_end"]
        require(all(math.isfinite(value) for value in (low, high))
                and row["start"] <= low < high <= row["end"], "Usable OCR interval must be a nonempty subset of the raw interval")
        require(isinstance(override["reason"], str) and override["reason"].strip(), "Missing timeline review reason")
        previous = frame_lookup[override["previous_frame_id"]]
        excluded = frame_lookup[override["first_excluded_frame_id"]]
        require(low <= previous["timestamp_seconds"] < high, "Previous reviewed frame is outside usable OCR interval")
        near(excluded["timestamp_seconds"], high, "First excluded frame vs usable OCR end")
        same(frame_indices[excluded["frame_id"]], frame_indices[previous["frame_id"]] + 1, "Adjacent boundary-evidence frames")
        require((ROOT / previous["image_path"]).is_file() and (ROOT / excluded["image_path"]).is_file(), "Missing timing evidence images")
        intervals[state_id] = (low, high)
    return intervals


def verify(corpus, corpus_path):
    same(corpus["schema_version"], 1, "Schema version")
    video_id = corpus["video_id"]
    duration = corpus["duration_seconds"]
    require(math.isfinite(duration) and duration > 0, "Invalid duration")
    require(abs(corpus["metadata_duration_seconds"] - duration) <= 0.01, "Metadata duration disagrees with exact timeline")
    for name in ("metadata", "transcript", "ocr", "frames"):
        require(name in corpus["sources"], f"Missing required corpus source: {name}")
    paths = {name: source_file(source, name) for name, source in corpus["sources"].items()}
    with paths["metadata"].open(encoding="utf-8-sig", newline="") as handle:
        matching_metadata = [row for row in csv.DictReader(handle) if row["video_id"] == video_id]
    same(len(matching_metadata), 1, "Unique metadata row")
    metadata = matching_metadata[0]
    near(corpus["metadata_duration_seconds"], float(metadata["duration_seconds"]), "Metadata duration provenance")
    for key in ("title", "video_path", "pdf_path"):
        same(corpus[key], metadata[key], f"Metadata {key} provenance")
    transcript, ocr, manifest = (read_json(paths[name]) for name in ("transcript", "ocr", "frames"))
    timeline = checked_timeline(read_json(paths["ocr_timeline"]), video_id, corpus["sources"]["ocr"]["sha256"],
                                ocr["slides"], manifest["frames"]) if "ocr_timeline" in paths else {}
    for name, value in (("transcript", transcript), ("ocr", ocr), ("frames", manifest)):
        same(value["video_id"], video_id, f"Source video ID ({name})")
    near(transcript["video_duration_seconds"], duration, "Transcript duration")
    near(ocr["duration_seconds"], duration, "OCR duration")
    near(manifest["duration_seconds"], duration, "Frame manifest duration")
    same(manifest["video_path"], corpus["video_path"], "Manifest video path")
    video = ROOT / corpus["video_path"]
    require(video.is_file(), "Video file missing")
    for name, value in (("transcript", transcript), ("frames", manifest)):
        recorded = value["source_file"]
        same(video.stat().st_size, recorded["size_bytes"], f"Video size ({name})")
        same(video.stat().st_mtime_ns, recorded["mtime_ns"], f"Video mtime ({name})")
    canonical_payload = {key: corpus[key] for key in ("schema_version", "video_id", "duration_seconds", "config", "sources", "segments")}
    digest = hashlib.sha256(json.dumps(canonical_payload, ensure_ascii=False, sort_keys=True,
                                      separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()
    same(corpus["corpus_id"], digest, "Canonical corpus SHA256")
    config = corpus["config"]
    same(config["asr_selection"], "word_overlap", "ASR policy")
    same(config["ocr_content_types"], ["slide"], "OCR lecture filter")
    window, stride = config["window_seconds"], config["stride_seconds"]
    require(0 < stride <= window and all(math.isfinite(v) for v in (window, stride)), "Invalid segment window/stride")
    expected_windows = []
    index = 0
    duration_fraction, window_fraction, stride_fraction = (Fraction(str(value)) for value in (duration, window, stride))
    while index * stride_fraction < duration_fraction:
        low = index * stride_fraction
        expected_windows.append((float(low), float(min(low + window_fraction, duration_fraction))))
        index += 1
    segments = corpus["segments"]
    same(len(segments), len(expected_windows), "Segment count")
    frame_lookup = {frame["frame_id"]: frame for frame in manifest["frames"]}
    same(len(frame_lookup), len(manifest["frames"]), "Unique frame IDs")
    seen_ids, covered_words, covered_fallback, covered_states = set(), set(), set(), set()
    modality_counts = Counter()
    duplicated_line_occurrences = 0
    for index, (segment, (start, end)) in enumerate(zip(segments, expected_windows)):
        name = segment["segment_id"]
        same(name, f"{video_id}_seg_{index:05}", "Stable segment ID")
        require(name not in seen_ids, f"Duplicate segment ID: {name}")
        seen_ids.add(name)
        same(segment["video_id"], video_id, f"Video ID ({name})")
        near(segment["start"], start, f"Window start ({name})")
        near(segment["end"], end, f"Window end ({name})")
        require(0 <= start < end <= duration, f"Invalid window ({name})")
        speech, speech_text, selected_words, fallback = expected_asr(transcript["segments"], start, end)
        same(segment["asr_evidence"], speech, f"ASR evidence ({name})")
        same(segment["asr_text"], speech_text, f"ASR assembled text ({name})")
        covered_words.update(selected_words)
        covered_fallback.update(fallback)
        slide_evidence, lines, slide_text = expected_ocr(ocr["slides"], start, end, config["ocr_content_types"], timeline)
        same(segment["ocr_evidence"], slide_evidence, f"OCR evidence ({name})")
        same(segment["ocr_lines"], lines, f"OCR exact-line deduplication ({name})")
        same(segment["ocr_text"], slide_text, f"OCR assembled text ({name})")
        covered_states.update(item["state_id"] for item in slide_evidence)
        duplicated_line_occurrences += sum(len(line["occurrences"]) - 1 for line in lines)
        same(segment["search_text"], "\n".join(text for text in (speech_text, slide_text) if text), f"Combined text ({name})")
        same(segment["source_flags"], {"asr": bool(speech_text), "ocr": bool(slide_text)}, f"Modality flags ({name})")
        key = "both" if speech_text and slide_text else "asr_only" if speech_text else "ocr_only" if slide_text else "empty"
        modality_counts[key] += 1
        expected_frame, expected_state = expected_thumbnail(manifest["frames"], ocr["slides"], start, end, config["ocr_content_types"], timeline)
        frame = frame_lookup.get(segment["thumbnail_frame_id"])
        require(frame is not None, f"Unknown thumbnail frame ({name})")
        same(frame["frame_id"], expected_frame["frame_id"], f"Thumbnail selection ({name})")
        same(segment["thumbnail"], frame["image_path"], f"Thumbnail path ({name})")
        near(segment["thumbnail_timestamp"], frame["timestamp_seconds"], f"Thumbnail time ({name})")
        same(segment["thumbnail_state_id"], expected_state["state_id"] if expected_state else None, f"Thumbnail state ({name})")
        require(start <= frame["timestamp_seconds"] < end, f"Thumbnail outside search window ({name})")
        require((ROOT / segment["thumbnail"]).is_file(), f"Thumbnail file missing ({name})")
    all_words = {(row["segment_id"], index) for row in transcript["segments"] for index, _ in enumerate(row.get("words", []))}
    all_fallback = {row["segment_id"] for row in transcript["segments"] if not row.get("words")}
    all_lecture = {row["state_id"] for row in ocr["slides"] if row["content_type"] in config["ocr_content_types"]}
    same(covered_words, all_words, "Every source word is covered")
    same(covered_fallback, all_fallback, "Every fallback ASR unit is covered")
    same(covered_states, all_lecture, "Every lecture slide state is covered")
    return {
        "status": "passed", "validation_scope": "structural_and_content_assembly",
        "human_listening_or_image_review": "not_performed_by_this_script",
        "accuracy_note": "Kết quả xác minh cấu trúc, nguồn và cách ghép; không đo độ chính xác ASR/OCR hoặc mức liên quan tìm kiếm.",
        "video_id": video_id, "corpus_path": corpus_path.relative_to(ROOT).as_posix(), "corpus_id": corpus["corpus_id"],
        "segment_count": len(segments), "duration_seconds": duration,
        "source_sha256_checks": "passed", "canonical_corpus_id_check": "passed",
        "timeline_and_unique_id_checks": "passed", "asr_overlap_and_text_checks": "passed",
        "ocr_overlap_and_dedup_checks": "passed", "thumbnail_selection_checks": "passed",
        "covered_source_word_count": len(covered_words),
        "zero_duration_word_count": sum(word["start"] == word["end"] for row in transcript["segments"] for word in row.get("words", [])),
        "covered_lecture_state_count": len(covered_states),
        "excluded_nonlecture_state_count": len(ocr["slides"]) - len(all_lecture),
        "reviewed_usable_time_override_count": len(timeline),
        "modality_counts": dict(modality_counts), "removed_repeated_line_occurrences": duplicated_line_occurrences,
    }


def rel_url(path, folder):
    return html.escape(os.path.relpath(path, folder).replace("\\", "/"), quote=True)


class PageAudit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.references, self.ids, self.seek_buttons = [], [], []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "id" in attributes:
            self.ids.append(attributes["id"])
        for attribute in ("href", "src"):
            if attribute in attributes:
                self.references.append(attributes[attribute])
        if tag == "button" and "data-start" in attributes:
            self.seek_buttons.append((float(attributes["data-start"]), float(attributes["data-end"])))


def audit_page(path, samples):
    page = PageAudit()
    page.feed(path.read_text(encoding="utf-8"))
    require(len(set(page.ids)) == len(page.ids), "Duplicate review-page HTML ID")
    same(page.seek_buttons, [(sample["segment"]["start"], sample["segment"]["end"]) for sample in samples], "Review video seek buttons")
    linked_pages = {}
    for reference in page.references:
        parsed = urlsplit(reference)
        if parsed.scheme or not parsed.path:
            continue
        target = (path.parent / unquote(parsed.path)).resolve()
        require(target.is_file(), f"Broken review-page local reference: {reference}")
        if parsed.fragment and target.suffix.lower() == ".html":
            if target not in linked_pages:
                audit = PageAudit()
                audit.feed(target.read_text(encoding="utf-8"))
                linked_pages[target] = set(audit.ids)
            require(unquote(parsed.fragment) in linked_pages[target], f"Broken review-page anchor: {reference}")
    return {"local_references_checked": len(page.references), "all_local_references_exist": True,
            "linked_html_anchors_exist": True, "unique_html_ids": True, "video_seek_buttons": len(page.seek_buttons)}


def sample_indexes(video_id, count):
    if video_id == "v01" and count == 51:
        return [0, 2, 6, 11, 19, 25, 37, 44, 49, 50]
    return sorted({round(index * (count - 1) / (min(10, count) - 1)) for index in range(min(10, count))}) if count > 1 else [0]


def render_review(corpus, validation, folder):
    video_id = corpus["video_id"]
    feedback_path = folder / "user_review.json"
    feedback = read_json(feedback_path) if feedback_path.is_file() else None
    current_feedback = feedback if feedback and feedback.get("corpus_id") == corpus["corpus_id"] else None
    human_review_status = current_feedback["status"] if current_feedback else "pending"
    if current_feedback:
        human_review_note = (f'Người dùng đã xem trang 10 đoạn mẫu và phản hồi: '
                             f'{html.escape(current_feedback["summary_vi"])} '
                             f'<a href="user_review.json">Ghi nhận phản hồi</a>. '
                             'Phản hồi tổng thể này chưa gán lỗi riêng từng đoạn hoặc đo độ lệch timestamp.')
    else:
        human_review_note = 'Chưa có phản hồi của người dùng được gắn với phiên bản corpus hiện tại.'
    video_url = rel_url(ROOT / corpus["video_path"], folder)
    asr_review = rel_url(ROOT / f"results/asr/{video_id}_review.html", folder)
    ocr_review = rel_url(ROOT / f"results/ocr/{video_id}/review.html", folder)
    asr_source = rel_url(ROOT / corpus["sources"]["transcript"]["path"], folder)
    ocr_source = rel_url(ROOT / corpus["sources"]["ocr"]["path"], folder)
    samples, cards = [], []
    for index in sample_indexes(video_id, len(corpus["segments"])):
        segment = corpus["segments"][index]
        labels = []
        if not segment["asr_text"] and segment["ocr_text"]:
            labels.append("Chỉ có OCR — đoạn vẫn được giữ")
        if not segment["ocr_text"] and segment["asr_text"]:
            labels.append("Chỉ có lời nói — đoạn vẫn được giữ")
        if not segment["asr_text"] and not segment["ocr_text"]:
            labels.append("Không có ASR/OCR bài giảng — giữ để đối chiếu, không lập chỉ mục tìm kiếm")
        if any((item["effective_start"], item["effective_end"]) != (item["source_start"], item["source_end"])
               for item in segment["ocr_evidence"]):
            labels.append("Có hiệu chỉnh khoảng OCR sau đối chiếu ảnh; bằng chứng giữ cả mốc gốc và mốc được dùng")
        repetitions = sum(len(line["occurrences"]) - 1 for line in segment["ocr_lines"])
        if repetitions:
            labels.append(f"Đã khử {repetitions} lần xuất hiện dòng OCR lặp")
        if {"v01_slide_0004", "v01_slide_0005"}.issubset({item["state_id"] for item in segment["ocr_evidence"]}):
            labels.append("Hai bố cục slide Nội dung: giữ cả bằng chứng, chữ chỉ xuất hiện một lần")
        samples.append({"sample_index": index, "labels": labels, "segment": segment})
        speech_details = []
        for item in segment["asr_evidence"]:
            speech_details.append(f'<li><code>{html.escape(item["segment_id"])}</code> · câu gốc {item["source_start"]:.3f}–{item["source_end"]:.3f}s · giao {item["overlap_start"]:.3f}–{item["overlap_end"]:.3f}s · chỉ số từ {html.escape(str(item["word_indices"]))}<br>{html.escape(item["text"])}</li>')
        slide_details = []
        for item in segment["ocr_evidence"]:
            image_url = rel_url(ROOT / item["image_path"], folder)
            state_id = html.escape(item["state_id"])
            slide_details.append(f'<li><a href="{ocr_review}#{state_id}">{state_id}</a> · khoảng nguồn gốc {item["source_start"]:.3f}–{item["source_end"]:.3f}s · khoảng được dùng {item["effective_start"]:.3f}–{item["effective_end"]:.3f}s · giao {item["overlap_start"]:.3f}–{item["overlap_end"]:.3f}s · <a href="{image_url}">ảnh nguồn tại {item["representative_timestamp"]:.3f}s</a><br>Các dòng được nhận: {html.escape(str(item["line_indices"]))}</li>')
        image_url = rel_url(ROOT / segment["thumbnail"], folder)
        dedup_details = [{"text": line["text"], "occurrences": line["occurrences"]} for line in segment["ocr_lines"] if len(line["occurrences"]) > 1]
        badges = "".join(f'<p class="notice">{html.escape(label)}</p>' for label in labels)
        cards.append(f'''<section id="{html.escape(segment['segment_id'])}">
<h2>{html.escape(segment['segment_id'])} · {segment['start']:.3f}–{segment['end']:.3f} giây</h2>{badges}
<p><button data-start="{segment['start']}" data-end="{segment['end']}">Phát đoạn này</button> · <a href="{video_url}#t={segment['start']},{segment['end']}">Mở video tại mốc</a></p>
<div class="layout"><div><a href="{image_url}"><img loading="lazy" src="{image_url}" alt="Ảnh trong đoạn {html.escape(segment['segment_id'])}"></a>
<p class="muted">Ảnh tại {segment['thumbnail_timestamp']:.3f}s, nằm trong đoạn; nguồn {html.escape(str(segment['thumbnail_state_id'] or 'khung hình video ngoài slide bài giảng'))}.</p></div>
<div><h3>Lời nói ASR</h3><pre>{html.escape(segment['asr_text']) or '(Không có lời nói được nhận trong đoạn)'}</pre>
<h3>Chữ slide OCR sau khử lặp</h3><pre>{html.escape(segment['ocr_text']) or '(Không có chữ slide bài giảng trong đoạn)'}</pre></div></div>
<details><summary>Bằng chứng lời nói ({len(segment['asr_evidence'])} câu nguồn)</summary><p><a href="{asr_review}">Trang đối chiếu ASR gốc</a> · <a href="{asr_source}">JSON nguồn</a></p><ol>{''.join(speech_details)}</ol></details>
<details><summary>Bằng chứng slide ({len(segment['ocr_evidence'])} trạng thái)</summary><p><a href="{ocr_source}">JSON OCR nguồn</a></p><ol>{''.join(slide_details)}</ol></details>
<details><summary>Dòng OCR lặp và các nguồn được giữ</summary><pre>{html.escape(json.dumps(dedup_details, ensure_ascii=False, indent=2)) if dedup_details else '(Không có dòng lặp trong đoạn)'}</pre></details></section>''')
    write_json(folder / "review_samples.json", {"video_id": video_id, "corpus_id": corpus["corpus_id"], "sample_count": len(samples),
                                               "selection_note": "Mẫu bao phủ đầu/cuối bài, hai bố cục Nội dung, ranh giới và các phần chính.",
                                               "human_review_status": human_review_status, "samples": samples})
    timing_note = ""
    if "ocr_timeline" in corpus["sources"]:
        timeline_path = ROOT / corpus["sources"]["ocr_timeline"]["path"]
        timeline_document = read_json(timeline_path)
        interval_list = "; ".join(f'{item["state_id"]}: nguồn {item["source_start"]:.3f}–{item["source_end"]:.3f}s, dùng {item["usable_start"]:.3f}–{item["usable_end"]:.3f}s'
                                  for item in timeline_document["overrides"])
        timing_note = f'<p class="notice">Áp dụng điều chỉnh thời gian riêng sau đối chiếu ảnh: {html.escape(interval_list)}. Chữ và timestamp nguồn OCR vẫn được giữ nguyên. Đây là hiệu chỉnh cho pilot; bộ phát hiện chuyển slide chưa được sửa tổng quát. <a href="{rel_url(timeline_path, folder)}">Hồ sơ điều chỉnh</a>'
        if timeline_document.get("evidence_contact"):
            timing_note += f' · <a href="{rel_url(ROOT / timeline_document["evidence_contact"], folder)}">Ảnh đối chiếu ranh giới cuối bài (16 mẫu 990–1005 giây)</a>' if video_id == "v01" else f' · <a href="{rel_url(ROOT / timeline_document["evidence_contact"], folder)}">Ảnh đối chiếu ranh giới</a>'
        timing_note += '.</p>'
    page = '''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Đối chiếu bộ đoạn tìm kiếm</title><style>
body{font:16px/1.55 system-ui,sans-serif;max-width:1450px;margin:28px auto;padding:0 20px;background:#f4f6f9;color:#172333}h1{font-size:28px}h2{font-size:21px}h3{font-size:17px;margin-bottom:5px}section,.intro{background:white;border:1px solid #d6deea;border-radius:10px;padding:20px;margin:22px 0}.layout{display:grid;grid-template-columns:1fr 1fr;gap:22px}img{width:100%;height:auto}video{width:min(100%,820px);max-height:470px;background:#101623}pre{font:15px/1.55 system-ui;white-space:pre-wrap;overflow-wrap:anywhere;margin-top:4px}details{padding:10px 0;border-top:1px solid #e2e6ed}summary{cursor:pointer;font-weight:600}li{margin:10px 0}a{color:#175aaa}button{border:0;border-radius:6px;padding:9px 15px;background:#1e5798;color:white;cursor:pointer;font:inherit}.notice{background:#edf4ff;border-left:4px solid #4278bc;padding:8px 12px}.muted{color:#566579;font-size:14px}code{overflow-wrap:anywhere}@media(max-width:850px){.layout{grid-template-columns:1fr}}.player-tools{display:flex;gap:12px;align-items:center;flex-wrap:wrap}
</style></head><body>'''
    page += f'''<h1>Đối chiếu {len(samples)} đoạn tìm kiếm: {html.escape(video_id)}</h1><div class="intro">
<p><b>{html.escape(corpus['title'])}</b></p><p>{len(corpus['segments'])} đoạn · cửa sổ {corpus['config']['window_seconds']} giây · bước dịch {corpus['config']['stride_seconds']} giây · thời lượng {corpus['duration_seconds']:.6f} giây.</p>
<p>Đã kiểm tra tự động toàn bộ timeline, nguồn, từ ASR, chữ OCR, khử lặp và ảnh. Trang này phục vụ đối chiếu 10 mẫu; kiểm tra tự động không xác nhận chữ nhận dạng đúng hoặc kết quả tìm kiếm liên quan.</p>
<p class="notice">{human_review_note}</p>
<p>ASR và OCR cùng được dùng để lập một bộ đoạn cho cả TF-IDF và E5. Giữ nguyên dấu và lỗi nhận dạng còn lại; không đưa chữ PDF hoặc bản chép tay vào corpus. OCR mở đầu/kết thúc đã bỏ qua; lời nói vẫn được giữ theo timestamp.</p>
{timing_note}
<p><a href="validation.json">Báo cáo kiểm tra</a> · <a href="review_samples.json">10 mẫu JSON</a> · <a href="{rel_url(ROOT / f'processed/segments/{video_id}.json', folder)}">Corpus chung</a> · <a href="{asr_review}">Đối chiếu ASR</a> · <a href="{ocr_review}">Đối chiếu OCR</a></p>
<p class="muted">Corpus ID: <code>{html.escape(corpus['corpus_id'])}</code></p>
<video id="player" controls preload="metadata" src="{video_url}"></video><div class="player-tools"><button id="pause">Tạm dừng</button><span id="playing" aria-live="polite">Chọn “Phát đoạn này” bên dưới.</span></div></div>{''.join(cards)}
<script>
const player=document.getElementById('player');let endTime=null;
document.querySelectorAll('button[data-start]').forEach(button=>button.addEventListener('click',()=>{{
 const start=Number(button.dataset.start);endTime=Number(button.dataset.end);
 const seek=()=>{{player.currentTime=start;player.play().catch(()=>{{}});}};
 if(player.readyState>=1)seek();else player.addEventListener('loadedmetadata',seek,{{once:true}});
 document.getElementById('playing').textContent=`Đang phát ${{start.toFixed(3)}}–${{endTime.toFixed(3)}} giây; tự dừng ở cuối đoạn.`;
 player.scrollIntoView({{behavior:'smooth',block:'center'}});
}}));
player.addEventListener('timeupdate',()=>{{if(endTime!==null && player.currentTime>=endTime){{player.pause();endTime=null;}}}});
document.getElementById('pause').addEventListener('click',()=>player.pause());
</script></body></html>'''
    (folder / "review.html").write_text(page, encoding="utf-8")
    validation["review_page_checks"] = audit_page(folder / "review.html", samples)
    validation["review_sample_count"] = len(samples)
    validation["review_sample_indexes"] = [item["sample_index"] for item in samples]
    validation["human_review_status"] = human_review_status
    if current_feedback:
        validation["user_feedback_path"] = feedback_path.relative_to(ROOT).as_posix()
        validation["asr_quality_user_feedback"] = current_feedback["asr_quality"]
        validation["ocr_quality_user_feedback"] = current_feedback["ocr_quality"]
        validation["timestamp_feedback"] = current_feedback["timestamp_feedback"]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video-id", default="v01")
    args = parser.parse_args()
    require(args.video_id and all(char.isalnum() or char in "_-" for char in args.video_id), "Invalid video ID")
    corpus_path = ROOT / f"processed/segments/{args.video_id}.json"
    require(corpus_path.is_file(), f"Chưa có corpus: {corpus_path}. Chạy build_segments.py trước.")
    corpus = read_json(corpus_path)
    same(corpus["video_id"], args.video_id, "Requested video ID")
    folder = ROOT / f"results/segments/{args.video_id}"
    folder.mkdir(parents=True, exist_ok=True)
    try:
        validation = verify(corpus, corpus_path)
        # The page links to validation.json; write the structural report before
        # auditing those links on a new video. The final report adds page checks.
        write_json(folder / "validation.json", validation)
        render_review(corpus, validation, folder)
    except (ValueError, KeyError, TypeError) as error:
        write_json(folder / "validation.json", {"status": "failed", "video_id": args.video_id, "error": str(error),
                                                "validation_scope": "structural_and_content_assembly"})
        raise
    write_json(folder / "validation.json", validation)
    print(json.dumps(validation, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
