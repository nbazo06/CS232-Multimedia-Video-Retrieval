"""Group consecutive visually stable frames, keeping later revisits separate."""
import argparse
from time import perf_counter
import sys

import cv2
import numpy as np

from video_common import ROOT, load_json, save_json, read_image, crop_frame, contact_sheet


def feature(frame, config, timestamp=None):
    for region in config.get("comparison_ignore_regions", []):
        if timestamp is not None and region["start_seconds"] <= timestamp < region["end_seconds"]:
            frame = frame.copy()
            height, width = frame.shape[:2]
            x1, y1, x2, y2 = [round(value * size) for value, size in zip(region["rect_normalized"], (width, height, width, height))]
            frame[y1:y2, x1:x2] = 255
    crop, _ = crop_frame(frame, config["crop_normalized"])
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    width = config["comparison_width"]
    small = cv2.resize(gray, (width, round(gray.shape[0] * width / gray.shape[1])))
    return cv2.GaussianBlur(small, (3, 3), 0)


def distance(a, b, config):
    return float(np.mean(cv2.absdiff(a, b) > config["pixel_difference_threshold"]))


def group_states(features, config):
    starts, events = [0], []
    anchor, candidate, count = features[0], None, 0
    for index in range(1, len(features)):
        current = features[index]
        if distance(current, anchor, config) <= config["changed_fraction_threshold"]:
            candidate, count = None, 0
            continue
        if candidate is None or distance(current, features[candidate], config) > config["changed_fraction_threshold"]:
            candidate, count = index, 1
        else:
            count += 1
        if count >= config["stable_frames_required"]:
            starts.append(candidate)
            events.append({"start_index": candidate, "confirmed_at_index": index,
                           "changed_fraction": round(distance(anchor, features[candidate], config), 6)})
            anchor, candidate, count = features[candidate], None, 0
    return starts, events


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video-id", default="v01")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    manifest = load_json(ROOT / f"processed/frames/{args.video_id}/manifest.json")
    config = load_json(ROOT / f"config/ocr_{args.video_id}.json")
    output = ROOT / f"processed/frames/{args.video_id}/slide_states.json"
    if output.exists() and not args.force:
        raise FileExistsError("Slide states already exist; use --force to replace")
    started = perf_counter()
    rows = manifest["frames"]
    features = [feature(read_image(ROOT / row["image_path"]), config, row["timestamp_seconds"]) for row in rows]
    starts, events = group_states(features, config)
    states = []
    for state_index, (begin, stop) in enumerate(zip(starts, starts[1:] + [len(rows)])):
        start = rows[begin]["timestamp_seconds"]
        end = rows[stop]["timestamp_seconds"] if stop < len(rows) else manifest["duration_seconds"]
        midpoint = (start + end) / 2
        # Use a sharp stable frame away from transitions; do not select the next state.
        candidates = [i for i in range(begin, stop) if distance(features[i], features[begin], config) <= config["changed_fraction_threshold"]]
        interior = [i for i in candidates if rows[i]["timestamp_seconds"] >= start + 1 and rows[i]["timestamp_seconds"] < end - 1]
        pool = interior or candidates or [begin]
        near_middle = sorted(pool, key=lambda i: abs(rows[i]["timestamp_seconds"] - midpoint))[:7]
        representative = max(near_middle, key=lambda i: rows[i]["sharpness"])
        selected = rows[representative]
        states.append({"state_id": f"{args.video_id}_slide_{state_index:04d}", "video_id": args.video_id,
                       "start": start, "end": end, "frame_count": stop - begin,
                       "first_frame_id": rows[begin]["frame_id"], "last_frame_id": rows[stop-1]["frame_id"],
                       "image_path": selected["image_path"], "representative_frame_id": selected["frame_id"],
                       "representative_timestamp": selected["timestamp_seconds"],
                       "sampling_resolution_seconds": manifest["sampling_interval_seconds"],
                       "boundary_note": "Approximate: transition fades and persistence may delay the detected boundary beyond the sampling interval",
                       "stable_frame_fraction": round(len(candidates) / (stop - begin), 4)})
    save_json(output, {"schema_version": 1, "video_id": args.video_id, "duration_seconds": manifest["duration_seconds"],
                       "config": config, "source_manifest": f"processed/frames/{args.video_id}/manifest.json",
                       "elapsed_seconds": round(perf_counter() - started, 3), "changes": events, "states": states,
                       "note": "Consecutive states only. No PDF/alignment labels used. Nonconsecutive revisits are not deduplicated."})
    folder = ROOT / f"results/ocr/{args.video_id}"
    # Paginate to keep visual review readable.
    for page, offset in enumerate(range(0, len(states), 18), 1):
        items = [(ROOT / s["image_path"], f"{s['state_id']}  {s['start']:.1f}-{s['end']:.1f}s") for s in states[offset:offset+18]]
        contact_sheet(items, folder / f"states_contact_{page:02d}.jpg")
    print(f"Grouped {len(rows)} frames into {len(states)} chronological states; {len(events)} persistent visual changes. {perf_counter()-started:.1f}s")


if __name__ == "__main__":
    main()
