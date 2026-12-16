"""Tesseract backend with the same line/box output schema as the Paddle pilot."""
import os
import math
from pathlib import Path

import cv2
from PIL import Image

from video_common import ROOT, load_json


class TesseractBackend:
    def __init__(self):
        self.config = load_json(ROOT / "config/ocr_tesseract.json")
        env = load_json(ROOT / "config/environment.local.json")
        os.environ.setdefault("OMP_THREAD_LIMIT", str(self.config["cpu_threads"]))
        from tesserocr import PyTessBaseAPI, tesseract_version
        self.version = tesseract_version().splitlines()[0]
        self.api = PyTessBaseAPI(path=str(Path(env["model_cache_root"]) / "tessdata_best"),
            lang=self.config["languages"], oem=self.config["oem"], psm=self.config["page_segmentation_mode"])

    def recognize(self, frame, offset=(0, 0), min_confidence=0.5):
        from tesserocr import RIL
        self.api.SetPageSegMode(self.config["page_segmentation_mode"])
        self.api.SetImage(Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)))
        self.api.Recognize()
        iterator = self.api.GetIterator()
        lines = []
        if iterator is not None:
            while True:
                text = (iterator.GetUTF8Text(RIL.TEXTLINE) or "").strip()
                box = iterator.BoundingBox(RIL.TEXTLINE)
                if text and box:
                    x1, y1, x2, y2 = box
                    score = max(0.0, min(1.0, float(iterator.Confidence(RIL.TEXTLINE)) / 100))
                    lines.append({"text": text, "confidence": score,
                        "polygon": [[x1+offset[0],y1+offset[1]],[x2+offset[0],y1+offset[1]],
                                    [x2+offset[0],y2+offset[1]],[x1+offset[0],y2+offset[1]]],
                        "accepted": score >= min_confidence and any(c.isalnum() for c in text)})
                if not iterator.Next(RIL.TEXTLINE):
                    break
        self.api.Clear()
        return {"lines": lines, "text": "\n".join(row["text"] for row in lines if row["accepted"])}

    def close(self):
        self.api.End()

    def recognize_line(self, frame):
        from tesserocr import PSM
        self.api.SetPageSegMode(PSM.SINGLE_LINE)
        self.api.SetImage(Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)))
        text = (self.api.GetUTF8Text() or "").strip()
        score = max(0.0, min(1.0, self.api.MeanTextConf() / 100))
        self.api.Clear()
        return {"text": text, "confidence": score}


def has_vietnamese_specific_characters(text):
    # These characters distinguish common Vietnamese text from ASCII English labels.
    return any(0x1EA0 <= ord(c) <= 0x1EF9 or c in "đĐơƠưƯ" for c in text)


def refine_paddle_lines(frame, paddle_result, backend, min_confidence=0.5):
    height, width = frame.shape[:2]
    rows = []
    for original in paddle_result["lines"]:
        xs, ys = zip(*original["polygon"])
        x1, x2 = max(0, math.floor(min(xs))-5), min(width, math.ceil(max(xs))+5)
        y1, y2 = max(0, math.floor(min(ys))-5), min(height, math.ceil(max(ys))+5)
        crop = frame[y1:y2, x1:x2]
        if crop.shape[0] < 64:
            crop = cv2.resize(crop, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        crop = cv2.copyMakeBorder(crop, 8, 8, 8, 8, cv2.BORDER_CONSTANT, value=(255,255,255))
        candidate = backend.recognize_line(crop)
        # Avoid promoting an icon or a one-letter diagram fragment into a word.
        use_tesseract = (candidate["confidence"] >= min_confidence
                        and sum(c.isalpha() for c in candidate["text"]) >= 4
                        and has_vietnamese_specific_characters(candidate["text"]))
        text = candidate["text"] if use_tesseract else original["text"]
        score = candidate["confidence"] if use_tesseract else original["confidence"]
        rows.append({**original, "text": text, "confidence": score,
            "accepted": score >= min_confidence and any(c.isalnum() for c in text),
            "source_engine": "tesseract_vie_eng" if use_tesseract else "paddle_latin",
            "paddle_text": original["text"], "paddle_confidence": original["confidence"],
            "tesseract_text": candidate["text"], "tesseract_confidence": candidate["confidence"],
            "selection_rule": "Tesseract confidence >= threshold, >=4 letters and Vietnamese-specific character; otherwise retain Paddle. Heuristic, not a language classifier."})
    return {"lines": rows, "text": "\n".join(row["text"] for row in rows if row["accepted"])}
