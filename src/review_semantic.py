"""Validate E5 vectors and run the frozen smoke queries beside the TF-IDF baseline."""
from __future__ import annotations

import argparse
import copy
import hashlib
import html
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import sys
from time import perf_counter
from urllib.parse import unquote, urlsplit

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from segment_data import ROOT, normalize_text
from semantic_retriever import DEFAULT_INDEX, SemanticRetriever, read_json, sha256
from tfidf_retriever import TFIDFRetriever
from transcribe import save_json

REQUIRED_RESULT_FIELDS = ("segment_id", "video_id", "start", "end", "score", "score_speech", "score_slide",
                          "asr_text", "ocr_text", "thumbnail", "video_path", "title", "corpus_id", "index_id")


def rel(path, folder):
    return html.escape(os.path.relpath(path, folder).replace("\\", "/"), quote=True)


def reference_encoder_check(retriever, query_text, query_vector):
    from sentence_transformers import SentenceTransformer
    reference = SentenceTransformer(str(retriever.encoder.model_dir), device="cpu", local_files_only=True,
        model_kwargs={"attn_implementation": "eager"})
    assert reference.max_seq_length == 512
    longest = max(range(len(retriever.records)), key=lambda index: len(retriever.records[index]["ocr_text"]))
    texts = ["passage: " + normalize_text(retriever.records[0]["asr_text"]),
             "passage: " + normalize_text(retriever.records[longest]["ocr_text"]),
             "query: " + normalize_text(query_text)]
    expected = reference.encode(texts, normalize_embeddings=True, show_progress_bar=False,
                                convert_to_numpy=True, batch_size=3)
    actual = np.stack([retriever.matrices["speech"][0], retriever.matrices["slide"][longest], query_vector])
    np.testing.assert_allclose(actual, expected, rtol=1e-4, atol=2e-5)
    return {"status": "passed", "reference": "SentenceTransformer local pinned model, eager attention, normalize_embeddings=True",
            "sample_count": 3, "sample_types": ["speech_passage", "long_ocr_passage", "query"],
            "max_absolute_vector_difference": float(np.max(np.abs(actual - expected))),
            "sample_texts": texts, "note": "Encoder-equivalence check only, not relevance evaluation."}


def render(folder, retriever, predictions, comparison, summary):
    sections = []
    labels = {"speech": "Lời nói", "slide": "Slide", "both": "Kết hợp"}
    compared = {row["query_id"]: row for row in comparison}
    for entry in predictions:
        comparison_rows = []
        for pair in compared[entry["query_id"]]["modes"]:
            def location(rows):
                return f'{rows[0]["segment_id"]}: {rows[0]["start"]:.0f}–{rows[0]["end"]:.3f}s' if rows else '(Không có từ trùng)'
            comparison_rows.append(f'<tr><td>{labels[pair["mode"]]}</td><td>{html.escape(location(pair["tfidf"]))}</td><td>{html.escape(location(pair["e5"]))}</td></tr>')
        modes = []
        for run in entry["runs"]:
            cards = []
            for row in run["results"]:
                cards.append(f'''<article><h4>#{row['rank']} · {row['segment_id']} · {row['start']:.3f}–{row['end']:.3f}s · cosine {row['score']:.4f}</h4>
<p>ASR {row['score_speech']:.4f} · OCR {row['score_slide']:.4f} · <button data-video="{rel(ROOT/row['video_path'],folder)}" data-start="{row['start']}" data-end="{row['end']}">Phát đoạn</button> · <a href="{rel(ROOT/row['video_path'],folder)}#t={row['start']},{row['end']}">Mở video</a></p>
<div class="result"><img loading="lazy" src="{rel(ROOT/row['thumbnail'],folder)}" alt="Ảnh trong đoạn kết quả"><div><h5>ASR gốc</h5><pre>{html.escape(row['asr_text']) or '(Rỗng)'}</pre><h5>OCR gốc</h5><pre>{html.escape(row['ocr_text']) or '(Rỗng)'}</pre></div></div>
<details><summary>Bằng chứng và nguồn</summary><p>{html.escape(row['title'])} · trạng thái slide: {html.escape(', '.join(row['ocr_state_ids']))}</p><p>Corpus <code>{row['corpus_id']}</code></p><p><a href="{rel(ROOT/f"results/ocr/{row['video_id']}/review.html",folder)}">Ảnh/chữ OCR</a> · <a href="{rel(ROOT/f"processed/transcripts/{row['video_id']}.json",folder)}">ASR JSON</a></p></details></article>''')
            opened = " open" if run["mode"] == "both" else ""
            modes.append(f'<details class="mode"{opened}><summary>E5 · {labels[run["mode"]]} · {len(run["results"])} kết quả · {run["query_ms"]:.2f} ms</summary>{"".join(cards) or "<p>Không có kết quả vượt ngưỡng chính sách.</p>"}</details>')
        kind = "Từ khóa" if entry["query_type"] == "keyword" else "Diễn đạt lại"
        sections.append(f'''<section><h2>{entry['query_id']} · {kind}</h2><h3>{html.escape(entry['query'])}</h3>
<table><thead><tr><th>Chế độ</th><th>TF-IDF: đứng đầu</th><th>E5: đứng đầu</th></tr></thead><tbody>{''.join(comparison_rows)}</tbody></table>{''.join(modes)}</section>''')
    page = '''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>E5 và TF-IDF — pilot v01</title>
<style>body{font:16px/1.55 system-ui,sans-serif;max-width:1350px;margin:24px auto;padding:0 18px;background:#f4f6f9;color:#172333}section,.intro{background:white;border:1px solid #d7e0ec;border-radius:10px;margin:22px 0;padding:18px}h1{font-size:28px}h2{font-size:20px}h3{font-size:18px}h4,h5{margin:10px 0}pre{font:14px/1.55 system-ui;white-space:pre-wrap;overflow-wrap:anywhere;max-height:260px;overflow:auto}.mode{margin:14px 0;padding:10px;border:1px solid #d9e1ec;border-radius:6px}summary{font-weight:600;cursor:pointer}article{border-top:1px solid #d9e1ec;padding:12px 0}.result{display:grid;grid-template-columns:300px 1fr;gap:18px}img{width:100%;height:auto}a{color:#1a5ba5}button{background:#225d9f;color:white;border:0;border-radius:5px;padding:7px 12px;cursor:pointer;font:inherit}.notice{padding:10px;background:#fff5dc;border-left:4px solid #c58c1e}code{overflow-wrap:anywhere}video{width:min(100%,820px);max-height:460px;background:#101623}table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;border:1px solid #d7e0ec;padding:8px}@media(max-width:780px){.result{grid-template-columns:1fr}table{font-size:12px}}</style></head><body>'''
    page += f'''<h1>E5 + cosine — đối chiếu với TF-IDF</h1><div class="intro"><p>Cùng {len(retriever.records)} đoạn, cùng 12 truy vấn thử, cùng trọng số 0.5 ASR + 0.5 OCR và quy tắc lọc lặp/chồng lấn. E5 dùng vector 384 chiều, tiền tố query:/passage:, không cắt đoạn nào.</p>
<p class="notice">Chưa có nhãn đáp án hoặc chấm độ liên quan. Thứ hạng thay đổi chưa chứng minh E5 tốt hơn; cosine cao không phải xác suất đúng và không so trực tiếp giá trị điểm E5 với TF-IDF. E5 vẫn có thể trả đoạn gần nhất cho câu không có đáp án. ASR chưa được cải thiện trong bước này.</p>
<p><a href="predictions.json">E5 đủ ba chế độ</a> · <a href="comparison.json">Đối chiếu top 5</a> · <a href="validation.json">Kiểm tra</a> · <a href="summary.json">Tổng hợp</a> · <a href="{rel(ROOT/'results/tfidf/TFIDF-v01-001/review.html',folder)}">Trang TF-IDF baseline</a></p>
<p>Nạp chỉ mục/mô hình: {summary['index_model_load_ms']:.2f} ms, gồm kiểm tra hash và import backend khi cần. Trung vị query sau nạp/làm nóng: {summary['query_ms_p50']:.2f} ms trong một lượt nhỏ; chưa là benchmark lặp nhiều lần.</p>
<video id="player" controls preload="none"></video><p id="play-status">Chọn “Phát đoạn” ở kết quả.</p></div>{''.join(sections)}
<script>const player=document.getElementById('player');let endTime=null;
document.querySelectorAll('button[data-start]').forEach(button=>button.addEventListener('click',()=>{{
 const target=button.dataset.video,start=Number(button.dataset.start);endTime=Number(button.dataset.end);
 const seek=()=>{{player.currentTime=start;player.play().catch(()=>{{}});}};
 if(player.getAttribute('src')!==target){{player.setAttribute('src',target);player.addEventListener('loadedmetadata',seek,{{once:true}});player.load();}}
 else if(player.readyState>=1)seek();else player.addEventListener('loadedmetadata',seek,{{once:true}});
 document.getElementById('play-status').textContent=`Đang phát ${{start.toFixed(3)}}–${{endTime.toFixed(3)}} giây.`;
 player.scrollIntoView({{behavior:'smooth',block:'center'}});
}}));player.addEventListener('timeupdate',()=>{{if(endTime!==null&&player.currentTime>=endTime){{player.pause();endTime=null;}}}});</script></body></html>'''
    (folder / "review.html").write_text(page, encoding="utf-8")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
    def handle_starttag(self, tag, attrs):
        self.urls += [value for name, value in attrs if name in ("href", "src", "data-video") and value]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index-dir", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--tfidf-index-dir", type=Path, default=ROOT / "index/tfidf/TFIDF-v01-001")
    parser.add_argument("--tfidf-results", type=Path, default=ROOT / "results/tfidf/TFIDF-v01-001")
    parser.add_argument("--queries", type=Path, default=ROOT / "data/pilots/queries_smoke.json")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results/embeddings/E5-v01-001")
    args = parser.parse_args()
    folder = args.output_dir.resolve()
    if folder.exists() or not folder.is_relative_to(ROOT / "results/embeddings") or folder == ROOT / "results/embeddings":
        parser.error("Use a new results/embeddings/<version> directory; previous results are preserved")
    query_spec = read_json(args.queries)
    queries = query_spec["queries"]
    tfidf_predictions = read_json(args.tfidf_results / "predictions.json")
    tfidf_summary = read_json(args.tfidf_results / "summary.json")
    assert sha256(args.queries) == tfidf_summary["query_file_sha256"]
    assert [row["query_id"] for row in queries] == [row["query_id"] for row in tfidf_predictions["queries"]]
    started = perf_counter()
    retriever = SemanticRetriever(args.index_dir)
    load_ms = (perf_counter() - started) * 1000
    tfidf = TFIDFRetriever(args.tfidf_index_dir)
    assert retriever.metadata["corpora"] == tfidf.metadata["corpora"]
    assert retriever.policy == tfidf.policy
    assert retriever.records == tfidf.records
    audit = read_json(args.index_dir / "token_audit.json")
    for mode, field in (("speech", "asr_text"), ("slide", "ocr_text")):
        nonempty = [row for row in retriever.records if row[field]]
        _, counts = retriever.encoder.prepare([row[field] for row in nonempty], "passage")
        assert counts == [row["token_count"] for row in audit["modalities"][mode] if row["encoded"]]
        assert max(counts) <= 512 and not any(row["truncated"] for row in audit["modalities"][mode])
    positions = {row["segment_id"]: index for index, row in enumerate(retriever.records)}
    predictions, latencies, comparison, query_vectors = [], [], [], {}
    checked_scores = 0
    for query, tfidf_entry in zip(queries, tfidf_predictions["queries"]):
        print(f"Checking {query['query_id']}...", flush=True)
        encoded, counts = retriever.encoder.encode([query["query"]], kind="query")
        query_vectors[query["query_id"]] = encoded[0]
        manual = {mode: cosine_similarity(encoded.astype(np.float64), matrix.astype(np.float64)).ravel()
                  for mode, matrix in retriever.matrices.items()}
        weights = retriever.policy["weights"]
        runs, pairs = [], []
        for mode, tfidf_run in zip(("speech", "slide", "both"), tfidf_entry["runs"]):
            assert tfidf_run["mode"] == mode and query["query"] == tfidf_entry["query"]
            raw = retriever.search(query["query"], mode, len(positions), deduplicate=False)
            expected = weights["speech"] * manual["speech"] + weights["slide"] * manual["slide"] if mode == "both" else manual[mode]
            for result in raw:
                assert abs(result["score"] - expected[positions[result["segment_id"]]]) < 2e-6
                checked_scores += 1
            assert len(raw) == int(np.count_nonzero(expected > retriever.policy["minimum_score_exclusive"]))
            started = perf_counter()
            results = retriever.search(query["query"], mode, 5)
            elapsed = (perf_counter() - started) * 1000
            latencies.append(elapsed)
            for result in results:
                assert set(REQUIRED_RESULT_FIELDS).issubset(result)
                original = retriever.records[positions[result["segment_id"]]]
                assert all(result[field] == original[field] for field in ("video_id", "start", "end", "thumbnail", "asr_text", "ocr_text", "corpus_id"))
            runs.append({"mode": mode, "query_ms": round(elapsed, 6),
                         "diagnostics": copy.deepcopy(retriever.last_query_info), "results": results})
            location = lambda rows: [{key: row[key] for key in ("segment_id", "start", "end", "score")} for row in rows]
            pairs.append({"mode": mode, "tfidf": location(tfidf_run["results"]), "e5": location(results)})
        predictions.append({**query, "runs": runs})
        comparison.append({**query, "modes": pairs})
    assert retriever.encoder.encode_calls["passage"] == 0
    calls_before = copy.deepcopy(retriever.encoder.encode_calls)
    reloaded = SemanticRetriever(args.index_dir, encoder=retriever.encoder)
    assert reloaded.encoder.encode_calls == calls_before
    for entry in predictions:
        for run in entry["runs"]:
            again = reloaded.search(entry["query"], run["mode"], 5)
            assert [r["segment_id"] for r in again] == [r["segment_id"] for r in run["results"]]
            np.testing.assert_allclose([r["score"] for r in again], [r["score"] for r in run["results"]], atol=1e-6)
    assert reloaded.search(" \n ") == []
    try:
        reloaded.search("alpha " * 600)
    except ValueError as error:
        assert "exceeds 512" in str(error)
    else:
        raise AssertionError("Overlength query was not rejected")
    probes = [{"query": "zzqvxyzzqvunseenlexeme", "mode": mode,
               "results": reloaded.search("zzqvxyzzqvunseenlexeme", mode, 1)} for mode in ("speech", "slide", "both")]
    reference = reference_encoder_check(retriever, queries[9]["query"], query_vectors[queries[9]["query_id"]])
    summary = {"method": "e5_cosine", "index_id": retriever.metadata["index_id"],
        "tfidf_index_id": tfidf.metadata["index_id"], "corpus_ids": {key: value["corpus_id"] for key, value in retriever.metadata["corpora"].items()},
        "query_file_sha256": sha256(args.queries), "query_count": len(queries), "query_mode_runs": len(latencies),
        "nonempty_response_runs": sum(bool(run["results"]) for row in predictions for run in row["runs"]),
        "index_model_load_ms": round(load_ms, 6), "query_ms_p50": round(float(np.percentile(latencies, 50)), 6),
        "query_ms_p95": round(float(np.percentile(latencies, 95)), 6),
        "timing_scope": "One warm run; load includes model/hash and lazy backend imports. Query includes encoding, score, rank, evidence formatting. Not a repeated performance benchmark.",
        "relevance_metrics": None, "human_relevance_review_status": "pending",
        "note": "Same frozen smoke set/policy as TF-IDF. Nonempty results are not an accuracy rate; E5 returns nearest vectors even for nonsense. No tuning on these outcomes."}
    validation = {"status": "passed", "scope": "encoding_cosine_persistence_shared_input_contract",
        "index_id": retriever.metadata["index_id"], "shared_corpus_rows_and_policy_match_tfidf": True,
        "passage_token_audit": "passed_no_truncation", "matrix_l2_checks": "passed",
        "raw_scores_checked_against_float64_sklearn_cosine": checked_scores,
        "encoder_reference": reference, "reload_predictions_equal_within_tolerance": True,
        "corpus_encoding_calls_during_load_and_search": retriever.encoder.encode_calls["passage"],
        "empty_query_check": "passed", "overlength_query_check": "passed_rejected",
        "shared_result_fields": list(REQUIRED_RESULT_FIELDS), "relevance_measured": False}
    folder.mkdir(parents=True, exist_ok=False)
    save_json(folder / "predictions.json", {"index_id": retriever.metadata["index_id"], "queries": predictions})
    save_json(folder / "comparison.json", {"tfidf_index_id": tfidf.metadata["index_id"], "e5_index_id": retriever.metadata["index_id"],
        "query_file_sha256": summary["query_file_sha256"], "human_relevance_labels": None, "queries": comparison})
    save_json(folder / "diagnostic_probes.json", {"note": "A nonsense probe illustrates nearest-vector behavior; no rejection threshold was tuned.", "probes": probes})
    save_json(folder / "summary.json", summary)
    save_json(folder / "validation.json", validation)
    render(folder, retriever, predictions, comparison, summary)
    links = Links()
    links.feed((folder / "review.html").read_text(encoding="utf-8"))
    for url in links.urls:
        parsed = urlsplit(html.unescape(url))
        if not parsed.scheme and parsed.path:
            assert (folder / unquote(parsed.path)).resolve().is_file(), url
    validation["local_page_links_checked"] = len(links.urls)
    save_json(folder / "validation.json", validation)
    print(json.dumps({"summary": summary, "scores_checked": checked_scores, "encoder_reference_max_error": reference["max_absolute_vector_difference"],
        "local_links_checked": len(links.urls), "output": folder.relative_to(ROOT).as_posix()}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
