"""Assemble the measured expansion record after all checks; use the common archiver."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from query_annotations import metadata_durations, read_csv, validate

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "results/pilot_expansion/PILOT4-001"


def read(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    retrieval = read("results/pilot_expansion/PILOT4-001/retrieval_checks.json")
    tests = read("results/pilot_expansion/PILOT4-001/test_checks.json")
    assert retrieval["status"] == tests["status"] == "passed"
    summaries = {}
    snapshots, references = [], []
    for video in ("v01", "v02", "v03", "v04"):
        asr = read(f"processed/transcripts/{video}.json")
        ocr = read(f"processed/ocr/{video}.json")
        corpus = read(f"processed/segments/{video}.json")
        assert asr["validation"]["status"] == "passed"
        summaries[video] = {"duration_seconds": corpus["duration_seconds"], "corpus_id": corpus["corpus_id"],
            "asr_segments": len(asr["segments"]), "asr_word_entries": asr["validation"]["word_count"],
            "asr_timing": asr["timing"], "ocr_states": len(ocr["slides"]),
            "ocr_lines": sum(len(row["lines"]) for row in ocr["slides"]),
            "accepted_ocr_lines": sum(line["accepted"] for row in ocr["slides"] for line in row["lines"]),
            "ocr_recorded_inference_seconds": ocr["total_recorded_inference_seconds"],
            "segments": len(corpus["segments"]), "segment_source_counts": dict(Counter(
                "both" if row["asr_text"] and row["ocr_text"] else "speech" if row["asr_text"] else "slide" if row["ocr_text"] else "empty"
                for row in corpus["segments"]))}
        snapshots += [f"processed/segments/{video}.json", *[item["path"] for item in corpus["sources"].values()]]
        references += [corpus["video_path"], asr["audio_path"], *[row["thumbnail"] for row in corpus["segments"]]]
        if video != "v01":
            snapshots += [f"processed/ocr/{video}_paddle.json", f"processed/frames/{video}/slide_states.json"]
            for relative in (f"results/ocr/{video}", f"results/segments/{video}"):
                snapshots += [path.relative_to(ROOT).as_posix() for path in (ROOT / relative).glob("*.json")]
                references += [path.relative_to(ROOT).as_posix() for path in (ROOT / relative).glob("*.html")]
            snapshots += [f"results/asr/{video}_validation.json", f"results/asr/{video}_review.csv"]
            references += [f"results/asr/{video}_review.html", *[row["input_image_path"] for row in ocr["slides"]],
                           *[row["image_path"] for row in ocr["slides"]]]
    snapshots += ["processed/transcripts/v03_retry.json"]
    references += ["processed/audio/v03.wav"]
    for index in ("index/tfidf/TFIDF-pilot4-001", "index/embeddings/E5-pilot4-001"):
        snapshots += [path.relative_to(ROOT).as_posix() for path in (ROOT / index).iterdir() if path.is_file()]
    for directory, pattern in (("src", "*.py"), ("tests", "*.py"), ("config", "*.json")):
        snapshots += [path.relative_to(ROOT).as_posix() for path in (ROOT / directory).glob(pattern)]
    snapshots += [path.relative_to(ROOT).as_posix() for path in FOLDER.iterdir()
                  if path.is_file() and path.suffix in (".json", ".log", ".py") and "server." not in path.name]
    snapshots += ["data/pilots/queries_dev.seed.csv", "data/pilots/queries_dev_draft_manifest.json",
        ".streamlit/config.toml", "requirements-pilot.txt", "requirements-pilot.in", "AGENTS.md",
        "TIEN_DO_DO_AN.md", "NHAT_KY_CAI_TIEN.md", "HUONG_DAN_BUOC_8.md", "HUONG_DAN_DEMO.md"]
    # Current editable student labels stay outside this baseline; retain the frozen seed.
    seed = read_csv((ROOT / "data/pilots/queries_dev.seed.csv").read_text(encoding="utf-8-sig"))
    readiness = validate(seed, {}, metadata_durations())
    assert not readiness["ready_for_evaluation"]
    (FOLDER / "seed_query_readiness.json").write_text(json.dumps(readiness, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    snapshots.append("results/pilot_expansion/PILOT4-001/seed_query_readiness.json")
    # Preserve current data/index identities as measured, not relevance labels.
    (FOLDER / "data_summary.json").write_text(json.dumps(summaries, indent=2) + "\n", encoding="utf-8")
    snapshots.append("results/pilot_expansion/PILOT4-001/data_summary.json")
    snapshots = list(dict.fromkeys(snapshots))
    references = [path for path in dict.fromkeys(references) if path not in snapshots]
    assert all((ROOT / path).is_file() for path in snapshots + references)
    spec = {"schema_version": 1, "experiment_id": "PILOT4-001", "event_date": "2026-12-07", "retrospective": False,
        "status": "baseline", "title": "Expand the shared lecture-search pilot from one to four videos and prepare independent human annotation",
        "problem": "Only v01 was searchable; no processed v02-v04 corpus or human-labelled twenty-query development set existed.",
        "change": "Run the existing ASR/OCR/segment pipeline on v02-v04 with per-recording slide crops, retain v01, build both indexes over the identical four-video rows, and integrate the app. Add twenty explicitly unlabelled assistant query suggestions plus a source-video annotation workspace and readiness validator; humans must write/edit and cross-review reference intervals.",
        "evaluation_scope": {"video_ids": ["v01", "v02", "v03", "v04"], "reference_labels": None,
            "indexed_documents": retrieval["document_count"], "retrieval_scope": "Four fixed engineering smoke queries x three modes x two methods, no relevance labels.",
            "annotation_scope": "Twenty frozen suggestions, 8/4/4/4 videos and 10 keyword/10 paraphrase; time and evidence fields blank. Student editing/verification is not claimed completed.",
            "quality_scope": "Structural/timeline/source checks and assistant image/text samples; no new human ASR WER, OCR CER or Success@5/MRR."},
        "configuration": {"asr": "Unchanged Whisper small CPU int8, four threads, vi, VAD, beam 5, word timestamps, no prompt/hotwords.",
            "ocr": "Same Paddle plus Tesseract vie+eng; crop white slide to remove sidebars and participant strip for v02-v04. No PDF text or alignment labels used as OCR input.",
            "segments": read("config/segments_pilot.json"), "ranking": read("config/retrieval_pilot.json"),
            "e5": read("config/e5_pilot.json"), "app": read("config/app_pilot.json"),
            "resource_execution": "Initial ASR/OCR/frame work overlapped. v03 failed with mkl_malloc; full v03 was retried unchanged with a new stem after other heavy work. Retain both failed logs/audio and successful raw retry. Do not treat durations as a controlled speed benchmark."},
        "metrics": {"data": summaries, "retrieval_checks": retrieval, "unit_and_app_tests": tests,
            "seed_readiness": {key: readiness[key] for key in ("ready_for_evaluation", "query_count", "query_types", "answer_rows_by_video")},
            "recovery": read("results/pilot_expansion/PILOT4-001/asr_recovery.json"),
            "trial_notes": read("results/pilot_expansion/PILOT4-001/trial_notes.json"), "relevance_metrics": None},
        "decision": "Keep the four-video indexes as a shared provisional baseline and preserve both v01 indexes. Technical expansion and annotation tooling are delivered; stage 8 remains pending student-written/edited twenty queries, original-video answer intervals and cross-review. General v01 ASR improvement trial remains unrun.",
        "limitations": ["Recognition word/diacritic errors remain, and mathematical OCR is unreliable; no recognition accuracy rate was measured.",
            "State boundaries are approximate at 1 Hz; incremental builds and short appearances are retained, not equivalent to PDF pages.",
            "Returned smoke results and passing structural checks are not relevance accuracy; no labelled development retrieval evaluation was run.",
            "Twenty suggestions are assistant-authored seeds, not human-written questions or ground truth. Human confirmations are declarations, not independently authenticated identities.",
            "Browser rendering/audio/seek/replay have not been confirmed by the agent; AppTest simulates the frontend.",
            "v03 initial inference failed without a complete JSON. Its printed text/logs and audio are preserved; missing word-level outputs are not fabricated.",
            "Initial concurrent execution caused memory pressure. Runtime observations include different contention/retry costs and are not fair speed comparisons.",
            "External model weights and source video/audio/images are referenced, not duplicated; hashes cannot restore lost data."],
        "snapshot_files": snapshots, "reference_files": references}
    target = ROOT / "config/experiments/PILOT4-001.json"
    if target.exists():
        raise FileExistsError("Experiment spec already exists; preserve it")
    target.write_text(json.dumps(spec, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "src/record_experiment.py"), "--spec", "config/experiments/PILOT4-001.json"], check=True)
    print(json.dumps({"snapshots": len(snapshots), "references": len(references), "documents": retrieval["document_count"]}))


if __name__ == "__main__":
    main()
