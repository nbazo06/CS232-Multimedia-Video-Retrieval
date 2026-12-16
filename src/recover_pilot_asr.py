"""Retry v03 unchanged after v04 finishes; preserve the failed run and raw retry."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    folder = ROOT / "results/pilot_expansion/PILOT4-001"
    active = ROOT / "processed/transcripts/v03.json"
    if active.exists() or (ROOT / "processed/transcripts/v03_retry.json").exists():
        raise FileExistsError("Preserve existing ASR outputs; recovery does not overwrite them")
    gate = ROOT / "processed/transcripts/v04.json"
    started_wait = time.monotonic()
    print("Waiting for v04 ASR to finish; retry will run alone", flush=True)
    while not gate.exists():
        if time.monotonic() - started_wait > 3600:
            raise TimeoutError("v04 did not finish; inspect its log")
        time.sleep(2)
    v04 = json.loads(gate.read_text(encoding="utf-8"))
    if v04["validation"]["status"] != "passed":
        raise ValueError("Inspect v04 validation before proceeding")
    log = folder / "asr_v03_retry_serial.log"
    if log.exists():
        raise FileExistsError("Recovery log already exists")
    command = [sys.executable, "-X", "utf8", str(ROOT / "src/transcribe.py"),
               "--video-id", "v03", "--output-stem", "v03_retry"]
    print("Retrying full v03 with the same model/options, without concurrent OCR/E5", flush=True)
    started = time.perf_counter()
    with log.open("w", encoding="utf-8") as stream:
        result = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
    report = {"event_date": "2026-12-07", "failed_run_log": "results/pilot_expansion/PILOT4-001/asr_v03.log",
        "reason": "RuntimeError: mkl_malloc: failed to allocate memory during concurrent processing",
        "change": "Retry full original audio with identical ASR settings after other heavy processing; new stem preserves previous audio/logs.",
        "command": command, "retry_returncode": result.returncode,
        "retry_wall_seconds": round(time.perf_counter() - started, 6),
        "completed_at_utc": datetime.now(timezone.utc).isoformat(), "active_output": None}
    if result.returncode == 0:
        raw = ROOT / "processed/transcripts/v03_retry.json"
        value = json.loads(raw.read_text(encoding="utf-8"))
        assert value["video_id"] == "v03" and value["validation"]["status"] == "passed"
        assert value["asr_config"]["options"]["initial_prompt"] is None
        assert value["asr_config"]["options"]["hotwords"] is None
        assert not active.exists()
        active.write_bytes(raw.read_bytes())
        report["active_output"] = active.relative_to(ROOT).as_posix()
        report["preserved_raw_retry"] = raw.relative_to(ROOT).as_posix()
    (folder / "asr_recovery.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2), flush=True)
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
