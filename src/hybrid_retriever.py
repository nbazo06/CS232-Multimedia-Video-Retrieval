"""Reciprocal Rank Fusion (RRF) of TF-IDF and E5, and search inside chosen lectures.

Nothing here changes the hash-locked retrieval files, so existing indexes stay valid.
Scores are recomputed exactly as TFIDFRetriever.search / SemanticRetriever.search do,
then ranked by the shared rank_candidates (same score floor and de-duplication).
Without a lecture filter, scoped_search returns the same ranking as the original
search; tests/test_hybrid_retriever.py checks this on every labelled query.

RRF (Cormack, Clarke & Buettcher, SIGIR 2009): for each segment,
    score = sum over methods of 1 / (k + rank of the segment in that method)
where a method's ranking holds only segments whose own score passes the policy floor.
k = 60 is the value from the paper. It is fixed in config/hybrid_rrf.json before any
result and is never tuned on our data.
Speech and slide get their own fused score; "both" fuses each method's "both" ranking.
The per-modality fused scores feed the shared slide-dominance de-duplication rule.
"""
from __future__ import annotations

import copy
import json
import math
from pathlib import Path

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from retrieval_common import MODES, rank_candidates, validate_search_arguments
from segment_data import ROOT, normalize_text

RRF_CONFIG = ROOT / "config/hybrid_rrf.json"


def load_rrf_k(path: Path = RRF_CONFIG) -> int:
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    k = config["k"]
    if isinstance(k, bool) or not isinstance(k, int) or k <= 0:
        raise ValueError("RRF k must be a positive integer")
    return k


def e5_model_dir(index_dir: Path, override=None) -> Path:
    """The E5 model folder for an index: an explicit override, else the path recorded at
    indexing time if it exists on this machine, else model_cache_root/e5-small from
    config/environment.local.json. SemanticRetriever still checks the model's file hashes."""
    if override:
        return Path(override)
    recorded = Path(json.loads((Path(index_dir) / "metadata.json").read_text(encoding="utf-8"))["model_path"])
    if recorded.is_dir():
        return recorded
    from semantic_retriever import default_model_dir
    return default_model_dir()


# ---------------------------------------------------------------- scoring

def modality_scores(retriever, text: str) -> tuple[dict, dict]:
    """Per-modality score arrays, computed like the retriever's own search()."""
    method = retriever.metadata["method"]
    if method == "tfidf_cosine":
        vectors = retriever._query_vectors(text)
        scores = {name: (np.zeros(len(retriever.records)) if vector is None or vector.nnz == 0
                         else np.clip(cosine_similarity(vector, retriever.matrices[name]).ravel(), 0.0, 1.0))
                  for name, vector in vectors.items()}
        return scores, vectors
    if method == "e5_cosine":
        from semantic_retriever import validate_vectors
        encoded, counts = retriever.encoder.encode([text], kind="query")
        validate_vectors(encoded, [True], retriever.config["embedding_dimension"])
        if len(counts) != 1 or not 0 < counts[0] <= retriever.config["max_tokens"]:
            raise ValueError("Invalid query token count")
        return {name: np.clip(matrix @ encoded[0], -1.0, 1.0) for name, matrix in retriever.matrices.items()}, {}
    raise ValueError(f"Unsupported retriever: {method}")


def combine(scores: dict, mode: str, policy: dict) -> np.ndarray:
    weights = policy["weights"]
    return weights["speech"] * scores["speech"] + weights["slide"] * scores["slide"] if mode == "both" else scores[mode]


def scope_mask(records: list[dict], video_ids) -> np.ndarray:
    if video_ids is None:
        return np.ones(len(records), dtype=bool)
    wanted = set(video_ids)
    known = {row["video_id"] for row in records}
    if not wanted or not wanted <= known:
        raise ValueError(f"Unknown lecture filter: {sorted(wanted - known) or 'empty'}")
    return np.array([row["video_id"] in wanted for row in records])


def candidates(records, mask, score, score_speech, score_slide) -> list[dict]:
    return [{"row_index": index, "segment_id": row["segment_id"], "video_id": row["video_id"],
             "start": row["start"], "end": row["end"], "score": float(score[index]),
             "score_speech": float(score_speech[index]), "score_slide": float(score_slide[index]),
             "ocr_state_ids": [item["state_id"] for item in row["ocr_evidence"]]}
            for index, row in enumerate(records) if mask[index]]


def materialize(records, selected, extra) -> list[dict]:
    results = []
    for rank, candidate in enumerate(selected, 1):
        result = copy.deepcopy(records[candidate["row_index"]])
        result.update({key: value for key, value in candidate.items() if key != "row_index"})
        result.update({"rank": rank, **extra(candidate["row_index"])})
        results.append(result)
    return results


def scoped_search(retriever, query: str, mode: str = "both", top_k: int = 5, *,
                  deduplicate: bool | None = None, video_ids=None) -> list[dict]:
    """A single method's search, optionally limited to some lectures.

    De-duplication only compares segments of the same video, so filtering before
    ranking gives the same order as the full ranking with other lectures removed.
    """
    validate_search_arguments(query, mode, top_k)
    text = normalize_text(query)
    if not text:
        return []
    mask = scope_mask(retriever.records, video_ids)
    scores, vectors = modality_scores(retriever, text)
    combined = combine(scores, mode, retriever.policy)
    selected = rank_candidates(candidates(retriever.records, mask, combined, scores["speech"], scores["slide"]),
                               mode, top_k, retriever.policy, deduplicate=deduplicate)
    method = retriever.metadata["method"]

    def extra(row_index):
        out = {"method": method, "mode": mode, "index_id": retriever.metadata["index_id"],
               "scope": None if video_ids is None else sorted(set(video_ids))}
        if method == "tfidf_cosine":
            out["matched_terms"] = {name: retriever._matched_terms(name, vectors[name], row_index)
                                    for name in ("speech", "slide")}
        return out
    return materialize(retriever.records, selected, extra)


# ---------------------------------------------------------------- fusion

def ranks(score: np.ndarray, mask: np.ndarray, records: list[dict], floor: float) -> np.ndarray:
    """1-based rank of each eligible row (0 = not ranked), with rank_candidates' tie-break."""
    eligible = [index for index in np.flatnonzero(mask) if math.isfinite(score[index]) and score[index] > floor]
    eligible.sort(key=lambda i: (-score[i], records[i]["video_id"], records[i]["start"], records[i]["segment_id"]))
    out = np.zeros(len(records), dtype=int)
    out[eligible] = np.arange(1, len(eligible) + 1)
    return out


def rrf(rank_lists: list[np.ndarray], k: int) -> np.ndarray:
    return sum(np.where(r > 0, 1.0 / (k + np.maximum(r, 1)), 0.0) for r in rank_lists)


class HybridRetriever:
    """RRF of a TFIDFRetriever and a SemanticRetriever built on the same corpus."""
    METHOD = "rrf_tfidf_e5"

    def __init__(self, tfidf, e5, *, k: int | None = None):
        if tfidf.metadata["method"] != "tfidf_cosine" or e5.metadata["method"] != "e5_cosine":
            raise ValueError("HybridRetriever needs a TF-IDF and an E5 retriever")
        if tfidf.policy != e5.policy:
            raise ValueError("TF-IDF and E5 indexes use different retrieval policies")
        key = lambda row: (row["segment_id"], row["video_id"], row["start"], row["end"])  # noqa: E731
        if sorted(map(key, tfidf.records)) != sorted(map(key, e5.records)):
            raise ValueError("TF-IDF and E5 indexes hold different segments; build both on the same corpus")
        self.tfidf, self.e5, self.k = tfidf, e5, k if k is not None else load_rrf_k()
        self.policy, self.records = tfidf.policy, tfidf.records
        position = {row["segment_id"]: index for index, row in enumerate(e5.records)}
        self.e5_order = np.array([position[row["segment_id"]] for row in self.records])
        self.metadata = {"method": self.METHOD, "rrf_k": self.k,
                         "index_id": f"rrf(k={self.k};{tfidf.metadata['index_id'][:12]};{e5.metadata['index_id'][:12]})",
                         "components": {"tfidf": tfidf.metadata["index_id"], "e5": e5.metadata["index_id"]}}

    def search(self, query: str, mode: str = "both", top_k: int = 5, *,
               deduplicate: bool | None = None, video_ids=None) -> list[dict]:
        validate_search_arguments(query, mode, top_k)
        text = normalize_text(query)
        if not text:
            return []
        mask = scope_mask(self.records, video_ids)
        floor = self.policy["minimum_score_exclusive"]
        raw = {"tfidf": modality_scores(self.tfidf, text)[0], "e5": modality_scores(self.e5, text)[0]}
        raw["e5"] = {name: values[self.e5_order] for name, values in raw["e5"].items()}
        method_scores = {method: {name: combine(scores, name, self.policy) for name in MODES}
                         for method, scores in raw.items()}
        method_ranks = {method: {name: ranks(values, mask, self.records, floor) for name, values in by_mode.items()}
                        for method, by_mode in method_scores.items()}
        fused = {name: rrf([method_ranks[method][name] for method in method_ranks], self.k) for name in MODES}
        selected = rank_candidates(candidates(self.records, mask, fused[mode], fused["speech"], fused["slide"]),
                                   mode, top_k, self.policy, deduplicate=deduplicate)

        def extra(row_index):
            return {"method": self.METHOD, "mode": mode, "index_id": self.metadata["index_id"],
                    "scope": None if video_ids is None else sorted(set(video_ids)),
                    "components": {method: {"rank": int(method_ranks[method][mode][row_index]) or None,
                                            "score": float(method_scores[method][mode][row_index])}
                                   for method in method_ranks}}
        return materialize(self.records, selected, extra)


class LectureScoped:
    """Evaluation adapter: search only the lecture(s) that hold each query's answer.

    This simulates a learner who already picked the right lecture in the demo filter.
    """
    def __init__(self, base, query_videos: dict[str, list[str]]):
        self.base, self.query_videos = base, query_videos
        self.records = base.records
        self.metadata = {**base.metadata, "scope": "answer_lecture"}

    def search(self, query: str, mode: str = "both", top_k: int = 5, *, deduplicate: bool | None = None):
        videos = self.query_videos[query]
        if isinstance(self.base, HybridRetriever):
            return self.base.search(query, mode, top_k, deduplicate=deduplicate, video_ids=videos)
        return scoped_search(self.base, query, mode, top_k, deduplicate=deduplicate, video_ids=videos)
