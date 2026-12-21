"""Step 9: evaluate TF-IDF and E5 x speech/slide/both on labelled queries.

The judging protocol lives in config/eval_pilot.json and is fixed before any run.
Outputs go to a new folder results/evaluation/<EVAL_ID>/ and are never overwritten.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import statistics
import sys
from time import perf_counter
import unicodedata

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from query_annotations import read_csv, validate_export  # noqa: E402

METHODS = ("tfidf", "e5")
MODES = ("speech", "slide", "both")
METHOD_NAMES = {"tfidf": "TF-IDF", "e5": "Multilingual E5"}
MODE_NAMES = {"speech": "Lời nói", "slide": "Slide", "both": "Kết hợp"}
TEXT_FIELDS = {"speech": ("asr_text",), "slide": ("ocr_text",), "both": ("asr_text", "ocr_text")}


# ---------------------------------------------------------------- judging

def overlap_seconds(start: float, end: float, answer_start: float, answer_end: float) -> float:
    return max(0.0, min(end, answer_end) - max(start, answer_start))


def is_relevant(result: dict, answer: dict, rule: str, threshold: float) -> bool:
    if result["video_id"] != answer["video_id"]:
        return False
    start, end = float(result["start"]), float(result["end"])
    a_start, a_end = answer["start"], answer["end"]
    inter = overlap_seconds(start, end, a_start, a_end)
    if rule == "any_overlap":
        return inter > threshold
    if rule == "overlap_over_shorter":
        return inter > 0 and inter / min(end - start, a_end - a_start) >= threshold
    if rule == "overlap_over_segment":
        return inter > 0 and inter / (end - start) >= threshold
    raise ValueError(f"Unknown relevance rule: {rule}")


def playback_point(result: dict, pre_roll: float) -> int:
    return max(0, math.floor(float(result["start"]) - pre_roll))


def playback_on_time(result: dict, answer: dict, protocol: dict) -> bool:
    playback = protocol["playback"]
    point = playback_point(result, playback["pre_roll_seconds"])
    return (result["video_id"] == answer["video_id"]
            and answer["start"] - playback["early_tolerance_seconds"] <= point < answer["end"])


def judge(result: dict, answers: list[dict], rule: str, threshold: float) -> dict | None:
    """Return the first answer interval this result satisfies, or None."""
    return next((answer for answer in answers if is_relevant(result, answer, rule, threshold)), None)


def first_hit_rank(results: list[dict], answers: list[dict], rule: str, threshold: float, k: int) -> int | None:
    for rank, result in enumerate(results[:k], 1):
        if judge(result, answers, rule, threshold):
            return rank
    return None


def query_metrics(results: list[dict], answers: list[dict], protocol: dict, rule: str, threshold: float) -> dict:
    rank = first_hit_rank(results, answers, rule, threshold, protocol["mrr_k"])
    row = {f"success@{k}": int(rank is not None and rank <= k) for k in protocol["success_k"]}
    row[f"rr@{protocol['mrr_k']}"] = 0.0 if rank is None else 1.0 / rank
    row["first_hit_rank"] = rank
    return row


# ---------------------------------------------------------------- statistics

def bootstrap_ci(values, samples: int, seed: int, confidence: float):
    values = np.asarray(values, dtype=float)
    if values.size == 0:
        return (math.nan, math.nan)
    rng = np.random.default_rng(seed)
    means = values[rng.integers(0, values.size, size=(samples, values.size))].mean(axis=1)
    tail = (1 - confidence) / 2 * 100
    return (float(np.percentile(means, tail)), float(np.percentile(means, 100 - tail)))


def percentile(values, q):
    return float(np.percentile(np.asarray(values, dtype=float), q)) if values else math.nan


# ---------------------------------------------------------------- data

def load_answers(csv_path: Path) -> tuple[list[dict], dict]:
    rows = read_csv(csv_path.read_text(encoding="utf-8-sig"))
    queries, answers = [], {}
    for row in rows:
        query_id = row["query_id"].strip()
        if query_id not in answers:
            answers[query_id] = []
            queries.append({"query_id": query_id, "query": row["query"], "query_type": row["query_type"],
                            "evidence_source": row["evidence_source"]})
        answers[query_id].append({"video_id": row["video_id"], "start": float(row["start_seconds"]),
                                  "end": float(row["end_seconds"])})
    for query in queries:
        longest = max(answer["end"] - answer["start"] for answer in answers[query["query_id"]])
        query["answer_seconds"] = longest
    return queries, answers


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def tokens(text: str) -> set[str]:
    text = unicodedata.normalize("NFC", text or "").casefold()
    return {token for token in re.findall(r"\w+", text) if len(token) > 1}


def text_of(row: dict, mode: str) -> str:
    return " ".join(row.get(field) or "" for field in TEXT_FIELDS[mode])


# ---------------------------------------------------------------- run

def suggest_error(method: str, mode: str, query: str, gold_rows: list[dict], gold_rank_full: int | None, mrr_k: int) -> str:
    """Automatic hint only. A person must confirm the final error category."""
    if not gold_rows:
        return "chia_doan: không có đoạn nào đủ giao với đáp án"
    query_tokens = tokens(query)
    coverage = {name: len(query_tokens & set().union(*(tokens(text_of(row, name)) for row in gold_rows)))
                for name in ("speech", "slide")}
    searched = coverage["speech"] + coverage["slide"] if mode == "both" else coverage[mode]
    if method == "tfidf" and query_tokens and searched == 0:
        if mode == "speech" and coverage["slide"] > 0:
            return "asr_hoac_tu_vung: từ truy vấn có trên slide nhưng không có trong lời ASR của đoạn đúng"
        return "tu_vung: đoạn đúng không chứa từ nào của truy vấn"
    if gold_rank_full is None:
        return "xep_hang: đoạn đúng có điểm 0 hoặc bị loại"
    if gold_rank_full <= mrr_k:
        return f"xep_hang_gan: đoạn đúng đứng hạng {gold_rank_full} trước khi lọc trùng"
    return f"xep_hang: đoạn đúng tốt nhất đứng hạng {gold_rank_full}"


def evaluate(retrievers: dict, queries: list[dict], answers: dict, protocol: dict, modes=MODES,
             clock=perf_counter) -> dict:
    """Run every method x mode. Retrievers need .records and .search(query, mode, top_k, deduplicate=)."""
    relevance = protocol["relevance"]
    rules = [{"name": "main", **relevance}, *protocol["sensitivity_rules"]]
    predictions, per_query, errors, timings = [], [], [], {}
    for method, retriever in retrievers.items():
        for mode in modes:
            config_key = f"{method}/{mode}"
            for query in queries[:protocol["timing"]["warmup_queries"]]:
                retriever.search(query["query"], mode=mode, top_k=protocol["top_k_retrieve"],
                                 deduplicate=protocol["deduplicate"])
            latencies = []
            for query in queries:
                runs, results = [], None
                for _ in range(protocol["timing"]["repeats"]):
                    started = clock()
                    results = retriever.search(query["query"], mode=mode, top_k=protocol["top_k_retrieve"],
                                               deduplicate=protocol["deduplicate"])
                    runs.append((clock() - started) * 1000)
                latency = statistics.median(runs)
                latencies.append(latency)
                gold = answers[query["query_id"]]
                row = {"query_id": query["query_id"], "method": method, "mode": mode,
                       "query_type": query["query_type"], "evidence_source": query["evidence_source"],
                       "long_answer": int(query["answer_seconds"] > protocol["long_answer_seconds"]),
                       "returned": len(results), "latency_ms": round(latency, 3)}
                for rule in rules:
                    metrics = query_metrics(results, gold, protocol, rule["rule"], rule["threshold"])
                    prefix = "" if rule["name"] == "main" else f"{rule['name']}:"
                    row.update({prefix + key: value for key, value in metrics.items()})
                first_hit = next((r for r in results if judge(r, gold, relevance["rule"], relevance["threshold"])), None)
                if first_hit is not None:
                    answer = judge(first_hit, gold, relevance["rule"], relevance["threshold"])
                    point = playback_point(first_hit, protocol["playback"]["pre_roll_seconds"])
                    row["playback_on_time"] = int(playback_on_time(first_hit, answer, protocol))
                    row["playback_offset_seconds"] = round(point - answer["start"], 3)
                else:
                    row["playback_on_time"], row["playback_offset_seconds"] = 0, None
                full = retriever.search(query["query"], mode=mode, top_k=max(1, len(retriever.records)), deduplicate=False)
                gold_rank_full = first_hit_rank(full, gold, relevance["rule"], relevance["threshold"], len(full))
                row["gold_rank_without_dedup"] = gold_rank_full
                per_query.append(row)
                for rank, result in enumerate(results, 1):
                    answer = judge(result, gold, relevance["rule"], relevance["threshold"])
                    predictions.append({"query_id": query["query_id"], "query": query["query"], "method": method,
                        "mode": mode, "rank": rank, "segment_id": result["segment_id"], "video_id": result["video_id"],
                        "start": result["start"], "end": result["end"],
                        "playback_start": playback_point(result, protocol["playback"]["pre_roll_seconds"]),
                        "score": round(float(result["score"]), 6),
                        "score_speech": round(float(result.get("score_speech", math.nan)), 6),
                        "score_slide": round(float(result.get("score_slide", math.nan)), 6),
                        "relevant": int(answer is not None),
                        "playback_on_time": int(answer is not None and playback_on_time(result, answer, protocol)),
                        "latency_ms": round(latency, 3)})
                if not row["success@5"]:
                    gold_rows = [record for record in retriever.records
                                 if judge(record, gold, relevance["rule"], relevance["threshold"])]
                    top = results[0] if results else None
                    errors.append({"query_id": query["query_id"], "query": query["query"], "method": method,
                        "mode": mode, "query_type": query["query_type"], "long_answer": row["long_answer"],
                        "answer": "; ".join(f"{a['video_id']} {a['start']:.0f}-{a['end']:.0f}" for a in gold),
                        "top1": "" if top is None else f"{top['video_id']} {float(top['start']):.0f}-{float(top['end']):.0f}",
                        "top1_text": "" if top is None else " ".join(text_of(top, mode).split())[:200],
                        "gold_rank_without_dedup": gold_rank_full,
                        "goi_y_tu_dong": suggest_error(method, mode, query["query"], gold_rows, gold_rank_full, protocol["mrr_k"]),
                        "loai_loi_nguoi_xac_nhan": "", "ghi_chu": ""})
            timings[config_key] = {"median_ms": round(percentile(latencies, 50), 3),
                                   "p95_ms": round(percentile(latencies, 95), 3)}
    return {"predictions": predictions, "per_query": per_query, "errors": errors, "timings": timings}


SUBSETS = {
    "all": lambda row: True,
    "short_answer": lambda row: not row["long_answer"],
    "keyword": lambda row: row["query_type"] == "keyword",
    "paraphrase": lambda row: row["query_type"] == "paraphrase",
}


def aggregate(per_query: list[dict], timings: dict, protocol: dict) -> list[dict]:
    boot = protocol["bootstrap"]
    rr_key, metrics = f"rr@{protocol['mrr_k']}", []
    configs = list(dict.fromkeys((row["method"], row["mode"]) for row in per_query))
    for method, mode in configs:
        for subset, keep in SUBSETS.items():
            rows = [row for row in per_query if row["method"] == method and row["mode"] == mode and keep(row)]
            if not rows:
                continue
            out = {"method": method, "mode": mode, "subset": subset, "queries": len(rows)}
            for k in protocol["success_k"]:
                out[f"success@{k}"] = round(statistics.mean(row[f"success@{k}"] for row in rows), 4)
            out[f"mrr@{protocol['mrr_k']}"] = round(statistics.mean(row[rr_key] for row in rows), 4)
            low, high = bootstrap_ci([row["success@5"] for row in rows], boot["samples"], boot["seed"], boot["confidence"])
            out["success@5_ci"] = f"{low:.2f}-{high:.2f}"
            low, high = bootstrap_ci([row[rr_key] for row in rows], boot["samples"], boot["seed"], boot["confidence"])
            out[f"mrr@{protocol['mrr_k']}_ci"] = f"{low:.2f}-{high:.2f}"
            for rule in protocol["sensitivity_rules"]:
                out[f"{rule['name']}:success@5"] = round(statistics.mean(row[f"{rule['name']}:success@5"] for row in rows), 4)
            hits = [row for row in rows if row["first_hit_rank"] is not None]
            out["playback_on_time_rate"] = round(statistics.mean(row["playback_on_time"] for row in hits), 4) if hits else None
            out["playback_offset_median_s"] = (round(statistics.median(row["playback_offset_seconds"] for row in hits), 1)
                                               if hits else None)
            if subset == "all":
                out.update({"latency_median_ms": timings[f"{method}/{mode}"]["median_ms"],
                            "latency_p95_ms": timings[f"{method}/{mode}"]["p95_ms"]})
            metrics.append(out)
    return metrics


def paired_comparison(per_query: list[dict], protocol: dict) -> list[dict]:
    """E5 minus TF-IDF per mode on the same queries (reciprocal rank)."""
    rr_key, boot, comparisons = f"rr@{protocol['mrr_k']}", protocol["bootstrap"], []
    for mode in MODES:
        by_method = {method: {row["query_id"]: row[rr_key] for row in per_query
                              if row["method"] == method and row["mode"] == mode} for method in METHODS}
        shared = sorted(set(by_method["tfidf"]) & set(by_method["e5"]))
        if not shared:
            continue
        diffs = [by_method["e5"][q] - by_method["tfidf"][q] for q in shared]
        low, high = bootstrap_ci(diffs, boot["samples"], boot["seed"], boot["confidence"])
        comparisons.append({"mode": mode, "queries": len(shared), "mean_rr_difference_e5_minus_tfidf": round(statistics.mean(diffs), 4),
            "ci": f"{low:.2f}-{high:.2f}", "e5_better": sum(d > 0 for d in diffs),
            "tfidf_better": sum(d < 0 for d in diffs), "ties": sum(d == 0 for d in diffs)})
    return comparisons


# ---------------------------------------------------------------- output

def write_csv(path: Path, rows: list[dict]) -> None:
    fields = list(dict.fromkeys(key for row in rows for key in row)) or ["empty"]
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def report_markdown(summary: dict, metrics: list[dict], comparisons: list[dict], errors: list[dict], protocol: dict) -> str:
    k = protocol["mrr_k"]
    lines = [f"# Kết quả đánh giá {summary['eval_id']}", "",
             f"Bộ câu hỏi: `{summary['queries_csv']}` ({summary['query_count']} câu). "
             f"Quy tắc đúng: cùng video và phần giao ≥ {protocol['relevance']['threshold']:.0%} khoảng ngắn hơn "
             f"(đoạn hoặc đáp án). Lấy top {protocol['top_k_retrieve']}, có lọc trùng như demo.", ""]
    if summary.get("review_mode") == "joint_session":
        lines += ["Hai thành viên cùng duyệt bản nháp do Claude soạn trong một buổi. Không có vòng kiểm tra chéo độc lập.", ""]
    if summary.get("unreviewed_labels"):
        lines += ["**Cảnh báo: nhãn chưa được nhóm xác nhận đủ. Kết quả chỉ dùng để thử.**", ""]
    for subset, title in (("all", "Toàn bộ câu hỏi"), ("short_answer", f"Chỉ câu có đáp án ≤ {protocol['long_answer_seconds']} giây"),
                          ("keyword", "Câu từ khóa"), ("paraphrase", "Câu diễn đạt lại")):
        rows = [row for row in metrics if row["subset"] == subset]
        if not rows:
            continue
        lines += [f"## {title}", "", f"| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@{k} (KTC 95%) | Phát đúng mốc |",
                  "|---|---|---:|---:|---:|---:|---:|"]
        for row in rows:
            playback = "—" if row["playback_on_time_rate"] is None else f"{row['playback_on_time_rate']:.0%}"
            lines.append(f"| {METHOD_NAMES[row['method']]} | {MODE_NAMES[row['mode']]} | {row['queries']} | {row['success@1']:.2f} | "
                         f"{row['success@5']:.2f} ({row['success@5_ci']}) | {row[f'mrr@{k}']:.2f} ({row[f'mrr@{k}_ci']}) | {playback} |")
        lines.append("")
    lines += ["## Thời gian truy vấn (đã nạp mô hình và chỉ mục)", "", "| Phương pháp | Nguồn | Trung vị (ms) | p95 (ms) |", "|---|---|---:|---:|"]
    for row in (r for r in metrics if r["subset"] == "all"):
        lines.append(f"| {METHOD_NAMES[row['method']]} | {MODE_NAMES[row['mode']]} | {row['latency_median_ms']:.1f} | {row['latency_p95_ms']:.1f} |")
    lines += ["", f"## So sánh cặp E5 − TF-IDF (theo reciprocal rank)", "",
              "| Nguồn | Chênh lệch trung bình (KTC 95%) | E5 tốt hơn | TF-IDF tốt hơn | Hòa |", "|---|---:|---:|---:|---:|"]
    for row in comparisons:
        lines.append(f"| {MODE_NAMES[row['mode']]} | {row['mean_rr_difference_e5_minus_tfidf']:+.2f} ({row['ci']}) | "
                     f"{row['e5_better']} | {row['tfidf_better']} | {row['ties']} |")
    lines += ["", "## Độ nhạy theo quy tắc chấm", "", "| Phương pháp | Nguồn | Success@5 chính | Giao bất kỳ | Đoạn nằm ≥80% trong đáp án |",
              "|---|---|---:|---:|---:|"]
    for row in (r for r in metrics if r["subset"] == "all"):
        lines.append(f"| {METHOD_NAMES[row['method']]} | {MODE_NAMES[row['mode']]} | {row['success@5']:.2f} | "
                     f"{row['any_overlap:success@5']:.2f} | {row['strict_segment_inside:success@5']:.2f} |")
    lines += ["", f"## Câu trượt top 5: {len(errors)} lượt", "",
              "Chi tiết ở `pilot_errors.csv`. Cột `goi_y_tu_dong` chỉ là gợi ý; nhóm cần điền `loai_loi_nguoi_xac_nhan`.", "",
              "Với 20 câu, khoảng tin cậy rất rộng. Đây là tập development nên không dùng để kết luận chất lượng cuối cùng."]
    return "\n".join(lines) + "\n"


def default_retrievers(methods, tfidf_index: Path, e5_index: Path, model_dir: Path | None, root: Path = ROOT) -> dict:
    retrievers = {}
    if "tfidf" in methods:
        from tfidf_retriever import TFIDFRetriever
        retrievers["tfidf"] = TFIDFRetriever(tfidf_index, root=root)
    if "e5" in methods:
        from semantic_retriever import SemanticRetriever
        retrievers["e5"] = SemanticRetriever(e5_index, model_dir=model_dir, root=root)
    return retrievers


def main(argv=None, *, retriever_factory=default_retrievers) -> Path:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT,
                        help="Project folder whose data/, processed/ and index/ are evaluated (default: this one)")
    parser.add_argument("--eval-id", required=True, help="New ID, e.g. EVAL-pilot4-001")
    parser.add_argument("--queries", type=Path, default=ROOT / "data/pilots/queries_dev.csv")
    parser.add_argument("--reviews", type=Path, default=ROOT / "data/pilots/queries_dev_reviews.json")
    parser.add_argument("--protocol", type=Path, default=ROOT / "config/eval_pilot.json")
    parser.add_argument("--tfidf-index", type=Path, help="Default: indexes.tfidf of <root>/config/app_pilot.json")
    parser.add_argument("--e5-index", type=Path, help="Default: indexes.e5 of <root>/config/app_pilot.json")
    parser.add_argument("--model-dir", type=Path, help="E5 model folder on this machine, if it moved since indexing")
    parser.add_argument("--methods", nargs="+", choices=METHODS, default=list(METHODS))
    parser.add_argument("--modes", nargs="+", choices=MODES, default=list(MODES))
    parser.add_argument("--output-root", type=Path, default=ROOT / "results/evaluation")
    parser.add_argument("--metadata", type=Path, help="Default: <root>/data/pilots/metadata.csv")
    parser.add_argument("--allow-unreviewed", action="store_true", help="Run on labels without full team review (marked in outputs)")
    args = parser.parse_args(argv)
    args.root = args.root.resolve()
    app = json.loads((args.root / "config/app_pilot.json").read_text(encoding="utf-8"))
    args.tfidf_index = args.tfidf_index or args.root / app["indexes"]["tfidf"]
    args.e5_index = args.e5_index or args.root / app["indexes"]["e5"]
    args.metadata = args.metadata or args.root / "data/pilots/metadata.csv"

    if not re.fullmatch(r"[A-Za-z0-9._-]+", args.eval_id):
        parser.error("eval-id may contain only letters, digits, dot, dash and underscore")
    output = args.output_root / args.eval_id
    if output.exists():
        parser.error(f"{output} already exists; choose a new eval-id")
    protocol = json.loads(args.protocol.read_text(encoding="utf-8"))
    queries, answers = load_answers(args.queries)
    with args.metadata.open(encoding="utf-8-sig", newline="") as stream:
        durations = {row["video_id"]: float(row["duration_seconds"]) for row in csv.DictReader(stream)}
    payload = json.loads(args.reviews.read_text(encoding="utf-8-sig")) if args.reviews and args.reviews.exists() else {}
    rows = read_csv(args.queries.read_text(encoding="utf-8-sig"))
    # A test set covers only some lectures: require questions just for the videos it names.
    durations = {video_id: value for video_id, value in durations.items() if video_id in {row["video_id"] for row in rows}}
    readiness = validate_export(args.queries, payload, durations, expected_queries=len(queries))
    if not readiness["ready_for_evaluation"] and not args.allow_unreviewed:
        parser.error("Labels are not ready: " + json.dumps(readiness["issues"][:5], ensure_ascii=False))

    started = perf_counter()
    retrievers = retriever_factory(args.methods, args.tfidf_index, args.e5_index, args.model_dir, args.root)
    load_seconds = perf_counter() - started
    run = evaluate(retrievers, queries, answers, protocol, modes=args.modes)
    metrics = aggregate(run["per_query"], run["timings"], protocol)
    comparisons = paired_comparison(run["per_query"], protocol) if len(retrievers) == 2 else []

    summary = {"eval_id": args.eval_id,
        "created_at": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"),
        "queries_csv": str(args.queries.relative_to(ROOT) if args.queries.is_relative_to(ROOT) else args.queries),
        "queries_sha256": sha256(args.queries), "query_count": len(queries), "project_root": str(args.root),
        "unreviewed_labels": not readiness["ready_for_evaluation"],
        "review_mode": readiness.get("review_mode", "cross_review" if readiness["ready_for_evaluation"] else "unreviewed"),
        "protocol": protocol, "protocol_sha256": sha256(args.protocol),
        "indexes": {method: {"index_id": retriever.metadata.get("index_id"), "documents": len(retriever.records)}
                    for method, retriever in retrievers.items()},
        "index_and_model_load_seconds": round(load_seconds, 3), "timings": run["timings"],
        "paired_comparison": comparisons, "metrics": metrics}
    output.mkdir(parents=True)
    write_csv(output / "pilot_predictions.csv", run["predictions"])
    write_csv(output / "pilot_per_query.csv", run["per_query"])
    write_csv(output / "pilot_metrics.csv", metrics)
    write_csv(output / "pilot_errors.csv", run["errors"])
    (output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    (output / "BAO_CAO_DANH_GIA.md").write_text(report_markdown(summary, metrics, comparisons, run["errors"], protocol), encoding="utf-8")
    print(f"Saved evaluation to {output}")
    return output


if __name__ == "__main__":
    main()
