"""Create a sibling project root whose transcripts come from another ASR run (e.g. Whisper medium).

Everything else is identical: the same src/ and config/ bytes (so implementation hashes match),
the same metadata, OCR and frame manifests, and hard links to the same videos/PDFs (same size and
mtime, which build_segments checks). Segments and indexes are then rebuilt inside the new root, so
the small-ASR indexes in this working copy stay valid and both can be evaluated with --root.

  python src/make_asr_variant_root.py --target ../CS232-asr-medium --transcripts processed/transcripts_medium
"""
from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]


def link_or_copy(source: Path, target: Path) -> str:
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        return "exists"
    try:
        os.link(source, target)
        return "link"
    except OSError:
        shutil.copy2(source, target)
        return "copy"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--transcripts", type=Path, required=True, help="Folder (relative to this root) with vXX.json transcripts")
    args = parser.parse_args()
    target = args.target.resolve()
    if target == ROOT:
        parser.error("Target must differ from this working copy")
    with (ROOT / "data/pilots/metadata.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    for folder in ("src", "config"):
        shutil.copytree(ROOT / folder, target / folder, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("metadata.csv", "queries_dev.csv", "queries_dev_reviews.json", "queries_test.csv", "queries_test_draft.json"):
        if (ROOT / "data/pilots" / name).exists():
            (target / "data/pilots").mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / "data/pilots" / name, target / "data/pilots" / name)
    report = {"source_root": str(ROOT), "transcripts": args.transcripts.as_posix(), "videos": {}}
    for row in rows:
        video_id = row["video_id"]
        transcript = ROOT / args.transcripts / f"{video_id}.json"
        if not transcript.exists():
            print(f"skip {video_id}: no transcript in {args.transcripts}")
            continue
        how = {name: link_or_copy(ROOT / row[name], target / row[name]) for name in ("video_path", "pdf_path")}
        (target / "processed/transcripts").mkdir(parents=True, exist_ok=True)
        document = json.loads(transcript.read_text(encoding="utf-8"))
        video = (ROOT / row["video_path"]).stat()
        recorded = document["source_file"]
        if recorded["size_bytes"] != video.st_size:
            raise SystemExit(f"{video_id}: video size differs from the transcript record")
        if recorded["mtime_ns"] != video.st_mtime_ns:
            # Zip extraction stores mtimes with 2 s precision; v01-v04 were later restored to the
            # mtime Poc's transcripts recorded. Same bytes (release SHA-256 checked), so align it.
            if abs(recorded["mtime_ns"] - video.st_mtime_ns) >= 2_000_000_000:
                raise SystemExit(f"{video_id}: video mtime differs by 2 s or more; re-run ASR instead")
            report.setdefault("mtime_aligned", {})[video_id] = {"recorded": recorded["mtime_ns"], "now": video.st_mtime_ns}
            recorded["mtime_ns"] = video.st_mtime_ns
        (target / "processed/transcripts" / f"{video_id}.json").write_text(
            json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for rel in (f"processed/ocr/{video_id}.json", f"processed/frames/{video_id}/manifest.json"):
            (target / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, target / rel)
        frames = ROOT / "processed/frames" / video_id
        for path in frames.rglob("*"):
            if path.is_file() and path.name != "manifest.json":
                link_or_copy(path, target / path.relative_to(ROOT))
        report["videos"][video_id] = how
        print(video_id, how)
    (target / "ASR_VARIANT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
