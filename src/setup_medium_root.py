"""Create the Whisper-medium project folder next to this one (default ../CS232-asr-medium).

  python src/setup_medium_root.py [--target ../CS232-asr-medium] [--no-videos]

The corpus loader reads fixed paths (processed/transcripts, processed/segments), so the
medium-ASR version lives in its own folder: a copy of this repo with variants/asr-medium
laid on top (medium transcripts and segments, both medium indexes, config/app_pilot.json).
Videos are hard-linked when possible (same drive), otherwise copied. Run the demo there:
  cd ../CS232-asr-medium ; python -m streamlit run src/app.py
Files are copied byte for byte; the indexes then verify every hash on load (--check).
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SKIP = {".git", ".venv", "venv", "variants", "__pycache__", ".pytest_cache"}
CHECK = """
import json, sys
from pathlib import Path
sys.path.insert(0, "src")
from tfidf_retriever import TFIDFRetriever
from semantic_retriever import SemanticRetriever
from hybrid_retriever import e5_model_dir
app = json.loads(Path("config/app_pilot.json").read_text(encoding="utf-8"))
t = TFIDFRetriever(Path(app["indexes"]["tfidf"]))
e = SemanticRetriever(Path(app["indexes"]["e5"]), model_dir=e5_model_dir(Path(app["indexes"]["e5"])))
print("OK:", app["indexes"]["tfidf"], "+", app["indexes"]["e5"], len(t.records), "segments, hashes verified")
"""


def place(source: Path, target: Path, link: bool) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    if link:
        try:
            os.link(source, target)
            return
        except OSError:
            pass
    shutil.copy2(source, target)


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", type=Path, default=ROOT.parent / "CS232-asr-medium")
    parser.add_argument("--no-videos", action="store_true", help="Do not link/copy data/pilots/videos")
    parser.add_argument("--no-check", action="store_true", help="Skip loading both indexes afterwards")
    args = parser.parse_args(argv)
    overlay = ROOT / "variants/asr-medium"
    target = args.target.resolve()
    if not overlay.is_dir():
        parser.error("variants/asr-medium is missing; pull the branch with the 8-lecture data")
    if target.exists() and any(target.iterdir()):
        parser.error(f"{target} already exists and is not empty; delete it or choose --target")
    count = 0
    for source in ROOT.rglob("*"):
        rel = source.relative_to(ROOT)
        if source.is_dir() or SKIP.intersection(rel.parts):
            continue
        is_video = rel.parts[:3] == ("data", "pilots", "videos")
        if is_video and args.no_videos:
            continue
        place(source, target / rel, link=is_video)
        count += 1
    for source in overlay.rglob("*"):
        if source.is_file():
            place(source, target / source.relative_to(overlay), link=False)
            count += 1
    print(f"Created {target} ({count} files)")
    if not args.no_check:
        result = subprocess.run([sys.executable, "-c", CHECK], cwd=target)
        return result.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
