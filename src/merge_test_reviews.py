"""Merge the review.html exports of two reviewers into the official test label files.

  python src/merge_test_reviews.py queries_test_Bao.csv queries_test_reviews_Bao.json \
                                   queries_test_Poc.csv queries_test_reviews_Poc.json

For each question it keeps the export where it was cross-reviewed (else the one where it
was reviewed at all). Two cross-reviewed versions that differ are a conflict: nothing is
written until the team settles it. Current label files are backed up first, then
query_annotations.validate decides whether the set is ready for the one test run.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime
import io
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from query_annotations import read_csv, validate  # noqa: E402

FIELDS = ["query_id", "query", "video_id", "start_seconds", "end_seconds", "query_type", "evidence_source"]


def load_pair(csv_path: Path, json_path: Path) -> tuple[dict, dict, str]:
    rows = read_csv(csv_path.read_text(encoding="utf-8-sig"))
    content = json.loads(json_path.read_text(encoding="utf-8-sig"))
    by_id = {}
    for row in rows:
        by_id.setdefault(row["query_id"], []).append({field: row[field] for field in FIELDS})
    return by_id, content["reviews"], content.get("exported_by", json_path.stem)


def strength(review: dict) -> int:
    return 2 if review.get("cross_reviewed") else 1 if review.get("author") or review.get("dropped") else 0


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="+", type=Path, help="CSV and JSON exports, any order (paired by name)")
    parser.add_argument("--out-csv", type=Path, default=ROOT / "data/pilots/queries_test.csv")
    parser.add_argument("--out-reviews", type=Path, default=ROOT / "data/pilots/queries_test_reviews.json")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    csvs = sorted(f for f in args.files if f.suffix.lower() == ".csv")
    jsons = sorted(f for f in args.files if f.suffix.lower() == ".json")
    if not csvs or len(csvs) != len(jsons):
        parser.error("Give one .csv and one .json per reviewer")
    pairs = []
    for csv_path in csvs:
        tag = csv_path.stem.removeprefix("queries_test")
        match = [j for j in jsons if j.stem.removeprefix("queries_test_reviews") == tag]
        if len(match) != 1:
            parser.error(f"No matching JSON for {csv_path.name} (expected queries_test_reviews{tag}.json)")
        pairs.append(load_pair(csv_path, match[0]))

    chosen, conflicts = {}, []
    ids = sorted({qid for _, reviews, _ in pairs for qid in reviews})
    for qid in ids:
        options = [(strength(reviews.get(qid, {})), rows.get(qid, []), reviews.get(qid, {}), who) for rows, reviews, who in pairs]
        best = max(option[0] for option in options)
        top = [option for option in options if option[0] == best]
        if best == 2 and len({json.dumps([o[1], o[2].get("dropped")], sort_keys=True, ensure_ascii=False) for o in top}) > 1:
            conflicts.append(f"{qid}: các bản đã kiểm tra chéo khác nhau ({', '.join(o[3] for o in top)})")
        chosen[qid] = top[-1]
    if conflicts:
        print("Không ghi gì. Cần thống nhất các câu sau:\n  " + "\n  ".join(conflicts))
        return 1

    out_rows, reviews, dropped, pending = [], {}, [], []
    for qid, (level, rows, review, _who) in chosen.items():
        if review.get("dropped"):
            dropped.append(qid)
            continue
        if level < 2:
            pending.append(qid)
        out_rows += rows
        reviews[qid] = {key: review.get(key) for key in ("author", "reviewer", "human_question_confirmed",
                        "source_video_verified", "cross_reviewed", "drafted_by", "note")}
    with (ROOT / "data/pilots/metadata.csv").open(encoding="utf-8-sig", newline="") as stream:
        durations = {row["video_id"]: float(row["duration_seconds"]) for row in csv.DictReader(stream)}
    durations = {video: value for video, value in durations.items() if video in {row["video_id"] for row in out_rows}}
    result = validate(out_rows, reviews, durations, expected_queries=len(reviews))
    print(f"{len(reviews)} câu giữ lại, {len(dropped)} câu bỏ {dropped}, {len(pending)} câu chưa kiểm tra chéo {pending}")
    print("Sẵn sàng chạy test:", result["ready_for_evaluation"])
    for issue in result["issues"][:15]:
        print("  -", json.dumps(issue, ensure_ascii=False))
    if args.dry_run:
        return 0
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = ROOT / "results/query_annotation/test_draft/before_merge" / stamp
    backup.mkdir(parents=True)
    for path in (args.out_csv, args.out_reviews):
        if path.exists():
            shutil.copy2(path, backup / path.name)
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(out_rows)
    args.out_csv.write_text(buffer.getvalue(), encoding="utf-8")
    args.out_reviews.write_text(json.dumps({"schema_version": 1, "merged_at": stamp, "dropped": dropped,
        "sources": [str(path.name) for path in args.files], "reviews": reviews}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print(f"Đã ghi {args.out_csv} và {args.out_reviews}; bản cũ ở {backup}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
