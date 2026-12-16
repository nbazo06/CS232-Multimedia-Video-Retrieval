"""Run the existing pipeline for new pilot videos, retaining per-command logs."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
STAGES = {"asr": "transcribe.py", "frames": "extract_frames.py", "states": "detect_slides.py",
          "ocr": "run_ocr.py", "segments": "build_segments.py"}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, choices=STAGES)
    parser.add_argument("--video-ids", nargs="+", default=["v02", "v03", "v04"])
    args = parser.parse_args()
    if any(video_id not in ("v02", "v03", "v04") for video_id in args.video_ids):
        parser.error("This expansion runner only handles v02-v04; v01 remains unchanged")
    folder = ROOT / "results/pilot_expansion/PILOT4-001"
    folder.mkdir(parents=True, exist_ok=True)
    report = folder / f"jobs_{args.stage}.json"
    if report.exists():
        parser.error("Stage already recorded; inspect its logs before starting a new version")
    jobs = []
    for video_id in args.video_ids:
        log = folder / f"{args.stage}_{video_id}.log"
        if log.exists():
            parser.error(f"Log already exists: {log}; preserve previous execution")
        command = [sys.executable, "-X", "utf8", str(ROOT / "src" / STAGES[args.stage]), "--video-id", video_id]
        started = perf_counter()
        print(f"Starting {args.stage} {video_id}", flush=True)
        with log.open("w", encoding="utf-8") as stream:
            result = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        job = {"stage": args.stage, "video_id": video_id, "command": command,
               "completed_at_utc": datetime.now(timezone.utc).isoformat(),
               "elapsed_seconds": round(perf_counter() - started, 6), "returncode": result.returncode,
               "log": log.relative_to(ROOT).as_posix()}
        jobs.append(job)
        report.write_text(json.dumps({"jobs": jobs}, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(job), flush=True)
        if result.returncode:
            raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
