"""Run fixed smoke queries, verify TF-IDF math independently, and render results."""
from __future__ import annotations

import argparse
from collections import Counter
import copy
import hashlib
import html
from html.parser import HTMLParser
import json
import math
import os
from pathlib import Path
import re
import sys
from time import perf_counter
import unicodedata
from urllib.parse import unquote, urlsplit

import numpy as np

from segment_data import ROOT, canonical_sha256, load_search_documents
from tfidf_retriever import DEFAULT_INDEX, TFIDFRetriever
from transcribe import save_json


def features(text):
    tokens = re.findall(r"(?u)\b\w+\b", " ".join(unicodedata.normalize("NFC", text).split()).lower())
    return Counter(tokens + [first + " " + second for first, second in zip(tokens, tokens[1:])])


def manual_matrix(texts, vocabulary):
    counts = np.zeros((len(texts), len(vocabulary)))
    for index, text in enumerate(texts):
        for term, count in features(text).items():
            if term in vocabulary:
                counts[index, vocabulary[term]] = count
    idf = np.log((1 + len(texts)) / (1 + (counts > 0).sum(axis=0))) + 1
    weighted = counts * idf
    norms = np.linalg.norm(weighted, axis=1, keepdims=True)
    return np.divide(weighted, norms, out=np.zeros_like(weighted), where=norms != 0), idf


def manual_query(text, vocabulary, idf):
    weighted = np.zeros(len(vocabulary))
    for term, count in features(text).items():
        if term in vocabulary:
            weighted[vocabulary[term]] = count * idf[vocabulary[term]]
    norm = np.linalg.norm(weighted)
    return weighted / norm if norm else weighted


def validate_math(retriever, query_rows):
    expected = {"ngram_range": [1, 2], "analyzer": "word", "lowercase": True,
                "token_pattern": r"(?u)\b\w+\b", "min_df": 1, "max_df": 1.0,
                "max_features": None, "strip_accents": None, "stop_words": None,
                "norm": "l2", "use_idf": True, "smooth_idf": True, "sublinear_tf": False}
    if retriever.config["vectorizer"] != expected:
        raise ValueError("This independent verifier is scoped to the baseline unigram/bigram configuration")
    manual = {}
    for mode, field in (("speech", "asr_text"), ("slide", "ocr_text")):
        vectorizer = retriever.vectorizers[mode]
        if vectorizer is None:
            manual[mode] = (np.zeros((len(retriever.records), 0)), np.zeros(0))
            continue
        texts = [row[field] for row in retriever.records]
        matrix, idf = manual_matrix(texts, vectorizer.vocabulary_)
        np.testing.assert_allclose(vectorizer.idf_, idf, rtol=1e-12, atol=1e-12)
        np.testing.assert_allclose(retriever.matrices[mode].toarray(), matrix, rtol=1e-12, atol=1e-12)
        manual[mode] = (matrix, idf)
    checked_scores = 0
    ids = {row["segment_id"]: index for index, row in enumerate(retriever.records)}
    weights = retriever.policy["weights"]
    for query in query_rows:
        scores = {}
        for mode in ("speech", "slide"):
            vectorizer = retriever.vectorizers[mode]
            matrix, idf = manual[mode]
            scores[mode] = (np.zeros(len(retriever.records)) if vectorizer is None
                            else matrix @ manual_query(query["query"], vectorizer.vocabulary_, idf))
        for mode in ("speech", "slide", "both"):
            raw = retriever.search(query["query"], mode, top_k=len(ids), deduplicate=False)
            combined = weights["speech"] * scores["speech"] + weights["slide"] * scores["slide"] if mode == "both" else scores[mode]
            assert len(raw) == int(np.count_nonzero(combined > retriever.policy["minimum_score_exclusive"]))
            for result in raw:
                index = ids[result["segment_id"]]
                assert math.isclose(result["score"], float(combined[index]), rel_tol=1e-10, abs_tol=1e-12)
                assert math.isclose(result["score_speech"], float(scores["speech"][index]), abs_tol=1e-12)
                assert math.isclose(result["score_slide"], float(scores["slide"][index]), abs_tol=1e-12)
                checked_scores += 1
    documents = load_search_documents(retriever.metadata["video_ids"], "both", root=retriever.root)
    assert [row["segment_id"] for row in documents] == [row["segment_id"] for row in retriever.records]
    return {"manual_formula": "idf=ln((N+1)/(df+1))+1; raw counts*idf; L2-normalize; cosine dot; weighted score",
            "matrices_and_idf_match_manual_math": True, "raw_result_scores_checked": checked_scores,
            "shared_document_order_matches": True}


def relative_url(path, folder):
    return html.escape(os.path.relpath(path, folder).replace("\\", "/"), quote=True)


def render_page(folder, retriever, predictions, summary):
    body = []
    labels = {"speech": "Lời nói", "slide": "Slide", "both": "Kết hợp"}
    for entry in predictions:
        parts = []
        for run in entry["runs"]:
            cards = []
            for row in run["results"]:
                matched = " · ".join(f'{labels[mode]}: ' + ", ".join(term["term"] for term in row["matched_terms"][mode])
                                     for mode in ("speech", "slide"))
                cards.append(f'''<article><h4>#{row['rank']} · {html.escape(row['segment_id'])} · {row['start']:.3f}–{row['end']:.3f}s · điểm {row['score']:.4f}</h4>
<p>ASR {row['score_speech']:.4f} · OCR {row['score_slide']:.4f} · <button data-video="{relative_url(ROOT / row['video_path'],folder)}" data-start="{row['start']}" data-end="{row['end']}">Phát đoạn</button> · <a href="{relative_url(ROOT / row['video_path'],folder)}#t={row['start']},{row['end']}">Mở video</a></p>
<div class="result"><img loading="lazy" src="{relative_url(ROOT / row['thumbnail'],folder)}" alt="Ảnh đoạn kết quả"><div><p class="terms">Đặc trưng trùng: {html.escape(matched)}</p><h5>ASR</h5><pre>{html.escape(row['asr_text']) or '(Rỗng)'}</pre><h5>OCR</h5><pre>{html.escape(row['ocr_text']) or '(Rỗng)'}</pre></div></div>
<details><summary>Bằng chứng và phiên bản nguồn</summary><p>{html.escape(row['title'])}</p><p>Corpus: <code>{row['corpus_id']}</code></p><p>Trạng thái slide: {html.escape(', '.join(row['ocr_state_ids']))}</p><p><a href="{relative_url(ROOT / f"results/ocr/{row['video_id']}/review.html",folder)}">Ảnh/chữ OCR nguồn</a> · <a href="{relative_url(ROOT / f"processed/transcripts/{row['video_id']}.json",folder)}">ASR nguồn</a></p></details></article>''')
            open_attribute = " open" if run["mode"] == "both" else ""
            parts.append(f'<details class="mode"{open_attribute}><summary>{labels[run["mode"]]} · {len(run["results"])} kết quả · {run["query_ms"]:.3f} ms</summary>{"".join(cards) or "<p>Không có đặc trưng từ vựng trùng; không trả kết quả điểm 0.</p>"}</details>')
        query_type = "Từ khóa" if entry["query_type"] == "keyword" else "Diễn đạt lại"
        body.append(f'<section><h2>{entry["query_id"]} · {query_type}</h2><h3>{html.escape(entry["query"])}</h3>{"".join(parts)}</section>')
    page = '''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TF-IDF pilot v01</title>
<style>body{font:16px/1.55 system-ui,sans-serif;max-width:1350px;margin:24px auto;padding:0 18px;background:#f4f6f9;color:#172333}section,.intro{background:white;border:1px solid #d7e0ec;border-radius:10px;margin:22px 0;padding:18px}h1{font-size:28px}h2{font-size:20px}h3{font-size:18px}h4,h5{margin:10px 0}pre{font:14px/1.55 system-ui;white-space:pre-wrap;overflow-wrap:anywhere;margin:3px 0;max-height:260px;overflow:auto}.mode{margin:14px 0;padding:10px;border:1px solid #d9e1ec;border-radius:6px}summary{font-weight:600;cursor:pointer}article{border-top:1px solid #d9e1ec;padding:12px 0}.result{display:grid;grid-template-columns:300px 1fr;gap:18px}img{width:100%;height:auto}a{color:#1a5ba5}button{background:#225d9f;color:white;border:0;border-radius:5px;padding:7px 12px;cursor:pointer;font:inherit}.notice{padding:10px;background:#fff5dc;border-left:4px solid #c58c1e}.terms{font-size:14px;color:#405f85}code{overflow-wrap:anywhere}video{width:min(100%,820px);max-height:460px;background:#101623}@media(max-width:780px){.result{grid-template-columns:1fr}}</style></head><body>'''
    page += f'''<h1>TF-IDF + cosine — kết quả thử v01</h1><div class="intro"><p>{len(retriever.records)} đoạn được lập chỉ mục riêng cho ASR/OCR; unigram + bigram, giữ dấu. Kết hợp = 0.5 × ASR + 0.5 × OCR. Đã lọc đoạn chồng lấn và lặp cùng trạng thái slide theo chính sách đã lưu.</p>
<p class="notice">12 truy vấn do trợ lý soạn để kiểm tra vận hành; chưa có nhãn đáp án và chưa tính Success@5/MRR. ASR hiện vẫn là Whisper small còn lỗi từ; OCR đã dùng bản kết hợp. Điểm cosine dùng để xếp hạng, không phải xác suất đúng. TF-IDF dựa vào từ trùng nên câu diễn đạt lại có thể trả sai phần.</p>
<p><a href="predictions.json">Kết quả đủ 3 chế độ</a> · <a href="summary.json">Tổng hợp</a> · <a href="validation.json">Kiểm tra toán/chỉ mục</a> · <a href="{relative_url(ROOT/'data/pilots/queries_smoke.json',folder)}">Bộ truy vấn dùng chung</a></p>
<p>Thời gian nạp chỉ mục {summary['index_load_ms']:.3f} ms; truy vấn sau nạp có trung vị {summary['query_ms_p50']:.3f} ms trong một lượt nhỏ. Chưa tính thời gian import Python/thư viện.</p>
<video id="player" controls preload="none"></video><p id="play-status">Chọn “Phát đoạn” tại kết quả.</p></div>{''.join(body)}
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


class LocalLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("href", "src", "data-video") and value:
                self.links.append(value)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index-dir", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--queries", type=Path, default=ROOT / "data/pilots/queries_smoke.json")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results/tfidf/TFIDF-v01-001")
    args = parser.parse_args()
    folder = args.output_dir.resolve()
    if folder.exists():
        parser.error("Review output exists; choose a new --output-dir to preserve previous results")
    if not folder.is_relative_to(ROOT / "results/tfidf") or folder == ROOT / "results/tfidf":
        parser.error("Output must be a new version directory inside results/tfidf/")
    query_spec = json.loads(args.queries.read_text(encoding="utf-8"))
    queries = query_spec["queries"]
    assert len({row["query_id"] for row in queries}) == len(queries)
    started = perf_counter()
    retriever = TFIDFRetriever(args.index_dir)
    load_ms = (perf_counter() - started) * 1000
    assert query_spec["video_ids"] == retriever.metadata["video_ids"]
    checks = validate_math(retriever, queries)
    predictions, latencies = [], []
    for row in queries:
        runs = []
        for mode in ("speech", "slide", "both"):
            started = perf_counter()
            results = retriever.search(row["query"], mode, top_k=5)
            elapsed_ms = (perf_counter() - started) * 1000
            latencies.append(elapsed_ms)
            runs.append({"mode": mode, "query_ms": round(elapsed_ms, 6),
                         "diagnostics": copy.deepcopy(retriever.last_query_info), "results": results})
        predictions.append({**row, "runs": runs})
    reloaded = TFIDFRetriever(args.index_dir)
    for entry in predictions:
        for run in entry["runs"]:
            assert reloaded.search(entry["query"], run["mode"], top_k=5) == run["results"]
    for mode in ("speech", "slide", "both"):
        assert not reloaded.search("zzqvxyzzqvunseenlexeme", mode)
        assert not reloaded.search("  \n ", mode)
    rows = {row["segment_id"]: row for row in retriever.records}
    for entry in predictions:
        for run in entry["runs"]:
            assert len({r["segment_id"] for r in run["results"]}) == len(run["results"])
            for result in run["results"]:
                original = rows[result["segment_id"]]
                for field in ("video_id", "start", "end", "thumbnail", "asr_text", "ocr_text", "corpus_id"):
                    assert result[field] == original[field]
    summary = {"method": "tfidf_cosine", "index_id": retriever.metadata["index_id"],
        "corpus_ids": {key: value["corpus_id"] for key, value in retriever.metadata["corpora"].items()},
        "query_file_sha256": hashlib.sha256(args.queries.read_bytes()).hexdigest(),
        "query_count": len(queries), "query_type_counts": dict(Counter(row["query_type"] for row in queries)),
        "mode_count": 3, "query_mode_runs": len(latencies),
        "index_load_ms": round(load_ms, 6), "query_ms_p50": round(float(np.percentile(latencies, 50)), 6),
        "query_ms_p95": round(float(np.percentile(latencies, 95)), 6),
        "timing_scope": "One small run after imports/index load and independent validation warm-up; search includes transform, score, rank and evidence formatting. Not a repeated throughput benchmark.",
        "relevance_metrics": None, "human_relevance_review_status": "pending",
        "nonempty_response_runs": sum(bool(run["results"]) for entry in predictions for run in entry["runs"]),
        "note": "Returning results does not establish relevance. No human-labelled answers, no Success@5/MRR, no parameter tuning on these smoke outcomes."}
    folder.mkdir(parents=True, exist_ok=False)
    save_json(folder / "predictions.json", {"index_id": retriever.metadata["index_id"], "queries": predictions})
    save_json(folder / "summary.json", summary)
    validation = {"status": "passed", "scope": "index_matrix_math_and_search_contract", "index_id": retriever.metadata["index_id"],
        **checks, "reload_prediction_equality": True, "result_evidence_fields_match": True,
        "empty_and_out_of_vocabulary_queries_return_no_results": True,
        "retrieval_relevance_measured": False, "human_review_status": "pending"}
    save_json(folder / "validation.json", validation)
    render_page(folder, retriever, predictions, summary)
    links = LocalLinks()
    links.feed((folder / "review.html").read_text(encoding="utf-8"))
    for value in links.links:
        parsed = urlsplit(html.unescape(value))
        if not parsed.scheme and parsed.path:
            assert (folder / unquote(parsed.path)).resolve().is_file(), value
    validation["local_page_links_checked"] = len(links.links)
    save_json(folder / "validation.json", validation)
    print(json.dumps({"summary": summary, "validation": validation, "output": folder.relative_to(ROOT).as_posix()}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
