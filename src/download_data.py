"""Download and unpack the 8-lecture data from the GitHub release (not stored in git).

  python src/download_data.py                  # download, verify SHA-256, unpack here
  python src/download_data.py --zip path.zip   # use a zip you already have

The zip holds processed/ (ASR small, medium, large-v3, OCR, segments, slide images),
index/ (TF-IDF and E5 for 8 lectures, small ASR), variants/asr-medium/ (medium ASR
segments and indexes, used by src/setup_medium_root.py), results/asr/clips/ (30 listening
clips) and results/query_annotation/test_draft/. Files are written byte for byte; the
indexes verify their hashes on load. A local file that differs (e.g. the 4-lecture
segments from the v1.0-pilot release) is first moved to backup_before_pilot8/<time>/.
Then: python src/download_videos.py  and  python src/setup_medium_root.py
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
from pathlib import Path
import sys
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
URL = "https://github.com/nbazo06/CS232-Multimedia-Video-Retrieval/releases/download/v2.0-pilot8-data/CS232-pilot8-data.zip"
SHA256 = "bf28553c515e6c17ec9116837e177a366e3b01c92d2a060bf077fc6273e277c7"
ALLOWED = ("processed/", "index/", "variants/", "results/asr/clips/", "results/query_annotation/test_draft/")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def download(url: str, target: Path) -> None:
    with urllib.request.urlopen(url) as response, target.open("wb") as out:
        total, done = int(response.headers.get("Content-Length", 0)), 0
        for block in iter(lambda: response.read(1 << 20), b""):
            out.write(block)
            done += len(block)
            if total:
                print(f"\r  {done / 1e6:6.0f} / {total / 1e6:.0f} MB", end="", flush=True)
    print()


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--zip", type=Path, help="Local copy of CS232-pilot8-data.zip")
    args = parser.parse_args(argv)
    with tempfile.TemporaryDirectory() as temp:
        archive = args.zip
        if archive is None:
            archive = Path(temp) / "CS232-pilot8-data.zip"
            print(f"Tải {URL}")
            download(URL, archive)
        digest = sha256(archive)
        if digest != SHA256:
            print(f"Sai SHA-256: {digest} (cần {SHA256}). File tải về bị hỏng hoặc không đúng bản.")
            return 1
        print("SHA-256 khớp.")
        written = same = 0
        backed_up = []
        backup = ROOT / "backup_before_pilot8" / datetime.now().strftime("%Y%m%d-%H%M%S")
        with zipfile.ZipFile(archive) as z:
            for info in z.infolist():
                name = info.filename
                if info.is_dir():
                    continue
                if name.startswith("/") or ".." in Path(name).parts or not name.startswith(ALLOWED):
                    print(f"Bỏ qua đường dẫn lạ: {name}")
                    continue
                target = ROOT / name
                data = z.read(info)
                if target.exists():
                    if target.read_bytes() == data:
                        same += 1
                        continue
                    saved = backup / name
                    saved.parent.mkdir(parents=True, exist_ok=True)
                    target.replace(saved)
                    backed_up.append(name)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                written += 1
    print(f"Đã ghi {written} file, {same} file đã có sẵn giống hệt.")
    if backed_up:
        print(f"{len(backed_up)} file cũ khác bản mới đã được chuyển vào {backup.relative_to(ROOT)} "
              f"(ví dụ {backed_up[:3]}); có thể xóa thư mục đó khi mọi thứ chạy ổn.")
    print("Tiếp theo: python src/download_videos.py  rồi  python src/setup_medium_root.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
