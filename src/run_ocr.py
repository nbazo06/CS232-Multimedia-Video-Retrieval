"""Compare full-frame/crop OCR on ten samples, or OCR every detected slide state."""
import argparse
import hashlib
import subprocess
import sys
from time import perf_counter

from video_common import (ROOT, load_json, save_json, read_image, save_image,
                          crop_frame, create_ocr_model, recognize)


def input_image(frame, mode, config):
    return crop_frame(frame, config["crop_normalized"]) if mode == "crop" else (frame, (0, 0))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video-id", default="v01")
    parser.add_argument("--mode", choices=("sample", "all"), default="all")
    parser.add_argument("--engine", choices=("paddle", "paddle_tesseract_hybrid"), help="Override the engine in the video config")
    parser.add_argument("--force", action="store_true", help="Re-run OCR even if a matching checkpoint exists")
    args = parser.parse_args()
    config = load_json(ROOT / f"config/ocr_{args.video_id}.json")
    env = load_json(ROOT / "config/environment.local.json")
    engine = args.engine or config.get("engine", "paddle")
    hybrid = engine == "paddle_tesseract_hybrid"
    folder = ROOT / f"results/ocr/{args.video_id}"
    folder.mkdir(parents=True, exist_ok=True)
    if hybrid and args.mode == "all" and (ROOT / f"processed/ocr/{args.video_id}_paddle.json").exists():
        subprocess.run([sys.executable, str(ROOT / "src/refine_ocr_vietnamese.py"), "--video-id", args.video_id] + (["--force"] if args.force else []), check=True)
        return
    if hybrid and args.mode == "sample" and (folder / "sample_comparison.json").exists():
        if args.video_id != "v01":
            raise ValueError("The current engine benchmark uses the v01 development samples")
        subprocess.run([sys.executable, str(ROOT / "src/benchmark_ocr_engines.py")] + (["--force"] if args.force else []), check=True)
        return
    config = {**config, "engine": "paddle"}
    cache_folder = ROOT / f"processed/ocr/{args.video_id}/states"
    cache_folder.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    model = None
    load_seconds = 0.0

    def infer(frame, mode):
        nonlocal model, load_seconds
        if model is None:
            before = perf_counter()
            model = create_ocr_model(config)
            load_seconds = perf_counter() - before
        image, offset = input_image(frame, mode, config)
        before = perf_counter()
        result = recognize(model, image, offset, config["min_confidence"])
        result["inference_seconds"] = round(perf_counter() - before, 3)
        result["input_mode"] = mode
        result["input_dimensions"] = [image.shape[1], image.shape[0]]
        return result

    if args.mode == "sample":
        samples = load_json(folder / "sample_frames.json")["frames"]
        results = []
        for index, row in enumerate(samples, 1):
            frame = read_image(ROOT / row["image_path"])
            for mode in ("full", "crop"):
                cache = folder / "sample_results" / f"{row['frame_id']}_{mode}.json"
                signature = hashlib.sha256((str(config) + str(env) + mode).encode() + (ROOT / row["image_path"]).read_bytes()).hexdigest()
                if cache.exists() and not args.force and load_json(cache).get("fingerprint") == signature:
                    result = load_json(cache)
                else:
                    image_path = row["image_path"]
                    if mode == "crop":
                        path = folder / "sample_inputs" / f"{row['frame_id']}_crop.jpg"
                        save_image(path, input_image(frame, mode, config)[0])
                        image_path = path.relative_to(ROOT).as_posix()
                    result = {**row, **infer(frame, mode), "input_image_path": image_path, "fingerprint": signature}
                    save_json(cache, result)
                results.append(result)
                print(f"Sample {index}/{len(samples)} {mode}: {len(result['lines'])} lines, {result['inference_seconds']:.1f}s", flush=True)
        save_json(folder / "sample_comparison.json", {"video_id": args.video_id, "config": config,
            "model_load_seconds": round(load_seconds, 3), "elapsed_seconds": round(perf_counter() - started, 3),
            "note": "Line counts/confidences are diagnostics, not OCR accuracy. Compare images and text to select input mode.", "samples": results})
        if hybrid:
            if args.video_id != "v01":
                raise ValueError("The current engine benchmark uses the v01 development samples")
            subprocess.run([sys.executable, str(ROOT / "src/benchmark_ocr_engines.py")] + (["--force"] if args.force else []), check=True)
        return

    states_report = load_json(ROOT / f"processed/frames/{args.video_id}/slide_states.json")
    states = states_report["states"]
    results, reused = [], 0
    nonlecture = set(config.get("nonlecture_state_ids", []))
    for index, state in enumerate(states, 1):
        source_path = ROOT / state["image_path"]
        signature = hashlib.sha256((str(config) + str(env) + str(state)).encode() + source_path.read_bytes()).hexdigest()
        checkpoint = cache_folder / f"{state['state_id']}.json"
        if checkpoint.exists() and not args.force and load_json(checkpoint).get("fingerprint") == signature:
            row = load_json(checkpoint)
            reused += 1
        else:
            frame = read_image(source_path)
            result = infer(frame, config["selected_input"])
            input_path = state["image_path"]
            if config["selected_input"] == "crop":
                path = ROOT / f"processed/ocr/{args.video_id}/images/{state['state_id']}.jpg"
                save_image(path, input_image(frame, "crop", config)[0])
                input_path = path.relative_to(ROOT).as_posix()
            row = {**state, **result, "input_image_path": input_path, "fingerprint": signature,
                   "content_type": "non_lecture" if state["state_id"] in nonlecture else "slide",
                   "original_frame_dimensions": [states_report["config"].get("frame_width", frame.shape[1]), frame.shape[0]]}
            save_json(checkpoint, row)
        results.append(row)
        print(f"OCR {index}/{len(states)} {state['start']:.1f}-{state['end']:.1f}s: {len(row['lines'])} lines" + (" [cached]" if checkpoint.exists() and reused and row.get("fingerprint") == signature and model is None else ""), flush=True)
    save_json(ROOT / f"processed/ocr/{args.video_id}.json", {
        "schema_version": 1, "engine": "paddle", "video_id": args.video_id, "duration_seconds": states_report["duration_seconds"],
        "source": "video_frames", "source_slide_states": f"processed/frames/{args.video_id}/slide_states.json",
        "ocr_config": config, "environment": env,
        "model_load_seconds": round(load_seconds, 3), "elapsed_seconds": round(perf_counter() - started, 3),
        "reused_checkpoints": reused, "total_recorded_inference_seconds": round(sum(row["inference_seconds"] for row in results), 3),
        "coordinate_system": "OCR polygons use original full-frame pixel coordinates, including crop offset",
        "note": "Each row is one chronological visual state, including separate revisits. Non-lecture states should be excluded when building retrieval segments.",
        "slides": results})
    print(f"Saved processed/ocr/{args.video_id}.json: {len(results)} states; {reused} checkpoints reused.", flush=True)
    if hybrid:
        subprocess.run([sys.executable, str(ROOT / "src/refine_ocr_vietnamese.py"), "--video-id", args.video_id] + (["--force"] if args.force else []), check=True)


if __name__ == "__main__":
    main()
