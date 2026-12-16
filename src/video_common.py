"""Shared I/O for frame/slide/OCR processing. All times use original video PTS."""
import csv
import json
import os
from pathlib import Path
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from transcribe import ROOT, save_json


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def video_metadata(video_id):
    with (ROOT / "data/pilots/metadata.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["video_id"] == video_id]
    if len(rows) != 1:
        raise ValueError("Expected one video ID in metadata.csv")
    row = rows[0]
    video = (ROOT / row["video_path"]).resolve()
    probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,width,height,start_time", "-of", "json", str(video)], encoding="utf-8"))
    stream = next(s for s in probe["streams"] if s["codec_type"] == "video")
    if abs(float(stream.get("start_time", 0))) > 0.001:
        raise ValueError("Nonzero video stream start requires explicit timeline alignment")
    return row, video, float(probe["format"]["duration"]), stream


def read_image(path):
    frame = cv2.imdecode(np.frombuffer(Path(path).read_bytes(), np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        raise ValueError(f"Cannot read image: {path}")
    return frame


def save_image(path, frame, quality=88):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, encoded = cv2.imencode(path.suffix, frame, [cv2.IMWRITE_JPEG_QUALITY, quality] if path.suffix.lower() in (".jpg", ".jpeg") else [])
    if not ok:
        raise ValueError("Image encoding failed")
    path.write_bytes(encoded.tobytes())


def crop_frame(frame, bounds):
    height, width = frame.shape[:2]
    x1, y1, x2, y2 = [round(value * size) for value, size in zip(bounds, (width, height, width, height))]
    if not (0 <= x1 < x2 <= width and 0 <= y1 < y2 <= height):
        raise ValueError("Invalid normalized crop")
    return frame[y1:y2, x1:x2], (x1, y1)


def contact_sheet(items, path, columns=3, cell_width=480):
    cell_height = round(cell_width * 9 / 16) + 44
    sheet = Image.new("RGB", (columns * cell_width, ((len(items) + columns - 1) // columns) * cell_height), "#e8edf3")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 16)
    for index, (image_path, label) in enumerate(items):
        image = Image.open(image_path).convert("RGB")
        image.thumbnail((cell_width, cell_height - 44))
        x, y = (index % columns) * cell_width, (index // columns) * cell_height
        sheet.paste(image, (x, y))
        draw.text((x + 8, y + cell_height - 40), label, font=font, fill="#182333")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)


def create_ocr_model(ocr_config):
    env = load_json(ROOT / "config/environment.local.json")
    cache = Path(env["model_cache_root"])
    os.environ.setdefault("PADDLE_PDX_CACHE_HOME", str(cache / "paddlex"))
    os.environ.setdefault("OMP_NUM_THREADS", str(env["cpu_threads"]))
    os.environ.setdefault("MKL_NUM_THREADS", str(env["cpu_threads"]))
    # PaddleX imports ModelScope/Torch; Windows requires Torch's DLLs loaded first.
    import torch
    import paddle
    from paddleocr import PaddleOCR
    return PaddleOCR(
        device=env["device"],
        text_detection_model_name=env["ocr_detection_model"],
        text_recognition_model_name=env["ocr_recognition_model"],
        text_detection_model_dir=str(cache / "paddlex/official_models" / env["ocr_detection_model"]),
        text_recognition_model_dir=str(cache / "paddlex/official_models" / env["ocr_recognition_model"]),
        use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False,
        enable_mkldnn=False, cpu_threads=env["cpu_threads"], text_recognition_batch_size=8,
        text_det_limit_side_len=ocr_config["detection_max_side"], text_det_limit_type="max",
    )


def recognize(model, frame, offset=(0, 0), min_confidence=0.5):
    prediction = list(model.predict(frame))[0]
    polygons = prediction["rec_polys"]
    lines = []
    for text, score, polygon in zip(prediction["rec_texts"], prediction["rec_scores"], polygons):
        text, score = str(text), float(score)
        points = [[round(float(x) + offset[0], 2), round(float(y) + offset[1], 2)] for x, y in polygon]
        lines.append({"text": text, "confidence": score, "polygon": points,
                      "accepted": score >= min_confidence and any(c.isalnum() for c in text)})
    return {"lines": lines, "text": "\n".join(row["text"] for row in lines if row["accepted"])}
