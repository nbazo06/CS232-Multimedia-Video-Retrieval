"""Sample actual decoded video PTS at 1 Hz without re-timestamping frames."""
import argparse
import math
import sys
from time import perf_counter

import av
import cv2

from video_common import ROOT, save_json, save_image, video_metadata, contact_sheet


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video-id", default="v01")
    parser.add_argument("--interval", type=float, default=1.0)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if not math.isfinite(args.interval) or args.interval <= 0:
        parser.error("interval must be positive")
    metadata, video, duration, stream = video_metadata(args.video_id)
    folder = ROOT / "processed/frames" / args.video_id
    manifest = folder / "manifest.json"
    if manifest.exists() and not args.force:
        raise FileExistsError(f"{manifest} exists; use --force to replace the manifest/frames")
    folder.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    rows, next_target = [], 0.0
    with av.open(str(video)) as container:
        for decoded_index, frame in enumerate(container.decode(video=0)):
            if frame.pts is None:
                raise ValueError("Decoded frame has no timestamp")
            seconds = float(frame.pts * frame.time_base)
            if seconds + 1e-7 < next_target:
                continue
            image = frame.to_ndarray(format="bgr24")
            image_path = folder / f"frame_{len(rows):05d}.jpg"
            save_image(image_path, image)
            small = cv2.resize(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), (640, 360))
            rows.append({"frame_id": f"{args.video_id}_frame_{len(rows):05d}", "timestamp_seconds": round(seconds, 6),
                         "pts": frame.pts, "time_base": str(frame.time_base), "decoded_index": decoded_index,
                         "image_path": image_path.relative_to(ROOT).as_posix(),
                         "sharpness": round(float(cv2.Laplacian(small, cv2.CV_64F).var()), 4)})
            next_target += args.interval
    if not rows or any(b["timestamp_seconds"] <= a["timestamp_seconds"] for a, b in zip(rows, rows[1:])):
        raise ValueError("Frame timestamps missing or not strictly increasing")
    report = {"schema_version": 1, "video_id": args.video_id, "video_path": metadata["video_path"],
              "duration_seconds": duration, "width": stream["width"], "height": stream["height"],
              "sampling_interval_seconds": args.interval, "timestamp_source": "decoded frame PTS * time_base",
              "source_file": {"size_bytes": video.stat().st_size, "mtime_ns": video.stat().st_mtime_ns},
              "elapsed_seconds": round(perf_counter() - started, 3), "frames": rows}
    save_json(manifest, report)
    times = [30, 50, 100, 175, 220, 260, 390, 510, 750, 940] if args.video_id == "v01" else [duration * i / 11 for i in range(1, 11)]
    sample = [min(rows, key=lambda r: abs(r["timestamp_seconds"] - time)) for time in times]
    result_folder = ROOT / "results/ocr" / args.video_id
    save_json(result_folder / "sample_frames.json", {"video_id": args.video_id, "frames": sample})
    contact_sheet([(ROOT / row["image_path"], f"{row['frame_id']} | {row['timestamp_seconds']:.3f}s") for row in sample], result_folder / "sample_contact.jpg", columns=2, cell_width=640)
    print(f"Saved {len(rows)} frames with actual timestamps; {report['elapsed_seconds']:.1f}s. Ten-frame sample contact sheet ready.")


if __name__ == "__main__":
    main()
