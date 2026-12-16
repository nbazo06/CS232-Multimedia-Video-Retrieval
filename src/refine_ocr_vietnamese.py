"""Refine saved Paddle text lines with real Vietnamese OCR; retain raw candidates."""
import argparse
from collections import Counter
import hashlib
from importlib.metadata import version
import shutil
import sys
from time import perf_counter

from video_common import ROOT, load_json, save_json, read_image
from tesseract_backend import TesseractBackend, refine_paddle_lines


def refine_video(video_id="v01", force=False):
    folder = ROOT / f"results/ocr/{video_id}"
    output = ROOT / f"processed/ocr/{video_id}.json"
    baseline_path = ROOT / f"processed/ocr/{video_id}_paddle.json"
    if not baseline_path.exists():
        original = load_json(output)
        if original.get("engine", "paddle") != "paddle":
            raise ValueError("A saved Paddle baseline is required before refinement")
        shutil.copy2(output, baseline_path)
    baseline = load_json(baseline_path)
    states = load_json(ROOT / f"processed/frames/{video_id}/slide_states.json")["states"]
    identity = lambda row: (row["state_id"], row["start"], row["end"], row["image_path"])
    if [identity(row) for row in states] != [identity(row) for row in baseline["slides"]]:
        raise ValueError("Paddle baseline belongs to different slide states; regenerate/archive the baseline before refinement")
    for filename in ("review.html", "validation.json", "visual_review.json"):
        source = folder / filename
        target = folder / (source.stem + "_paddle" + source.suffix)
        if source.exists() and not target.exists():
            shutil.copy2(source, target)
    config = load_json(ROOT / f"config/ocr_{video_id}.json")
    tesseract_config = load_json(ROOT / "config/ocr_tesseract.json")
    model_manifest = load_json(ROOT / "results/ocr/tesseract_models.json")
    code_hash = hashlib.sha256((ROOT / "src/tesseract_backend.py").read_bytes()).hexdigest()
    started = perf_counter()
    backend = None
    load_seconds = 0.0
    results, reused = [], 0
    for i, state in enumerate(baseline["slides"], 1):
        signature = hashlib.sha256((str(state)+str(config)+str(model_manifest)+code_hash).encode() + (ROOT / state["image_path"]).read_bytes()).hexdigest()
        path = ROOT / f"processed/ocr/{video_id}/hybrid_states/{state['state_id']}.json"
        if path.exists() and not force and load_json(path).get("fingerprint") == signature:
            row = load_json(path)
            reused += 1
        else:
            if backend is None:
                before = perf_counter()
                backend = TesseractBackend()
                load_seconds = perf_counter()-before
            before = perf_counter()
            recognized = refine_paddle_lines(read_image(ROOT / state["image_path"]), state, backend, config["min_confidence"])
            refinement_time = round(perf_counter()-before, 3)
            row = {**state, **recognized, "fingerprint": signature, "engine": "paddle_tesseract_hybrid",
                   "paddle_inference_seconds": state["inference_seconds"],
                   "refinement_inference_seconds": refinement_time,
                   "inference_seconds": round(state["inference_seconds"]+refinement_time, 3)}
            save_json(path, row)
        results.append(row)
        print(f"Refined {i}/{len(baseline['slides'])} {state['state_id']}" + (" [cached]" if backend is None else ""), flush=True)
    if backend:
        backend.close()
    refinement_seconds = round(sum(row["refinement_inference_seconds"] for row in results), 3)
    selections = Counter(line["source_engine"] for row in results for line in row["lines"])
    result = {**baseline, "engine": "paddle_tesseract_hybrid", "ocr_config": config,
        "source_paddle_baseline": baseline_path.relative_to(ROOT).as_posix(), "refinement_config": tesseract_config,
        "refinement_versions": {"tesserocr": version("tesserocr")}, "source_selection_counts": dict(selections),
        "refinement_model_manifest": "results/ocr/tesseract_models.json", "model_load_seconds": round(load_seconds, 3),
        "elapsed_seconds": round(perf_counter()-started, 3), "reused_checkpoints": reused,
        "paddle_recorded_inference_seconds": baseline["total_recorded_inference_seconds"],
        "refinement_recorded_inference_seconds": refinement_seconds,
        "total_recorded_inference_seconds": round(baseline["total_recorded_inference_seconds"]+refinement_seconds, 3),
        "note": "Paddle boxes retained. Vietnamese line candidates recognized by Tesseract vie+eng. Script-based selection is heuristic; both raw texts/confidences are kept. No PDF text or manual accent restoration.",
        "slides": results}
    save_json(output, result)
    save_json(folder / "refinement_summary.json", {k: result[k] for k in ("engine", "source_paddle_baseline", "source_selection_counts",
        "paddle_recorded_inference_seconds", "refinement_recorded_inference_seconds", "elapsed_seconds", "reused_checkpoints")})
    print(f"Saved {output.relative_to(ROOT)}; selections: {dict(selections)}", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video-id", default="v01")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    refine_video(args.video_id, args.force)
