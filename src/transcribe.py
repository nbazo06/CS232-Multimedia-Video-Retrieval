"""Extract mono 16 kHz audio and transcribe it on the original video timeline."""

from __future__ import annotations

import argparse
import csv
from dataclasses import asdict
from datetime import datetime, timezone, timedelta
from importlib.metadata import version
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
from time import perf_counter
import wave

ROOT = Path(__file__).resolve().parents[1]


def save_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    temporary.replace(path)


def timestamp(seconds: float, separator: str = ".") -> str:
    milliseconds = round(seconds * 1000)
    hours, rest = divmod(milliseconds, 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    seconds, milliseconds = divmod(rest, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02}{separator}{milliseconds:03}"


def validate_transcript(report: dict) -> dict:
    """Validate every segment and word, including the offset of a cut audio sample."""
    rows = report["segments"]
    if not rows or not any(row["text"].strip() for row in rows):
        raise ValueError("No speech was recognized")
    lower = report["sample_offset_seconds"]
    upper = min(report["video_duration_seconds"], lower + report["audio_duration_seconds"])
    # Allow only WAV/frame rounding; do not silently clip bad timestamps.
    tolerance = 0.05
    previous_start = lower
    identifiers = set()
    words_count = 0
    for row in rows:
        start, end = row["start"], row["end"]
        if row["segment_id"] in identifiers:
            raise ValueError("Duplicate segment ID")
        identifiers.add(row["segment_id"])
        if not all(math.isfinite(x) for x in (start, end)) or not (lower <= start < end <= upper + tolerance):
            raise ValueError(f"Invalid segment timestamps: {row['segment_id']} {start, end}")
        if start < previous_start:
            raise ValueError("Segments are not ordered by start time")
        previous_start = start
        previous_word_start = start
        for word in row["words"]:
            ws, we = word["start"], word["end"]
            if not all(math.isfinite(x) for x in (ws, we, word["probability"])):
                raise ValueError("Non-finite word value")
            if not (start - tolerance <= ws <= we <= end + tolerance) or ws < previous_word_start - tolerance:
                raise ValueError(f"Invalid word timestamps in {row['segment_id']}: {word}")
            if not 0 <= word["probability"] <= 1:
                raise ValueError("Invalid word probability")
            previous_word_start = ws
            words_count += 1
    if not words_count:
        raise ValueError("Word timestamps are missing")
    return {"status": "passed", "segment_count": len(rows), "word_count": words_count,
            "first_speech_start": rows[0]["start"], "last_speech_end": rows[-1]["end"],
            "timestamp_tolerance_seconds": tolerance,
            "note": "Structural/timeline checks only; speech accuracy still requires listening."}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video-id", default="v01")
    parser.add_argument("--offset", type=float, default=0.0, help="Original video time in seconds")
    parser.add_argument("--duration", type=float, help="Omit to transcribe through the end")
    parser.add_argument("--output-stem", help="Output basename, e.g. v01_test")
    parser.add_argument("--force", action="store_true", help="Replace existing output for this run")
    parser.add_argument("--asr-model", default="whisper-small", help="Model folder inside model_cache_root (default keeps the pilot)")
    parser.add_argument("--device", help="cpu or cuda; default from environment.local.json")
    parser.add_argument("--compute-type", default=None, help="int8 on CPU (pilot), float16 on CUDA")
    parser.add_argument("--output-dir", default="processed/transcripts", help="Folder for transcripts; audio goes to <dir>/audio when not the default")
    parser.add_argument("--no-condition", action="store_true", help="condition_on_previous_text=False (pilot keeps True)")
    parser.add_argument("--hallucination-silence-threshold", type=float, help="Skip silent gaps longer than this inside suspected hallucinations")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.video_id):
        parser.error("video-id must contain only letters, digits, '-' or '_'")
    stem = args.output_stem or (args.video_id if args.duration is None and args.offset == 0 else f"{args.video_id}_{args.offset:g}_{args.duration if args.duration else 'end'}")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", stem) or stem in (".", ".."):
        parser.error("Invalid output-stem")
    if not math.isfinite(args.offset) or args.offset < 0 or (args.duration is not None and (not math.isfinite(args.duration) or args.duration <= 0)):
        parser.error("offset must be >= 0; duration must be > 0")
    with (ROOT / "data/pilots/metadata.csv").open(encoding="utf-8-sig", newline="") as handle:
        matches = [row for row in csv.DictReader(handle) if row["video_id"] == args.video_id]
    if len(matches) != 1:
        raise ValueError("Expected exactly one matching video in metadata.csv")
    metadata = matches[0]
    video = ROOT / metadata["video_path"]
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,start_time", "-of", "json", str(video),
    ], text=True, encoding="utf-8"))
    video_duration = float(probe["format"]["duration"])
    if args.offset >= video_duration:
        parser.error("offset is outside the video")
    audio_streams = [s for s in probe["streams"] if s["codec_type"] == "audio"]
    if not audio_streams:
        raise ValueError("Video has no audio stream")
    if abs(float(audio_streams[0].get("start_time", 0))) > 0.001:
        raise ValueError("Nonzero audio stream start: align audio to the video before using this script")
    output = ROOT / args.output_dir / f"{stem}.json"
    if output.exists() and not args.force:
        raise FileExistsError(f"Output already exists: {output}; use --force to replace it")
    output.parent.mkdir(parents=True, exist_ok=True)
    audio = (ROOT / "processed/audio" if args.output_dir == "processed/transcripts" else ROOT / args.output_dir / "audio") / f"{stem}.wav"
    audio.parent.mkdir(parents=True, exist_ok=True)
    temporary_audio = audio.with_suffix(".tmp.wav")
    run_started = perf_counter()
    started = perf_counter()
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y", "-i", str(video), "-ss", str(args.offset)]
    if args.duration is not None:
        command += ["-t", str(args.duration)]
    command += ["-map", "0:a:0", "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(temporary_audio)]
    subprocess.run(command, check=True)
    with wave.open(str(temporary_audio), "rb") as wav:
        audio_duration = wav.getnframes() / wav.getframerate()
        audio_format = {"sample_rate": wav.getframerate(), "channels": wav.getnchannels(), "sample_width_bytes": wav.getsampwidth()}
    if audio_format != {"sample_rate": 16000, "channels": 1, "sample_width_bytes": 2} or audio_duration <= 0:
        raise ValueError("Unexpected extracted WAV format")
    temporary_audio.replace(audio)
    extraction_seconds = perf_counter() - started
    config = json.loads((ROOT / "config/environment.local.json").read_text(encoding="utf-8"))
    os.environ.setdefault("OMP_NUM_THREADS", str(config["cpu_threads"]))
    os.environ.setdefault("MKL_NUM_THREADS", str(config["cpu_threads"]))
    device = args.device or config["device"]
    compute_type = args.compute_type or ("int8" if device == "cpu" else "float16")
    if device == "cuda":
        import glob
        import site
        for dll_dir in glob.glob(str(Path(site.getsitepackages()[-1]) / "nvidia" / "*" / "bin")):
            os.add_dll_directory(dll_dir)
            os.environ["PATH"] = dll_dir + os.pathsep + os.environ["PATH"]
    from faster_whisper import WhisperModel
    model_path = Path(config["model_cache_root"]) / args.asr_model
    revision = config.get("asr_revisions", {}).get(args.asr_model, config["asr_revision"])
    started = perf_counter()
    model = WhisperModel(str(model_path), device=device, compute_type=compute_type, cpu_threads=config["cpu_threads"])
    load_seconds = perf_counter() - started
    options = {"language": "vi", "vad_filter": True, "word_timestamps": True, "beam_size": 5,
               "condition_on_previous_text": not args.no_condition, "initial_prompt": None, "hotwords": None}
    if args.hallucination_silence_threshold is not None:
        options["hallucination_silence_threshold"] = args.hallucination_silence_threshold
    started = perf_counter()
    segments, info = model.transcribe(str(audio), **options)
    rows = []
    print(f"Transcribing {args.video_id}: {audio_duration:.3f}s, offset {args.offset:.3f}s, {args.asr_model} {device} {compute_type}", flush=True)
    for segment in segments:
        row = {
            "segment_id": f"{stem}_asr_{len(rows):05d}", "video_id": args.video_id,
            "start": round(segment.start + args.offset, 3), "end": round(segment.end + args.offset, 3),
            "text": segment.text,  # Preserve model output, including original spaces/diacritics.
            "avg_logprob": float(segment.avg_logprob), "no_speech_prob": float(segment.no_speech_prob),
            "compression_ratio": float(segment.compression_ratio),
            "words": [{"start": round(word.start + args.offset, 3), "end": round(word.end + args.offset, 3),
                       "word": word.word, "probability": float(word.probability)} for word in (segment.words or [])],
        }
        rows.append(row)
        print(f"[{timestamp(row['start'])} --> {timestamp(row['end'])}] {row['text'].strip()}", flush=True)
    inference_seconds = perf_counter() - started
    vad_options = asdict(info.vad_options) if info.vad_options else None
    if vad_options and math.isinf(vad_options["max_speech_duration_s"]):
        vad_options["max_speech_duration_s"] = None  # JSON null records the unlimited default.
    report = {
        "schema_version": 1, "video_id": args.video_id, "title": metadata["title"],
        "video_path": metadata["video_path"], "audio_path": audio.relative_to(ROOT).as_posix(),
        "video_duration_seconds": video_duration, "sample_offset_seconds": args.offset,
        "requested_duration_seconds": args.duration, "audio_duration_seconds": audio_duration,
        "audio_format": audio_format, "language": info.language,
        "duration_after_vad_seconds": float(info.duration_after_vad),
        "created_at": datetime.now(timezone(timedelta(hours=7))).isoformat(),
        "source_file": {"size_bytes": video.stat().st_size, "mtime_ns": video.stat().st_mtime_ns},
        "asr_config": {"model": f"Systran/faster-{args.asr_model}", "revision": revision,
                       "model_path": str(model_path), "device": device, "compute_type": compute_type,
                       "cpu_threads": config["cpu_threads"], "options": options,
                       "effective_options": asdict(info.transcription_options),
                       "vad_parameters": vad_options,
                       "vad_note": "max_speech_duration_s=null means unlimited",
                       "versions": {name: version(name) for name in ("faster-whisper", "ctranslate2", "onnxruntime")}},
        "timing": {"audio_extraction_seconds": round(extraction_seconds, 3), "model_load_seconds": round(load_seconds, 3),
                   "inference_seconds": round(inference_seconds, 3), "real_time_factor": round(inference_seconds / audio_duration, 4),
                   "elapsed_seconds": round(perf_counter() - run_started, 3)},
        "segments": rows,
    }
    try:
        report["validation"] = validate_transcript(report)
    except ValueError as error:
        # Preserve expensive raw inference even when a timeline check fails.
        report["validation"] = {"status": "failed", "error": str(error)}
        save_json(output, report)
        raise
    save_json(output, report)
    output.with_suffix(".txt").write_text("\n".join(f"[{timestamp(r['start'])} --> {timestamp(r['end'])}] {r['text'].strip()}" for r in rows) + "\n", encoding="utf-8")
    output.with_suffix(".srt").write_text("\n\n".join(f"{i}\n{timestamp(r['start'], ',')} --> {timestamp(r['end'], ',')}\n{r['text'].strip()}" for i, r in enumerate(rows, 1)) + "\n", encoding="utf-8")
    print(f"Saved {output.relative_to(ROOT)}: {len(rows)} segments, {report['validation']['word_count']} words; inference {inference_seconds:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
