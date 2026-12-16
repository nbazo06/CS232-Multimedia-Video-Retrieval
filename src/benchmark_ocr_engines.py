"""Compare saved Paddle OCR and Tesseract vie+eng on the same ten video frames."""
import hashlib
import argparse
import html
import re
import sys
from time import perf_counter
import unicodedata

from video_common import ROOT, load_json, save_json, read_image
from tesseract_backend import TesseractBackend, refine_paddle_lines


def normalize(text):
    text = unicodedata.normalize("NFC", text).lower()
    return " ".join("".join(c if c.isalnum() else " " for c in text).split())


def main(force=False):
    sys.stdout.reconfigure(encoding="utf-8")
    folder = ROOT / "results/ocr/v01"
    frames = load_json(folder / "sample_frames.json")["frames"]
    baseline = {row["frame_id"]: row for row in load_json(folder / "sample_comparison.json")["samples"] if row["input_mode"] == "full"}
    config = load_json(ROOT / "config/ocr_tesseract.json")
    started = perf_counter()
    backend = TesseractBackend()
    results, hybrid_results = [], []
    for index, frame in enumerate(frames, 1):
        checkpoint = folder / "engine_comparison/tesseract" / f"{frame['frame_id']}.json"
        signature = hashlib.sha256(str(config).encode() + (ROOT / frame["image_path"]).read_bytes() + (ROOT / "src/tesseract_backend.py").read_bytes()).hexdigest()
        if checkpoint.exists() and not force and load_json(checkpoint).get("fingerprint") == signature:
            result = load_json(checkpoint)
        else:
            before = perf_counter()
            result = {**frame, **backend.recognize(read_image(ROOT / frame["image_path"])),
                      "engine": backend.version, "input_mode": "full", "fingerprint": signature,
                      "inference_seconds": round(perf_counter() - before, 3)}
            save_json(checkpoint, result)
        results.append(result)
        hybrid_path = folder / "engine_comparison/hybrid" / f"{frame['frame_id']}.json"
        hybrid_signature = hashlib.sha256((signature + baseline[frame["frame_id"]]["fingerprint"] + "line-refinement-v1").encode()).hexdigest()
        if hybrid_path.exists() and not force and load_json(hybrid_path).get("fingerprint") == hybrid_signature:
            hybrid = load_json(hybrid_path)
        else:
            before = perf_counter()
            hybrid = {**frame, **refine_paddle_lines(read_image(ROOT / frame["image_path"]), baseline[frame["frame_id"]], backend),
                      "fingerprint": hybrid_signature, "inference_seconds": round(perf_counter()-before, 3), "engine": "paddle_tesseract_hybrid"}
            save_json(hybrid_path, hybrid)
        hybrid_results.append(hybrid)
        print(f"Tesseract {index}/10 @ {frame['timestamp_seconds']:g}s: {len(result['lines'])} lines ({result['inference_seconds']:.2f}s)", flush=True)
    backend.close()
    checks = load_json(folder / "phrase_checks.json")
    details = []
    for check in checks["checks"]:
        sample = next(row for row in results if row["timestamp_seconds"] == check["seconds"])
        paddle = baseline[sample["frame_id"]]
        hybrid = next(row for row in hybrid_results if row["frame_id"] == sample["frame_id"])
        target = normalize(check["reference"])
        details.append({**check, "paddle_preserved": target in normalize(paddle["text"]),
                        "tesseract_preserved": target in normalize(sample["text"]), "hybrid_preserved": target in normalize(hybrid["text"])})
    summary = {language: {engine: sum(row[f"{engine}_preserved"] for row in details if row["language"] == language)
                          for engine in ("paddle", "tesseract", "hybrid")} for language in ("vi", "en")}
    report = {"config": config, "elapsed_seconds": round(perf_counter() - started, 3),
              "phrase_preservation_counts_out_of_10": summary, "phrase_checks": details,
              "note": checks["purpose"], "samples": results, "hybrid_samples": hybrid_results}
    save_json(folder / "engine_comparison/benchmark.json", report)
    cards = []
    for sample in results:
        old = baseline[sample["frame_id"]]
        hybrid = next(row for row in hybrid_results if row["frame_id"] == sample["frame_id"])
        image = "../../../../" + sample["image_path"]
        cards.append(f'<section><h2>{sample["timestamp_seconds"]:g}s</h2><img loading="lazy" src="{image}"><div class="pair"><div><h3>Paddle Latin</h3><pre>{html.escape(old["text"])}</pre></div><div><h3>Tesseract vie+eng toàn ảnh</h3><pre>{html.escape(sample["text"])}</pre></div><div><h3>Paddle + Tesseract theo dòng</h3><pre>{html.escape(hybrid["text"])}</pre></div></div></section>')
    page = '''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>So sánh OCR tiếng Việt</title>
<style>body{font:16px/1.6 system-ui;max-width:1600px;margin:30px auto;padding:0 20px;background:#f5f7fa;color:#182333}section{background:white;padding:20px;border:1px solid #d4dce7;border-radius:10px;margin:20px 0}.pair{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}img{width:100%;max-width:960px}pre{white-space:pre-wrap;font:16px/1.6 system-ui}@media(max-width:800px){.pair{grid-template-columns:1fr}}</style>
<h1>Cùng ảnh video: Paddle Latin và Tesseract vie+eng</h1><p>So sánh trên 10 ảnh development. Chữ lấy trực tiếp từ ảnh; không thêm dấu bằng tay hay lấy từ PDF. Các phép thử cụm từ không phải độ chính xác toàn slide.</p>'''+"".join(cards)+"</html>"
    (folder / "engine_comparison/review.html").write_text(page, encoding="utf-8")
    print(summary, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true")
    main(parser.parse_args().force)
