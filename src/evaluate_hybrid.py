"""Evaluate TF-IDF, E5 and their RRF fusion with the locked protocol of evaluate.py.

--scope all      search every indexed lecture (same as evaluate.py)
--scope lecture  search only the lecture holding each query's answer, i.e. a learner
                 who picked the right lecture in the demo filter

Every other argument goes to evaluate.py unchanged (--root, --eval-id, --queries,
--reviews, --modes, --allow-unreviewed, ...). The output folder gets the usual files
plus paired_hybrid.json and a paired-comparison section in BAO_CAO_DANH_GIA.md.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
import statistics
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate as ev  # noqa: E402
from hybrid_retriever import RRF_CONFIG, HybridRetriever, LectureScoped, e5_model_dir  # noqa: E402

METHOD_LABEL = "Lai RRF (TF-IDF + E5)"
PAIRS = (("rrf", "tfidf"), ("rrf", "e5"), ("e5", "tfidf"))


def query_videos(queries_csv: Path) -> dict[str, list[str]]:
    queries, answers = ev.load_answers(queries_csv)
    out = {}
    for query in queries:
        videos = sorted({answer["video_id"] for answer in answers[query["query_id"]]})
        if out.get(query["query"], videos) != videos:
            raise ValueError(f"Same question text with different answer lectures: {query['query']}")
        out[query["query"]] = videos
    return out


def paired(per_query_csv: Path, protocol: dict) -> list[dict]:
    with per_query_csv.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    boot, rr_key = protocol["bootstrap"], f"rr@{protocol['mrr_k']}"
    out = []
    for mode in ev.MODES:
        for first, second in PAIRS:
            values = {method: {row["query_id"]: row for row in rows if row["method"] == method and row["mode"] == mode}
                      for method in (first, second)}
            shared = sorted(set(values[first]) & set(values[second]))
            if not shared:
                continue
            item = {"mode": mode, "pair": f"{first}-{second}", "queries": len(shared)}
            for metric in (rr_key, "success@5"):
                diffs = [float(values[first][q][metric]) - float(values[second][q][metric]) for q in shared]
                low, high = ev.bootstrap_ci(diffs, boot["samples"], boot["seed"], boot["confidence"])
                item[metric] = {"mean_difference": round(statistics.mean(diffs), 4), "ci": [round(low, 4), round(high, 4)],
                                "first_better": sum(d > 0 for d in diffs), "second_better": sum(d < 0 for d in diffs),
                                "ties": sum(d == 0 for d in diffs)}
            out.append(item)
    return out


def paired_markdown(comparisons: list[dict], protocol: dict, scope: str, k: int) -> str:
    names = {**ev.METHOD_NAMES}
    rr_key = f"rr@{protocol['mrr_k']}"
    lines = ["", f"## Phạm vi tìm: {'chỉ trong bài chứa đáp án' if scope == 'lecture' else 'toàn bộ các bài'}", "",
             f"Phương pháp lai: Reciprocal Rank Fusion, k = {k} (giá trị của bài báo gốc, chốt trước khi chạy, không dò).", "",
             "## So sánh cặp trên cùng câu hỏi (bootstrap theo câu)", "",
             f"| Nguồn | Cặp | Chênh MRR@{protocol['mrr_k']} (KTC 95%) | Chênh Success@5 (KTC 95%) | Trước tốt hơn | Sau tốt hơn | Hòa |",
             "|---|---|---:|---:|---:|---:|---:|"]
    for row in comparisons:
        first, second = row["pair"].split("-")
        rr, s5 = row[rr_key], row["success@5"]
        lines.append(f"| {ev.MODE_NAMES[row['mode']]} | {names[first]} − {names[second]} | "
                     f"{rr['mean_difference']:+.3f} ({rr['ci'][0]:+.2f} đến {rr['ci'][1]:+.2f}) | "
                     f"{s5['mean_difference']:+.3f} ({s5['ci'][0]:+.2f} đến {s5['ci'][1]:+.2f}) | "
                     f"{rr['first_better']} | {rr['second_better']} | {rr['ties']} |")
    lines += ["", "Khoảng tin cậy chứa 0 nghĩa là chưa đủ bằng chứng để nói phương pháp nào tốt hơn."]
    return "\n".join(lines) + "\n"


def main(argv=None) -> Path:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--scope", choices=("all", "lecture"), default="all")
    parser.add_argument("--queries", type=Path, default=ev.ROOT / "data/pilots/queries_dev.csv")
    parser.add_argument("--protocol", type=Path, default=ev.ROOT / "config/eval_pilot.json")
    args, rest = parser.parse_known_args(argv)
    rest += ["--queries", str(args.queries), "--protocol", str(args.protocol)]
    protocol = json.loads(args.protocol.read_text(encoding="utf-8"))
    rrf_config = json.loads(RRF_CONFIG.read_text(encoding="utf-8"))
    ev.METHOD_NAMES["rrf"] = METHOD_LABEL
    videos = query_videos(args.queries) if args.scope == "lecture" else None

    def factory(methods, tfidf_index, e5_index, model_dir, root):
        base = ev.default_retrievers(("tfidf", "e5"), tfidf_index, e5_index, e5_model_dir(e5_index, model_dir), root)
        retrievers = {method: base[method] for method in methods}
        retrievers["rrf"] = HybridRetriever(base["tfidf"], base["e5"], k=rrf_config["k"])
        if videos is not None:
            retrievers = {method: LectureScoped(retriever, videos) for method, retriever in retrievers.items()}
        return retrievers

    output = ev.main(rest, retriever_factory=factory)
    comparisons = paired(output / "pilot_per_query.csv", protocol)
    (output / "paired_hybrid.json").write_text(json.dumps(
        {"scope": args.scope, "rrf_config": rrf_config,
         "rrf_config_sha256": hashlib.sha256(RRF_CONFIG.read_bytes()).hexdigest(),
         "comparisons": comparisons}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary_path = output / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    summary.update({"scope": args.scope, "rrf_k": rrf_config["k"], "paired_hybrid": comparisons})
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    report = output / "BAO_CAO_DANH_GIA.md"
    report.write_text(report.read_text(encoding="utf-8") + paired_markdown(comparisons, protocol, args.scope, rrf_config["k"]),
                      encoding="utf-8")
    print(f"Added hybrid comparisons to {output}")
    return output


if __name__ == "__main__":
    main()
