"""Verify common four-video indexes and fixed smoke queries, without relevance labels."""
from pathlib import Path
import json
import sys

import numpy as np

from segment_data import ROOT
from semantic_retriever import SemanticRetriever
from tfidf_retriever import TFIDFRetriever


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    folder = ROOT / "results/pilot_expansion/PILOT4-001"
    output = folder / "retrieval_checks.json"
    if output.exists():
        raise FileExistsError("Preserve previous checks and use a new version")
    tfidf = TFIDFRetriever(ROOT / "index/tfidf/TFIDF-pilot4-001")
    e5 = SemanticRetriever(ROOT / "index/embeddings/E5-pilot4-001")
    assert tfidf.records == e5.records
    assert tfidf.metadata["corpora"] == e5.metadata["corpora"]
    assert tfidf.policy == e5.policy
    assert set(row["video_id"] for row in tfidf.records) == {"v01", "v02", "v03", "v04"}
    spec = json.loads((ROOT / "config/pilot4_smoke.json").read_text(encoding="utf-8"))
    lookup = {row["segment_id"]: row for row in tfidf.records}
    predictions = []
    for method, retriever in (("tfidf", tfidf), ("e5", e5)):
        for query in spec["queries"]:
            for mode in spec["modes"]:
                results = retriever.search(query, mode=mode, top_k=spec["top_k"])
                for row in results:
                    source = lookup[row["segment_id"]]
                    for key in ("video_id", "start", "end", "asr_text", "ocr_text", "thumbnail", "video_path", "corpus_id"):
                        assert row[key] == source[key]
                    assert np.isfinite(row["score"])
                    assert (ROOT / row["video_path"]).is_file()
                    assert (ROOT / row["thumbnail"]).is_file()
                predictions.append({"method": method, "query": query, "mode": mode,
                    "results": [{key: row[key] for key in ("segment_id", "video_id", "start", "end", "score", "score_speech", "score_slide")} for row in results]})
    reloaded = SemanticRetriever(ROOT / "index/embeddings/E5-pilot4-001", encoder=e5.encoder)
    for mode in spec["modes"]:
        first, second = e5.search("Spotify", mode=mode), reloaded.search("Spotify", mode=mode)
        assert [row["segment_id"] for row in first] == [row["segment_id"] for row in second]
        assert np.allclose([row["score"] for row in first], [row["score"] for row in second], atol=1e-7)
    assert e5.encoder.encode_calls["passage"] == 0
    (folder / "smoke_predictions.json").write_text(json.dumps(predictions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report = {"status": "passed", "scope": "four_video_shared_corpus_source_evidence_and_persistence",
        "document_count": len(tfidf.records), "video_ids": sorted({row["video_id"] for row in tfidf.records}),
        "documents_by_video": {video: sum(row["video_id"] == video for row in tfidf.records) for video in ("v01", "v02", "v03", "v04")},
        "same_corpus_records_and_ranking_policy": True,
        "index_ids": {"tfidf": tfidf.metadata["index_id"], "e5": e5.metadata["index_id"]},
        "query_mode_method_runs": len(predictions), "nonempty_responses": sum(bool(row["results"]) for row in predictions),
        "e5_reload_equivalence": True, "passage_encodes_on_load_or_search": 0,
        "e5_modalities": e5.metadata["modalities"], "tfidf_modalities": tfidf.metadata["modalities"],
        "relevance_metrics": None, "human_answer_labels": None,
        "note": "No quality conclusion from nonempty responses. Twenty human-labelled development queries remain a separate task. Reuse the encoder for reload checks to avoid duplicate large model allocations."}
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
