"""Step 10: add new lectures (v05+) to metadata, run the unchanged pipeline, build new index versions.

Put each video at data/pilots/videos/<id>.mp4 and its slides at data/pilots/pdfs/<id>.pdf first.
Existing videos, corpora and indexes are never rewritten; logs go to results/expansion/<run-id>/.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
STAGES = ("transcribe", "extract_frames", "detect_slides", "run_ocr", "build_segments")
COLUMNS = ["video_id", "title", "video_path", "pdf_path", "duration_seconds"]


def probe_duration(path: Path) -> float:
    output = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                      "-of", "json", str(path)], text=True)
    return round(float(json.loads(output)["format"]["duration"]), 3)


def add_metadata(candidates: list[dict], metadata_path: Path) -> list[str]:
    """Append rows for new IDs whose files exist. Returns the IDs that were added."""
    with metadata_path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    known, added = {row["video_id"] for row in rows}, []
    for item in candidates:
        video_id = item["video_id"]
        if video_id in known:
            continue
        video, pdf = f"data/pilots/videos/{video_id}.mp4", f"data/pilots/pdfs/{video_id}.pdf"
        if not (ROOT / video).is_file() or not (ROOT / pdf).is_file():
            print(f"Skip {video_id}: missing {video} or {pdf}", flush=True)
            continue
        rows.append({"video_id": video_id, "title": item.get("title") or f"Tự học Machine Learning | {item['lecture']} | Thân Quang Khoát",
                     "video_path": video, "pdf_path": pdf, "duration_seconds": f"{probe_duration(ROOT / video):.3f}"})
        added.append(video_id)
    if added:
        with metadata_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=COLUMNS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    return added


def run(step: str, arguments: list[str], folder: Path, jobs: list[dict]) -> None:
    log = folder / f"{step}.log"
    if log.exists():
        raise FileExistsError(f"{log} exists; use a new run-id")
    print(f"Starting {step}", flush=True)
    started = perf_counter()
    with log.open("w", encoding="utf-8") as stream:
        result = subprocess.run([sys.executable, "-X", "utf8", *arguments], cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
    jobs.append({"step": step, "arguments": arguments, "returncode": result.returncode,
                 "elapsed_seconds": round(perf_counter() - started, 3), "log": log.relative_to(ROOT).as_posix(),
                 "finished_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    (folder / "jobs.json").write_text(json.dumps({"jobs": jobs}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if result.returncode:
        print(log.read_text(encoding="utf-8")[-3000:], flush=True)
        raise SystemExit(result.returncode)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True, help="e.g. PILOT8-001")
    parser.add_argument("--candidates", type=Path, default=ROOT / "data/expansion/candidates.json")
    parser.add_argument("--video-ids", nargs="+", help="Default: every candidate whose files are present")
    parser.add_argument("--index-videos", nargs="+", help="Videos for the new indexes; default: all in metadata")
    parser.add_argument("--skip-pipeline", action="store_true", help="Only rebuild indexes from existing segments")
    args = parser.parse_args()
    folder = ROOT / "results/expansion" / args.run_id
    if folder.exists():
        parser.error(f"{folder} exists; choose a new run-id")
    candidates = json.loads(args.candidates.read_text(encoding="utf-8"))["candidates"]
    if args.video_ids:
        candidates = [item for item in candidates if item["video_id"] in args.video_ids]
    metadata_path = ROOT / "data/pilots/metadata.csv"
    folder.mkdir(parents=True)
    added = add_metadata(candidates, metadata_path)
    print(f"Added to metadata: {added or 'none'}", flush=True)
    new_ids = args.video_ids or added
    jobs = []
    if not args.skip_pipeline:
        for video_id in new_ids:
            if (ROOT / f"processed/segments/{video_id}.json").exists():
                print(f"{video_id} already has segments; pipeline skipped", flush=True)
                continue
            for stage in STAGES:
                run(f"{stage}_{video_id}", [f"src/{stage}.py", "--video-id", video_id], folder, jobs)
    with metadata_path.open(encoding="utf-8-sig", newline="") as stream:
        all_ids = [row["video_id"] for row in csv.DictReader(stream)]
    index_ids = args.index_videos or all_ids
    tag = args.run_id.replace("PILOT", "pilot")
    run("tfidf_build", ["src/tfidf_retriever.py", "build", "--video-ids", *index_ids, "--index-dir", f"index/tfidf/TFIDF-{tag}"], folder, jobs)
    run("e5_build", ["src/semantic_retriever.py", "build", "--video-ids", *index_ids, "--index-dir", f"index/embeddings/E5-{tag}"], folder, jobs)
    print(f"Done. To use them in the demo, set config/app_pilot.json indexes to "
          f"index/tfidf/TFIDF-{tag} and index/embeddings/E5-{tag}.", flush=True)


if __name__ == "__main__":
    main()
