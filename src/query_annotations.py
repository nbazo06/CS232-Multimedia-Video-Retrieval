"""Read/validate human relevance annotations; drafts never count as ground truth."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import sys
from threading import Lock
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = ["query_id", "query", "video_id", "start_seconds", "end_seconds", "query_type", "evidence_source"]
SAVE_LOCK = Lock()


def read_csv(text: str) -> list[dict]:
    reader = csv.DictReader(io.StringIO(text.lstrip("\ufeff")))
    if reader.fieldnames != COLUMNS:
        raise ValueError("CSV phải có đúng 7 cột: " + ",".join(COLUMNS))
    rows = list(reader)
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise ValueError("Có dòng CSV thiếu hoặc thừa ô.")
    return rows


def csv_text(rows: list[dict]) -> str:
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows({key: row.get(key, "") for key in COLUMNS} for row in rows)
    return buffer.getvalue()


def metadata_durations(root: Path = ROOT) -> dict:
    with (root / "data/pilots/metadata.csv").open(encoding="utf-8-sig", newline="") as stream:
        return {row["video_id"]: float(row["duration_seconds"]) for row in csv.DictReader(stream)}


def validate(rows: list[dict], reviews: dict, durations: dict, *, expected_queries: int = 20,
             joint_session: bool = False) -> dict:
    issues, groups, seen = [], {}, set()
    for number, row in enumerate(rows, 2):
        query_id = row.get("query_id", "").strip()
        if not query_id:
            issues.append({"row": number, "problem": "Thiếu query_id"})
            continue
        groups.setdefault(query_id, []).append(row)
        identity = tuple(str(row.get(key, "")) for key in COLUMNS)
        if identity in seen:
            issues.append({"query_id": query_id, "problem": "Dòng đáp án bị lặp hoàn toàn"})
        seen.add(identity)
        if not row.get("query", "").strip() or row.get("query_type") not in ("keyword", "paraphrase"):
            issues.append({"query_id": query_id, "problem": "Thiếu câu hỏi hoặc query_type không hợp lệ"})
        video_id = row.get("video_id")
        if video_id not in durations:
            issues.append({"query_id": query_id, "problem": "video_id không có trong metadata"})
        try:
            start, end = float(row["start_seconds"]), float(row["end_seconds"])
            if not math.isfinite(start) or not math.isfinite(end) or not 0 <= start < end <= durations.get(video_id, 0) + 0.1:
                raise ValueError
        except (ValueError, TypeError, KeyError):
            issues.append({"query_id": query_id, "problem": "Cần thời gian đáp án hợp lệ theo video gốc; không để trống hoặc mặc định 0–0"})
        if row.get("evidence_source") not in ("speech", "slide", "both"):
            issues.append({"query_id": query_id, "problem": "Chưa xác nhận nguồn bằng chứng speech/slide/both"})
    if len(groups) != expected_queries:
        issues.append({"problem": f"Cần {expected_queries} câu hỏi khác nhau; hiện có {len(groups)}"})
    for query_id, answers in groups.items():
        if len({(row["query"], row["query_type"]) for row in answers}) != 1:
            issues.append({"query_id": query_id, "problem": "Cùng query_id phải cùng câu hỏi và query_type"})
        review = reviews.get(query_id, {})
        author, reviewer = str(review.get("author", "")).strip(), str(review.get("reviewer", "")).strip()
        if joint_session:
            if not author or review.get("dropped") is not False or not all(
                    review.get(field) is True for field in ("human_question_confirmed", "source_video_verified")):
                issues.append({"query_id": query_id, "problem": "Thiếu xác nhận duyệt chính hoặc nguồn video"})
            continue
        if not author or not reviewer or author.casefold() == reviewer.casefold():
            issues.append({"query_id": query_id, "problem": "Cần người viết và người kiểm tra chéo khác nhau"})
        if not all(review.get(field) is True for field in ("human_question_confirmed", "source_video_verified", "cross_reviewed")):
            issues.append({"query_id": query_id, "problem": "Chưa đủ xác nhận câu hỏi do nhóm viết/chỉnh, đáp án từ video gốc và kiểm tra chéo"})
    kinds = Counter(answers[0]["query_type"] for answers in groups.values())
    videos = Counter(row.get("video_id", "") for row in rows)
    for video_id in sorted(set(durations) - set(videos)):
        issues.append({"problem": f"Chưa có câu hỏi/đáp án cho {video_id}"})
    return {"ready_for_evaluation": not issues, "query_count": len(groups), "answer_interval_rows": len(rows),
        "query_types": dict(kinds), "answer_rows_by_video": dict(videos), "issues": issues,
        "note": "Readiness checks schema and recorded human confirmations, not factual relevance. Independent intervals can span any number of seconds and multiple videos; they are not snapped to retrieval windows."}


def validate_export(csv_path, payload, durations, *, expected_queries=20):
    data = csv_path.read_bytes()
    rows = read_csv(data.decode("utf-8-sig"))
    reviews = payload.get("reviews", {})
    if payload.get("review_mode") != "joint_session":
        return validate(rows, reviews, durations, expected_queries=expected_queries)
    # Only the pilot8 test export has an explicit in-person team declaration.
    joint = payload.get("joint_review", {})
    expected = {f"test{i:02d}" for i in range(1, 49)}
    videos = {"v05", "v06", "v07", "v08"}
    if (joint.get("confirmed_by_user") is not True or joint.get("participants") != 2
            or joint.get("csv_sha256") != hashlib.sha256(data).hexdigest()
            or set(reviews) != expected or {r["query_id"] for r in rows} != expected
            or {r["video_id"] for r in rows} != videos or not videos.issubset(durations)
            or any(r.get("author") != payload.get("exported_by") for r in reviews.values())):
        raise ValueError("Khai báo duyệt chung không khớp bộ 48 câu pilot8 hoặc CSV đã thay đổi.")
    result = validate(rows, reviews, {v: durations[v] for v in videos},
                      expected_queries=48, joint_session=True)
    result["review_mode"] = "joint_session"
    return result


def load_working(root: Path = ROOT) -> dict:
    working = root / "data/pilots/annotation_working.json"
    if working.exists():
        value = json.loads(working.read_text(encoding="utf-8"))
        if value.get("schema_version") != 1 or not isinstance(value.get("rows"), list) or not isinstance(value.get("reviews"), dict):
            raise ValueError("Bản đang làm không đúng schema.")
        return value
    manifest = json.loads((root / "data/pilots/queries_dev_draft_manifest.json").read_text(encoding="utf-8"))
    review_path = root / "data/pilots/queries_dev_reviews.json"
    reviews = json.loads(review_path.read_text(encoding="utf-8")).get("reviews", {}) if review_path.exists() else {}
    return {"schema_version": 1, "rows": read_csv((root / "data/pilots/queries_dev.csv").read_text(encoding="utf-8-sig")),
        "reviews": reviews, "draft_manifest": manifest}


def working_digest(root: Path = ROOT):
    path = root / "data/pilots/annotation_working.json"
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def save_working(value: dict, expected_digest, *, root: Path = ROOT) -> str:
    data = (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
    path = root / "data/pilots/annotation_working.json"
    with SAVE_LOCK:
        if working_digest(root) != expected_digest:
            raise ValueError("Bản đang làm đã được phiên khác cập nhật. Hãy nạp lại trước khi lưu; nội dung cũ chưa bị ghi đè.")
        if path.exists():
            history = root / "results/query_annotation/revisions"
            history.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%f")
            (history / f"{stamp}_{uuid4().hex[:8]}.json").write_bytes(path.read_bytes())
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(f"annotation_{uuid4().hex}.tmp")
        temporary.write_bytes(data)
        temporary.replace(path)
    return hashlib.sha256(data).hexdigest()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=ROOT / "data/pilots/queries_dev.csv")
    parser.add_argument("--reviews", type=Path, help="JSON with a reviews object; mandatory for a ready development set")
    parser.add_argument("--allow-draft", action="store_true")
    args = parser.parse_args()
    payload = json.loads(args.reviews.read_text(encoding="utf-8-sig")) if args.reviews else {}
    result = validate_export(args.csv, payload, metadata_durations())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ready_for_evaluation"] and not args.allow_draft:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
