"""Download the lecture videos that are too large for GitHub (>100 MB) from YouTube.

  python src/download_videos.py              # every video in metadata.csv that is missing
  python src/download_videos.py v05 v07      # only these

Needs yt-dlp and ffmpeg on PATH (or --yt-dlp / --ffmpeg-dir). Saves to the video_path in
data/pilots/metadata.csv as H.264 + AAC MP4, the same kind of file the pipeline used, then
checks the duration against metadata.csv when ffprobe is available.
v01 is not on YouTube: take it from Poc's v1.0-pilot release.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FORMAT = "bv*[vcodec^=avc1]+ba[ext=m4a]/b[ext=mp4]/b"


def video_urls() -> dict[str, str]:
    urls = {}
    for name in ("data/pilots/additional_sources.json", "data/expansion/candidates.json"):
        path = ROOT / name
        if path.exists():
            items = json.loads(path.read_text(encoding="utf-8"))
            for item in items if isinstance(items, list) else items.get("candidates", []):
                if item.get("video_url"):
                    urls[item["video_id"]] = item["video_url"]
    return urls


def duration(path: Path, ffprobe: str | None) -> float | None:
    if not ffprobe:
        return None
    out = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True)
    try:
        return float(out.stdout.strip())
    except ValueError:
        return None


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("video_ids", nargs="*")
    parser.add_argument("--yt-dlp", default=shutil.which("yt-dlp"))
    parser.add_argument("--ffmpeg-dir", help="Folder with ffmpeg/ffprobe if they are not on PATH")
    parser.add_argument("--force", action="store_true", help="Download again even if the file exists")
    args = parser.parse_args(argv)
    if not args.yt_dlp:
        parser.error("yt-dlp not found: install it (pip install yt-dlp) or pass --yt-dlp <path>")
    ffprobe = (str(Path(args.ffmpeg_dir) / "ffprobe") if args.ffmpeg_dir else shutil.which("ffprobe"))
    with (ROOT / "data/pilots/metadata.csv").open(encoding="utf-8-sig", newline="") as stream:
        metadata = {row["video_id"]: row for row in csv.DictReader(stream)}
    urls = video_urls()
    wanted = args.video_ids or [v for v, row in metadata.items() if args.force or not (ROOT / row["video_path"]).exists()]
    failed = []
    for video_id in wanted:
        row = metadata.get(video_id)
        if row is None:
            print(f"{video_id}: không có trong metadata.csv"); failed.append(video_id); continue
        target = ROOT / row["video_path"]
        if target.exists() and not args.force:
            print(f"{video_id}: đã có {target.relative_to(ROOT)}"); continue
        if video_id not in urls:
            print(f"{video_id}: không có link YouTube; lấy từ bản release v1.0-pilot của Poc"); failed.append(video_id); continue
        target.parent.mkdir(parents=True, exist_ok=True)
        command = [args.yt_dlp, "-f", FORMAT, "--merge-output-format", "mp4", "--no-playlist", "-o", str(target), urls[video_id]]
        if args.ffmpeg_dir:
            command[1:1] = ["--ffmpeg-location", args.ffmpeg_dir]
        print(f"{video_id}: tải {urls[video_id]}")
        if subprocess.run(command).returncode != 0 or not target.exists():
            print(f"{video_id}: tải lỗi"); failed.append(video_id); continue
        got, expected = duration(target, ffprobe), float(row["duration_seconds"])
        if got is None:
            print(f"{video_id}: xong (không có ffprobe nên chưa kiểm tra thời lượng)")
        elif abs(got - expected) > 2:
            print(f"{video_id}: CẢNH BÁO thời lượng {got:.1f}s khác metadata {expected:.1f}s"); failed.append(video_id)
        else:
            print(f"{video_id}: xong, thời lượng {got:.1f}s khớp metadata")
    print("Lỗi:" if failed else "Đủ video.", " ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
