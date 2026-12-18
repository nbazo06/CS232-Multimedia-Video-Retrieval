"""ASR-v01-001: compare Whisper settings on the same listened clips, scored by WER/CER.

Every variant transcribes exactly the same clip audio, so differences come from the settings.
Prompts are built only from the slide OCR text of the same lecture (an independent source);
the team's reference transcripts are used for scoring only and never shown to the model.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asr_wer import score_pair  # noqa: E402

DEFAULT_VARIANTS = [
    {"name": "small_no_prompt", "model": "whisper-small", "prompt": False},
    {"name": "small_ocr_prompt", "model": "whisper-small", "prompt": True},
]
STOP = {"with", "from", "that", "this", "have", "will", "your", "what", "which", "there", "their", "about", "into",
        "when", "then", "than", "also", "such", "each", "more", "some", "only", "other", "these", "those"}


def ocr_terms(video_id: str, limit: int = 30) -> list[str]:
    """Frequent technical terms (Latin words, length >= 4) from the lecture's slide OCR."""
    corpus = json.loads((ROOT / f"processed/segments/{video_id}.json").read_text(encoding="utf-8"))
    counts = Counter()
    for row in corpus["segments"]:
        for term in re.findall(r"[A-Za-z][A-Za-z0-9\-]{3,}", row.get("ocr_text") or ""):
            if term.casefold() not in STOP:
                counts[term] += 1
    merged = {}
    for term, count in counts.most_common():
        merged.setdefault(term.casefold(), (term, 0))
        merged[term.casefold()] = (merged[term.casefold()][0], merged[term.casefold()][1] + count)
    ranked = sorted(merged.values(), key=lambda item: -item[1])
    return [term for term, _ in ranked[:limit]]


def build_prompt(video_id: str) -> str:
    return "Bài giảng tiếng Việt có thuật ngữ: " + ", ".join(ocr_terms(video_id)) + "."


def extract_clip(video: Path, start: float, end: float, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y", "-ss", str(start), "-t", str(end - start),
                    "-i", str(video), "-map", "0:a:0", "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(target)], check=True)


def reference_rows(paths: list[Path]) -> list[dict]:
    rows = []
    for path in paths:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows += [row for row in csv.DictReader(stream) if row.get("verified_text", "").strip()]
    return rows


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment-id", default="ASR-v01-001")
    parser.add_argument("--variants", type=Path, help="JSON list like DEFAULT_VARIANTS; models live in model_cache_root")
    parser.add_argument("--reviews", nargs="+", type=Path, default=sorted((ROOT / "results/asr").glob("v[0-9][0-9]_review.csv")))
    args = parser.parse_args()
    folder = ROOT / "results/asr_experiment" / args.experiment_id
    if folder.exists():
        parser.error(f"{folder} exists; choose a new experiment id")
    variants = json.loads(args.variants.read_text(encoding="utf-8")) if args.variants else DEFAULT_VARIANTS
    config = json.loads((ROOT / "config/environment.local.json").read_text(encoding="utf-8"))
    os.environ.setdefault("OMP_NUM_THREADS", str(config["cpu_threads"]))
    with (ROOT / "data/pilots/metadata.csv").open(encoding="utf-8-sig", newline="") as stream:
        videos = {row["video_id"]: ROOT / row["video_path"] for row in csv.DictReader(stream)}
    rows = reference_rows(args.reviews)
    folder.mkdir(parents=True)
    clips = {}
    for row in rows:
        clip = folder / "clips" / f"{row['review_id']}.wav"
        extract_clip(videos[row["video_id"]], float(row["start_seconds"]), float(row["end_seconds"]), clip)
        clips[row["review_id"]] = clip
    prompts = {video_id: build_prompt(video_id) for video_id in sorted({row["video_id"] for row in rows})}
    (folder / "prompts.json").write_text(json.dumps(prompts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if any(v.get("device") == "cuda" for v in variants):
        import glob
        import site
        for dll_dir in glob.glob(str(Path(site.getsitepackages()[-1]) / "nvidia" / "*" / "bin")):
            os.add_dll_directory(dll_dir)
            os.environ["PATH"] = dll_dir + os.pathsep + os.environ["PATH"]
    from faster_whisper import WhisperModel
    results, summary = [], []
    for variant in variants:
        device = variant.get("device", config["device"])
        compute_type = variant.get("compute_type", "int8" if device == "cpu" else "float16")
        model = WhisperModel(str(Path(config["model_cache_root"]) / variant["model"]), device=device,
                             compute_type=compute_type, cpu_threads=config["cpu_threads"])
        totals = {"word_errors": 0, "words": 0, "char_errors": 0, "chars": 0, "seconds": 0.0}
        for row in rows:
            options = {"language": "vi", "vad_filter": True, "beam_size": 5,
                       "initial_prompt": prompts[row["video_id"]] if variant["prompt"] else None,
                       **variant.get("options", {})}
            started = perf_counter()
            segments, _ = model.transcribe(str(clips[row["review_id"]]), **options)
            text = " ".join(segment.text.strip() for segment in segments)
            elapsed = perf_counter() - started
            score = score_pair(row["verified_text"], text)
            results.append({"variant": variant["name"], "review_id": row["review_id"], "video_id": row["video_id"],
                            "hypothesis": text, **score, "seconds": round(elapsed, 3)})
            for key in ("word_errors", "words", "char_errors", "chars"):
                totals[key] += score[key]
            totals["seconds"] += elapsed
        summary.append({"variant": variant["name"], "model": variant["model"], "prompt": variant["prompt"],
                        "device": device, "compute_type": compute_type,
                        "clips": len(rows), "wer": round(totals["word_errors"] / totals["words"], 4),
                        "cer": round(totals["char_errors"] / totals["chars"], 4), "inference_seconds": round(totals["seconds"], 2)})
        print(json.dumps(summary[-1], ensure_ascii=False), flush=True)
    (folder / "results.json").write_text(json.dumps({"summary": summary, "clips": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
