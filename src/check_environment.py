"""Run the stage-2 smoke checks, isolating ASR/OCR/E5 in separate processes.

Run from the project root:
    .\.venv\Scripts\python.exe src/check_environment.py
Model paths and the device are configured in config/environment.local.json.
These samples verify the environment, not retrieval quality or full-video ASR.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from time import perf_counter
import traceback


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "results" / "environment_check"
COMPONENTS = ("base", "asr", "ocr", "embedding")


def save_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def configure() -> dict:
    config = json.loads((ROOT / "config/environment.local.json").read_text(encoding="utf-8"))
    cache = Path(config["model_cache_root"])
    cache.mkdir(parents=True, exist_ok=True)
    config["asr_model_path"] = str(cache / "whisper-small")
    config["embedding_model_path"] = str(cache / "e5-small")
    os.environ.setdefault("HF_HOME", str(cache / "huggingface"))
    os.environ.setdefault("PADDLE_PDX_CACHE_HOME", str(cache / "paddlex"))
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    os.environ.setdefault("OMP_NUM_THREADS", str(config["cpu_threads"]))
    os.environ.setdefault("MKL_NUM_THREADS", str(config["cpu_threads"]))
    return config


def run_command(command: list[str]) -> str:
    return subprocess.check_output(command, cwd=ROOT, text=True, encoding="utf-8", errors="replace").strip()


def check_base(config: dict) -> dict:
    import cv2
    from PIL import Image
    import sklearn
    import streamlit

    for executable in ("ffmpeg", "ffprobe"):
        if not shutil.which(executable):
            raise RuntimeError(f"Missing executable on PATH: {executable}")
    gpu = None
    if shutil.which("nvidia-smi"):
        gpu = run_command(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"])
    packages = [
        "torch", "faster-whisper", "sentence-transformers", "transformers",
        "scikit-learn", "streamlit", "opencv-contrib-python", "pillow",
        "paddlepaddle", "paddleocr", "numpy",
    ]
    return {
        "python": sys.version,
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "cpu": platform.processor(),
        "logical_cpu_count": os.cpu_count(),
        "gpu_inventory": gpu,
        "configured_device": config["device"],
        "pip_check": run_command([sys.executable, "-m", "pip", "check"]),
        "model_cache_root": config["model_cache_root"],
        "free_disk_gb": {drive: round(shutil.disk_usage(drive).free / 1024**3, 2) for drive in ("C:/", "D:/") if Path(drive).exists()},
        "ffmpeg": run_command(["ffmpeg", "-version"]).splitlines()[0],
        "ffprobe": run_command(["ffprobe", "-version"]).splitlines()[0],
        "versions": {name: version(name) for name in packages},
    }


def check_asr(config: dict) -> dict:
    from faster_whisper import WhisperModel

    audio = OUTPUT / "asr_sample.wav"
    offset, duration = 60.0, 15.0
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(ROOT / "data/pilots/videos/v01.mp4"),
        "-ss", str(offset), "-t", str(duration), "-vn", "-ac", "1", "-ar", "16000", str(audio),
    ], check=True)
    started = perf_counter()
    model = WhisperModel(
        config["asr_model_path"], device=config["device"], compute_type="int8",
        cpu_threads=config["cpu_threads"],
        download_root=str(Path(config["model_cache_root"]) / "whisper"),
    )
    load_seconds = perf_counter() - started
    started = perf_counter()
    segments, info = model.transcribe(str(audio), language="vi", vad_filter=True, word_timestamps=True)
    rows = [{
        "start": round(segment.start + offset, 3),
        "end": round(segment.end + offset, 3),
        "text": segment.text.strip(),
        "words": [{"start": round(w.start + offset, 3), "end": round(w.end + offset, 3), "word": w.word} for w in (segment.words or [])],
    } for segment in segments]
    inference_seconds = perf_counter() - started
    if not rows or not any(row["text"] for row in rows):
        raise RuntimeError("ASR did not return speech for the sample")
    return {
        "model": config["asr_model"], "device": config["device"], "compute_type": "int8",
        "video_id": "v01", "sample_offset_seconds": offset, "sample_duration_seconds": duration,
        "model_load_seconds": round(load_seconds, 3), "inference_seconds": round(inference_seconds, 3),
        "language": info.language, "segments": rows,
    }


def check_ocr(config: dict) -> dict:
    # Windows: load Torch's DLLs before Paddle; PaddleX imports Torch via ModelScope.
    import torch
    import paddle
    from paddleocr import PaddleOCR

    image = OUTPUT / "slide_sample.png"
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", "240",
        "-i", str(ROOT / "data/pilots/videos/v01.mp4"), "-frames:v", "1", str(image),
    ], check=True)
    started = perf_counter()
    model = PaddleOCR(
        device=config["device"],
        text_detection_model_name=config["ocr_detection_model"],
        text_recognition_model_name=config["ocr_recognition_model"],
        use_doc_orientation_classify=False, use_doc_unwarping=False,
        use_textline_orientation=False, enable_mkldnn=False,
        cpu_threads=config["cpu_threads"],
    )
    load_seconds = perf_counter() - started
    started = perf_counter()
    predictions = list(model.predict(str(image)))
    inference_seconds = perf_counter() - started
    rows = []
    for prediction in predictions:
        prediction.save_to_json(str(OUTPUT / "ocr_raw"))
        rows.extend({"text": text, "confidence": float(score)} for text, score in zip(prediction["rec_texts"], prediction["rec_scores"]))
    if len(rows) < 3:
        raise RuntimeError(f"Only {len(rows)} OCR lines found in the slide sample")
    return {
        "paddle_version": paddle.__version__, "device": config["device"],
        "detection_model": config["ocr_detection_model"], "recognition_model": config["ocr_recognition_model"],
        "video_id": "v01", "frame_time_seconds": 240, "image_path": image.relative_to(ROOT).as_posix(),
        "model_load_seconds": round(load_seconds, 3), "inference_seconds": round(inference_seconds, 3),
        "lines": rows,
    }


def check_embedding(config: dict) -> dict:
    import numpy as np
    import torch
    from sentence_transformers import SentenceTransformer

    torch.set_num_threads(config["cpu_threads"])
    started = perf_counter()
    model = SentenceTransformer(
        config["embedding_model_path"], device=config["device"],
        cache_folder=str(Path(config["model_cache_root"]) / "e5"),
    )
    load_seconds = perf_counter() - started
    texts = [
        "query: Bộ lọc Gaussian có tác dụng gì?",
        "passage: Bộ lọc Gaussian làm mượt ảnh và giảm nhiễu, nhưng có thể làm mất chi tiết.",
        "passage: Hồi quy tuyến tính dự đoán giá trị số từ các đặc trưng đầu vào.",
    ]
    started = perf_counter()
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    scores = vectors[1:] @ vectors[0]
    inference_seconds = perf_counter() - started
    if vectors.shape != (3, 384) or not np.isfinite(vectors).all() or int(np.argmax(scores)) != 0:
        raise RuntimeError("Embedding shape/finite-values/basic-ranking check failed")
    return {
        "model": config["embedding_model"], "device": config["device"], "torch_version": torch.__version__,
        "model_load_seconds": round(load_seconds, 3), "inference_seconds": round(inference_seconds, 3),
        "texts": texts, "embedding_shape": list(vectors.shape), "similarity_scores": scores.tolist(),
        "note": "Basic runtime check only; this is not an evaluation of retrieval quality.",
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--component", choices=("all",) + COMPONENTS, default="all")
    args = parser.parse_args()
    config = configure()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    if args.component == "all":
        summary = {"checked_at": datetime.now(timezone(timedelta(hours=7))).isoformat(), "components": {}}
        for component in COMPONENTS:
            print(f"Checking {component}...", flush=True)
            process = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--component", component], cwd=ROOT)
            report_path = OUTPUT / f"{component}.json"
            report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else {"status": "failed", "error": "No report generated"}
            if process.returncode != 0:
                report["status"] = "failed"
            summary["components"][component] = report
        summary["status"] = "passed" if all(x["status"] == "passed" for x in summary["components"].values()) else "failed"
        save_json(OUTPUT / "summary.json", summary)
        print(f"Overall status: {summary['status']}", flush=True)
        return 0 if summary["status"] == "passed" else 1
    started = perf_counter()
    try:
        report = globals()[f"check_{args.component}"](config)
        report.update(status="passed", total_seconds=round(perf_counter() - started, 3))
        save_json(OUTPUT / f"{args.component}.json", report)
        print(f"{args.component}: passed ({report['total_seconds']} seconds)", flush=True)
        return 0
    except Exception as error:
        save_json(OUTPUT / f"{args.component}.json", {"status": "failed", "error": str(error), "traceback": traceback.format_exc()})
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
