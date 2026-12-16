"""Export the saved human annotations without altering answers or old experiments."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import statistics

from query_annotations import ROOT, csv_text, metadata_durations, read_csv, validate

VERSION = "QDEV-pilot4-001"


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path: Path, value) -> None:
    with path.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def main() -> None:
    source = ROOT / "data/pilots/annotation_working.json"
    source_bytes = source.read_bytes()
    source_hash = hashlib.sha256(source_bytes).hexdigest()
    state = json.loads(source_bytes)
    if state.get("schema_version") != 1:
        raise ValueError("Unsupported working annotation schema")
    durations = metadata_durations()
    readiness = validate(state["rows"], state["reviews"], durations)
    if not readiness["ready_for_evaluation"]:
        raise ValueError(json.dumps(readiness, ensure_ascii=False))
    output = ROOT / "results/query_annotation" / VERSION
    if output.exists() or (ROOT / "results/experiments" / VERSION).exists():
        raise FileExistsError("Label version already exists; preserve history and use a new version")

    # Check immutable snapshots, and verify the current retrieval baseline separately.
    baseline = {"historical_archives": [], "current_pilot4_sources": []}
    for archive in sorted((ROOT / "results/experiments").iterdir()):
        if not archive.is_dir():
            continue
        manifest = json.loads((archive / "manifest.json").read_text(encoding="utf-8"))
        snapshots = [item for item in manifest["files"] if item["mode"] == "snapshot"]
        for item in snapshots:
            if digest(archive / item["snapshot_path"]) != item["sha256"]:
                raise ValueError(f"Historical snapshot changed: {archive.name}/{item['snapshot_path']}")
        baseline["historical_archives"].append({"id": archive.name, "snapshot_count": len(snapshots), "all_match": True})
        if archive.name == "PILOT4-001":
            for item in manifest["files"]:
                name = item["source_path"]
                if (name.startswith(("index/", "processed/segments/", "processed/transcripts/", "processed/ocr/"))
                        or name in ("config/app_pilot.json", "config/retrieval_pilot.json", "src/tfidf_retriever.py",
                                    "src/semantic_retriever.py", "src/e5_backend.py", "src/retrieval_common.py", "src/segment_data.py")):
                    if digest(ROOT / name) != item["sha256"]:
                        raise ValueError(f"Pilot4 source changed: {name}")
                    baseline["current_pilot4_sources"].append({"path": name, "sha256": item["sha256"], "matches": True})

    seed = read_csv((ROOT / "data/pilots/queries_dev.seed.csv").read_text(encoding="utf-8-sig"))
    seed_questions = {row["query_id"]: row["query"] for row in seed}
    questions = {row["query_id"]: row["query"] for row in state["rows"]}
    changed = [key for key, question in questions.items() if seed_questions.get(key) != question]
    spans = [float(row["end_seconds"]) - float(row["start_seconds"]) for row in state["rows"]]
    long_spans = [{"query_id": row["query_id"], "video_id": row["video_id"],
                   "duration_seconds": length, "video_fraction": length / durations[row["video_id"]]}
                  for row, length in zip(state["rows"], spans) if length > 300]
    report = {**readiness, "label_version": VERSION, "captured_at_utc": datetime.now(timezone.utc).isoformat(),
              "working_sha256": source_hash, "evidence_sources": dict(Counter(row["evidence_source"] for row in state["rows"])),
              "author_counts": dict(Counter(review["author"] for review in state["reviews"].values())),
              "reviewer_counts": dict(Counter(review["reviewer"] for review in state["reviews"].values())),
              "question_wording_changed_from_assistant_seed": changed,
              "question_wording_retained_from_assistant_seed": len(questions) - len(changed),
              "interval_duration_seconds": {"min": min(spans), "median": statistics.median(spans), "max": max(spans)},
              "advisory_intervals_longer_than_300_seconds": long_spans,
              "advisory_note": "300 seconds is a descriptive review flag, not a correctness threshold. Keep the human labels unchanged. Long topical intervals can admit many windows; do not equate any overlap with precise localization without a predeclared evaluation rule.",
              "provenance_note": "Assistant-seeded wording, retained or edited and confirmed by students. All author/source/cross-review flags are human declarations. No new independent listening, exhaustive answer discovery, ASR WER, OCR CER or retrieval relevance measurement was performed during export.",
              "retrieval_evaluation": "not_run; step 9", "performance_benchmark": "not_measured"}
    csv_data = ("\ufeff" + csv_text(state["rows"])).encode("utf-8")
    # Match the UI's review export format exactly; provenance is in the version report.
    review_data = json.dumps({"reviews": state["reviews"]}, ensure_ascii=False, indent=2).encode("utf-8")
    csv_path = ROOT / "data/pilots/queries_dev.csv"
    review_path = ROOT / "data/pilots/queries_dev_reviews.json"
    old_files = {path: path.read_bytes() if path.exists() else None for path in (csv_path, review_path)}
    if digest(source) != source_hash:
        raise ValueError("Working annotations changed during validation; rerun after saving")
    output.mkdir(parents=True, exist_ok=False)
    before = output / "before_export"
    before.mkdir()
    for path, data in old_files.items():
        if data is not None:
            (before / path.name).write_bytes(data)
    (output / "annotation_working.json").write_bytes(source_bytes)
    (output / "queries_dev.csv").write_bytes(csv_data)
    (output / "queries_dev_reviews.json").write_bytes(review_data)
    write_json(output / "baseline_checks.json", baseline)
    write_json(output / "readiness.json", report)
    for path, data in ((csv_path, csv_data), (review_path, review_data)):
        if (path.read_bytes() if path.exists() else None) != old_files[path] or digest(source) != source_hash:
            raise ValueError("Annotation files changed concurrently; active export stopped; preserve this version")
        temporary = path.with_suffix(path.suffix + ".export.tmp")
        with temporary.open("xb") as stream:
            stream.write(data)
        temporary.replace(path)
    exported = read_csv(csv_path.read_text(encoding="utf-8-sig"))
    exported_reviews = json.loads(review_path.read_text(encoding="utf-8"))["reviews"]
    roundtrip = validate(exported, exported_reviews, durations)
    if not roundtrip["ready_for_evaluation"] or csv_text(exported) != csv_text(state["rows"]) or exported_reviews != state["reviews"]:
        raise ValueError("Export round-trip failed")
    write_json(output / "export_checks.json", {"ready_for_evaluation": True, "csv_roundtrip_equal": True,
               "reviews_equal": True, "working_file_unchanged": digest(source) == source_hash,
               "exports_sha256": {path.relative_to(ROOT).as_posix(): digest(path) for path in (csv_path, review_path)},
               "baseline_checks": "baseline_checks.json"})
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
