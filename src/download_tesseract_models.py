"""Download pinned official Tesseract Vietnamese/English weights into the D: cache."""
import hashlib
from pathlib import Path
import urllib.request

from transcribe import ROOT, save_json
from video_common import load_json


def main():
    config = load_json(ROOT / "config/ocr_tesseract.json")
    env = load_json(ROOT / "config/environment.local.json")
    folder = Path(env["model_cache_root"]) / "tessdata_best"
    folder.mkdir(parents=True, exist_ok=True)
    manifest = []
    for filename, expected in config["models"].items():
        target = folder / filename
        def verify(path):
            content = path.read_bytes()
            digest = hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
            return len(content) == expected["size"] and digest == expected["git_blob_sha1"]
        url = f"https://raw.githubusercontent.com/{config['model_repo']}/{config['model_revision']}/{filename}"
        if not target.exists() or not verify(target):
            temporary = target.with_suffix(".download")
            print(f"Downloading {filename} ({expected['size']} bytes)", flush=True)
            with urllib.request.urlopen(url, timeout=60) as response, temporary.open("wb") as handle:
                while data := response.read(1024 * 1024):
                    handle.write(data)
            if not verify(temporary):
                raise ValueError(f"Official Git blob hash mismatch: {filename}")
            temporary.replace(target)
        sha256 = hashlib.sha256(target.read_bytes()).hexdigest()
        manifest.append({"file": str(target), "url": url, "sha256": sha256, **expected})
        print(f"Verified: {filename}", flush=True)
    save_json(ROOT / "results/ocr/tesseract_models.json", {"config": config, "files": manifest})


if __name__ == "__main__":
    main()
