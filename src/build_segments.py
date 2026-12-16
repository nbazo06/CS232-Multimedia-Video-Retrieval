"""Build a shared, traceable ASR/OCR corpus on the original video timeline."""
from __future__ import annotations

import argparse
from bisect import bisect_left
import copy
import csv
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys

from segment_data import ROOT, corpus_digest, normalize_text, validate_corpus
from transcribe import save_json


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_config(config: dict) -> None:
    for key in ("window_seconds", "stride_seconds"):
        value = config[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{key} must be finite and positive")
    if config["stride_seconds"] > config["window_seconds"]:
        raise ValueError("stride_seconds must not exceed window_seconds (would leave gaps)")
    expected = {"asr_selection": "word_overlap", "ocr_content_types": ["slide"],
                "normalization": "NFC_whitespace",
                "ocr_deduplication": "casefold_exact_line_within_segment",
                "thumbnail_selection": "frame_in_window_and_dominant_slide"}
    if any(config.get(key) != value for key, value in expected.items()):
        raise ValueError("Unsupported segment processing rule in config")


def windows(duration: float, length: float, stride: float):
    # Decimal avoids cumulative float drift for fractional user configurations.
    duration_d, length_d, stride_d = map(lambda x: Decimal(str(x)), (duration, length, stride))
    index = 0
    while index * stride_d < duration_d:
        start = index * stride_d
        yield float(start), float(min(start + length_d, duration_d))
        index += 1


def word_overlaps(word: dict, start: float, end: float) -> bool:
    ws, we = word["start"], word["end"]
    return start <= ws < end if ws == we else ws < end and we > start


def speech_evidence(rows: list[dict], start: float, end: float) -> list[dict]:
    evidence = []
    for row in rows:
        words = row.get("words", [])
        if words:
            indices = [i for i, word in enumerate(words) if word_overlaps(word, start, end)]
            if not indices:
                continue
            text = normalize_text("".join(words[i]["word"] for i in indices))
            selection = "word_overlap"
        elif row["start"] < end and row["end"] > start:
            indices, text, selection = [], normalize_text(row["text"]), "segment_fallback"
        else:
            continue
        if text:
            evidence.append({"segment_id": row["segment_id"], "source_start": row["start"],
                             "source_end": row["end"], "overlap_start": max(start, row["start"]),
                             "overlap_end": min(end, row["end"]), "selection": selection,
                             "word_indices": indices, "text": text})
    return evidence


def slide_evidence(rows: list[dict], start: float, end: float):
    evidence, unique_lines, lookup = [], [], {}
    for row in rows:
        if row["content_type"] != "slide" or row["start"] >= end or row["end"] <= start:
            continue
        indices, texts = [], []
        for index, line in enumerate(row["lines"]):
            text = normalize_text(line["text"])
            if not line["accepted"] or not text:
                continue
            indices.append(index)
            texts.append(text)
            key = text.casefold()
            if key not in lookup:
                lookup[key] = len(unique_lines)
                unique_lines.append({"text": text, "occurrences": []})
            unique_lines[lookup[key]]["occurrences"].append({"state_id": row["state_id"], "line_index": index})
        evidence.append({"state_id": row["state_id"], "source_start": row.get("_source_start", row["start"]),
                         "source_end": row.get("_source_end", row["end"]),
                         "effective_start": row["start"], "effective_end": row["end"],
                         "overlap_start": max(start, row["start"]),
                         "overlap_end": min(end, row["end"]), "image_path": row["image_path"],
                         "representative_timestamp": row["representative_timestamp"],
                         "line_indices": indices, "text": "\n".join(texts)})
    return evidence, unique_lines


def apply_ocr_timeline(slides: list[dict], timeline: dict) -> list[dict]:
    """Apply reviewed interval subsets to a copy, retaining the raw OCR bounds."""
    effective = copy.deepcopy(slides)
    lookup = {row["state_id"]: row for row in effective}
    seen = set()
    for change in timeline["overrides"]:
        state_id = change["state_id"]
        if state_id in seen or state_id not in lookup:
            raise ValueError("Unknown or duplicate state in OCR timeline override")
        seen.add(state_id)
        row = lookup[state_id]
        start, end = change["usable_start"], change["usable_end"]
        if (change["source_start"], change["source_end"]) != (row["start"], row["end"]):
            raise ValueError("OCR timeline override no longer matches its source state")
        if not all(math.isfinite(v) for v in (start, end)) or not row["start"] <= start < end <= row["end"]:
            raise ValueError("Reviewed usable time must be a subset of the raw OCR interval")
        row["_source_start"], row["_source_end"] = row["start"], row["end"]
        row["start"], row["end"] = start, end
    return effective


def choose_thumbnail(frames: list[dict], frame_times: list[float], slides: list[dict], start: float, end: float):
    candidates = [row for row in slides if row["content_type"] == "slide" and row["start"] < end and row["end"] > start]
    candidates.sort(key=lambda row: (-(min(end, row["end"]) - max(start, row["start"])), row["start"]))
    if candidates:
        dominant = candidates[0]
        lower, upper = max(start, dominant["start"]), min(end, dominant["end"])
        available = frames[bisect_left(frame_times, lower):bisect_left(frame_times, upper)]
    else:
        lower, upper, available = start, end, []
    if not available:
        lower, upper = start, end
        available = frames[bisect_left(frame_times, start):bisect_left(frame_times, end)]
    if not available:
        raise ValueError(f"No sampled thumbnail inside [{start}, {end}); extract frames more frequently")
    frame = min(available, key=lambda row: (abs(row["timestamp_seconds"] - (lower + upper) / 2), row["timestamp_seconds"]))
    actual_state = next((row["state_id"] for row in candidates if row["start"] <= frame["timestamp_seconds"] < row["end"]), None)
    return frame, actual_state


def build_records(video_id: str, duration: float, asr: list[dict], slides: list[dict], frames: list[dict], config: dict) -> list[dict]:
    validate_config(config)
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid duration")
    records, frame_times = [], [frame["timestamp_seconds"] for frame in frames]
    for index, (start, end) in enumerate(windows(duration, config["window_seconds"], config["stride_seconds"])):
        speech = speech_evidence(asr, start, end)
        slide_sources, lines = slide_evidence(slides, start, end)
        asr_text = " ".join(row["text"] for row in speech)
        ocr_text = "\n".join(row["text"] for row in lines)
        frame, state_id = choose_thumbnail(frames, frame_times, slides, start, end)
        records.append({"segment_id": f"{video_id}_seg_{index:05d}", "video_id": video_id,
                        "start": start, "end": end, "asr_text": asr_text, "ocr_text": ocr_text,
                        "search_text": "\n".join(text for text in (asr_text, ocr_text) if text),
                        "thumbnail": frame["image_path"], "thumbnail_timestamp": frame["timestamp_seconds"],
                        "thumbnail_frame_id": frame["frame_id"], "thumbnail_state_id": state_id,
                        "source_flags": {"asr": bool(asr_text), "ocr": bool(ocr_text)},
                        "asr_evidence": speech, "ocr_evidence": slide_sources, "ocr_lines": lines})
    return records


def workspace_file(value: str) -> Path:
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError(f"Expected a file inside the project: {value}")
    return path


def check_source_file(source_file: dict, video: Path) -> None:
    stat = video.stat()
    if source_file != {"size_bytes": stat.st_size, "mtime_ns": stat.st_mtime_ns}:
        raise ValueError("Video has changed since preprocessing; rerun ASR/frame extraction")


def check_inputs(video_id, metadata, duration, asr, ocr, manifest):
    """Fail clearly on stale files, sample-only ASR, or mismatched timelines."""
    video_path = metadata["video_path"]
    video = workspace_file(video_path)
    for document in (asr, ocr, manifest):
        if document["video_id"] != video_id:
            raise ValueError("Mismatched source video ID")
    for document in (asr, manifest):
        if document["video_path"] != video_path:
            raise ValueError("Mismatched source video path")
        check_source_file(document["source_file"], video)
    for source_duration in (float(metadata["duration_seconds"]), asr["video_duration_seconds"],
                            ocr["duration_seconds"], manifest["duration_seconds"]):
        if not math.isfinite(source_duration) or abs(source_duration - duration) > 0.01:
            raise ValueError("Source durations differ by more than 0.01 seconds")
    if asr["sample_offset_seconds"] != 0 or abs(asr["audio_duration_seconds"] - duration) > 0.05:
        raise ValueError("Stage 5 needs a full-video transcript, not an audio sample")
    for rows, id_key in ((asr["segments"], "segment_id"), (ocr["slides"], "state_id")):
        seen, previous = set(), -1
        for row in rows:
            start, end = row["start"], row["end"]
            if row[id_key] in seen or row["video_id"] != video_id:
                raise ValueError("Duplicate source ID or inconsistent video ID")
            seen.add(row[id_key])
            if not all(math.isfinite(v) for v in (start, end)) or not 0 <= start < end <= duration + 0.01 or start < previous:
                raise ValueError("Invalid/unordered source timestamps")
            previous = start
    for row in asr["segments"]:
        previous = row["start"]
        if not isinstance(row["text"], str):
            raise ValueError("Invalid ASR text")
        for word in row.get("words", []):
            ws, we = word["start"], word["end"]
            if not all(math.isfinite(v) for v in (ws, we)) or not row["start"] <= ws <= we <= row["end"] or ws < previous:
                raise ValueError("Word timestamp outside its ASR source interval or out of order")
            if not isinstance(word["word"], str):
                raise ValueError("Invalid ASR word text")
            previous = ws
    lookup, previous = {}, -1
    for frame in manifest["frames"]:
        t = frame["timestamp_seconds"]
        if frame["frame_id"] in lookup or not math.isfinite(t) or not (0 <= t < duration and t > previous):
            raise ValueError("Invalid, duplicate or unordered frame")
        workspace_file(frame["image_path"])
        lookup[frame["frame_id"]], previous = frame, t
    if not lookup:
        raise ValueError("No sampled frames")
    previous_end = 0
    for row in ocr["slides"]:
        if row["content_type"] not in ("slide", "non_lecture") or abs(row["start"] - previous_end) > 1e-6:
            raise ValueError("Unclassified or nonconsecutive OCR states")
        previous_end = row["end"]
        frame = lookup[row["representative_frame_id"]]
        if frame["image_path"] != row["image_path"] or frame["timestamp_seconds"] != row["representative_timestamp"]:
            raise ValueError("OCR representative image does not match frame manifest")
        if not row["start"] <= row["representative_timestamp"] < row["end"]:
            raise ValueError("OCR representative timestamp outside its state")
        if any(not isinstance(line["accepted"], bool) or not isinstance(line["text"], str) for line in row["lines"]):
            raise ValueError("Invalid OCR line")
        if row["text"] != "\n".join(line["text"] for line in row["lines"] if line["accepted"]):
            raise ValueError("OCR text does not match accepted source lines")
    if abs(previous_end - duration) > 0.01:
        raise ValueError("OCR states do not cover the full source timeline")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video-id", default="v01")
    parser.add_argument("--config", default="config/segments_pilot.json")
    parser.add_argument("--force", action="store_true", help="Replace the generated shared corpus")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.video_id):
        parser.error("Invalid video ID")
    output = ROOT / f"processed/segments/{args.video_id}.json"
    if output.exists() and not args.force:
        parser.error(f"Output already exists: {output}; use --force to rebuild")
    paths = {"metadata": ROOT / "data/pilots/metadata.csv",
             "transcript": ROOT / f"processed/transcripts/{args.video_id}.json",
             "ocr": ROOT / f"processed/ocr/{args.video_id}.json",
             "frames": ROOT / f"processed/frames/{args.video_id}/manifest.json"}
    missing = [path.relative_to(ROOT).as_posix() for path in paths.values() if not path.is_file()]
    if missing:
        parser.error(f"Missing inputs: {missing}. Complete ASR/OCR/frame processing first.")
    config = load_json(workspace_file(args.config))
    validate_config(config)
    with paths["metadata"].open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    matching = [row for row in rows if row["video_id"] == args.video_id]
    if len(matching) != 1:
        raise ValueError("Expected exactly one matching video in metadata")
    metadata = matching[0]
    video = workspace_file(metadata["video_path"])
    workspace_file(metadata["pdf_path"])
    probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,start_time", "-of", "json", str(video)], encoding="utf-8"))
    stream = next(row for row in probe["streams"] if row["codec_type"] == "video")
    if abs(float(stream.get("start_time", 0))) > 0.001:
        raise ValueError("Nonzero video start needs explicit timeline alignment")
    duration = float(probe["format"]["duration"])
    asr, ocr, manifest = (load_json(paths[name]) for name in ("transcript", "ocr", "frames"))
    check_inputs(args.video_id, metadata, duration, asr, ocr, manifest)
    slides = ocr["slides"]
    timeline_path = ROOT / f"config/ocr_timeline_{args.video_id}.json"
    if timeline_path.is_file():
        timeline = load_json(timeline_path)
        if timeline["schema_version"] != 1 or timeline["video_id"] != args.video_id:
            raise ValueError("Invalid OCR timeline override document")
        if timeline["source_ocr_sha256"] != hashlib.sha256(paths["ocr"].read_bytes()).hexdigest():
            raise ValueError("OCR source changed; recheck the timing override before rebuilding")
        frame_lookup = {frame["frame_id"]: frame for frame in manifest["frames"]}
        for change in timeline["overrides"]:
            before, after = (frame_lookup[change[key]]["timestamp_seconds"] for key in ("previous_frame_id", "first_excluded_frame_id"))
            if not before < change["usable_end"] == after:
                raise ValueError("Reviewed end boundary does not match frame evidence")
        slides = apply_ocr_timeline(slides, timeline)
        paths["ocr_timeline"] = timeline_path
    segments = build_records(args.video_id, duration, asr["segments"], slides, manifest["frames"], config)
    corpus = {"schema_version": 1, "video_id": args.video_id, "title": metadata["title"],
              "video_path": metadata["video_path"], "pdf_path": metadata["pdf_path"],
              "duration_seconds": duration, "metadata_duration_seconds": float(metadata["duration_seconds"]),
              "created_at": datetime.now(timezone.utc).isoformat(), "config": config,
              "sources": {name: {"path": path.relative_to(ROOT).as_posix(),
                                  "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for name, path in paths.items()},
              "segments": segments,
              "note": "Raw ASR/OCR only; manual review references and PDF text are excluded. Times are on the original video timeline. OCR boundaries remain approximate."}
    corpus["corpus_id"] = corpus_digest(corpus)
    validate_corpus(corpus)
    save_json(output, corpus)
    counts = {"both": sum(row["source_flags"]["asr"] and row["source_flags"]["ocr"] for row in segments),
              "asr_only": sum(row["source_flags"]["asr"] and not row["source_flags"]["ocr"] for row in segments),
              "ocr_only": sum(row["source_flags"]["ocr"] and not row["source_flags"]["asr"] for row in segments),
              "empty": sum(not row["search_text"] for row in segments)}
    print(json.dumps({"output": output.relative_to(ROOT).as_posix(), "segments": len(segments),
                      "source_counts": counts, "corpus_id": corpus["corpus_id"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
