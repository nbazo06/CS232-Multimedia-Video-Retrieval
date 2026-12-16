"""Finish expansion after serial ASR recovery, then switch app to verified indexes."""
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    folder = ROOT / "results/pilot_expansion/PILOT4-001"
    gate = folder / "asr_recovery.json"
    print("Waiting for the v03 serial ASR recovery", flush=True)
    started = time.monotonic()
    while not gate.exists():
        if time.monotonic() - started > 5400:
            raise TimeoutError("Inspect ASR logs before continuing")
        time.sleep(2)
    recovery = json.loads(gate.read_text(encoding="utf-8"))
    if recovery["retry_returncode"] != 0 or not recovery["active_output"]:
        raise ValueError("ASR recovery failed; no incomplete transcript is adopted")
    steps = []
    for video_id in ("v03", "v04"):
        for script in ("review_transcript.py", "build_segments.py", "review_segments.py"):
            steps.append((f"{Path(script).stem}_{video_id}", [f"src/{script}", "--video-id", video_id]))
    steps += [
        ("tfidf_build", ["src/tfidf_retriever.py", "build", "--video-ids", "v01", "v02", "v03", "v04", "--index-dir", "index/tfidf/TFIDF-pilot4-001"]),
        ("e5_build", ["src/semantic_retriever.py", "build", "--video-ids", "v01", "v02", "v03", "v04", "--index-dir", "index/embeddings/E5-pilot4-001"]),
        ("retrieval_check", ["src/check_pilot4.py"])
    ]
    jobs = []
    report = folder / "jobs_finish.json"
    if report.exists():
        raise FileExistsError("Finish stage already recorded; inspect existing outputs")
    for name, arguments in steps:
        log = folder / f"{name}.log"
        if log.exists():
            raise FileExistsError(log)
        print("Starting " + name, flush=True)
        started = time.perf_counter()
        with log.open("w", encoding="utf-8") as stream:
            result = subprocess.run([sys.executable, "-X", "utf8", *arguments], cwd=ROOT,
                                    stdout=stream, stderr=subprocess.STDOUT)
        jobs.append({"step": name, "arguments": arguments, "returncode": result.returncode,
                     "elapsed_seconds": round(time.perf_counter() - started, 6),
                     "log": log.relative_to(ROOT).as_posix()})
        report.write_text(json.dumps({"jobs": jobs}, indent=2) + "\n", encoding="utf-8")
        if result.returncode:
            print(log.read_text(encoding="utf-8")[-3000:], flush=True)
            raise SystemExit(result.returncode)
    active = ROOT / "config/app_pilot.json"
    baseline = ROOT / "config/app_pilot_v01_baseline.json"
    if active.read_bytes() != baseline.read_bytes():
        raise ValueError("App config changed during processing; inspect before updating")
    value = json.loads(active.read_text(encoding="utf-8"))
    value["indexes"] = {"tfidf": "index/tfidf/TFIDF-pilot4-001", "e5": "index/embeddings/E5-pilot4-001"}
    active.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Both verified indexes are ready; app config now selects all four videos", flush=True)


if __name__ == "__main__":
    main()
