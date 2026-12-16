"""Build/load two TF-IDF indexes and search speech, slide text, or weighted scores."""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone, timedelta
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import sys
from time import perf_counter

import joblib
import numpy as np
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from retrieval_common import MODES, rank_candidates, validate_policy, validate_search_arguments
from segment_data import ROOT, canonical_sha256, load_corpus, load_search_documents, normalize_text
from transcribe import save_json

DEFAULT_INDEX = ROOT / "index/tfidf/TFIDF-v01-001"
RUNTIME_PACKAGES = ("scikit-learn", "numpy", "scipy", "joblib")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def implementation_hashes() -> dict:
    return {name: sha256(Path(__file__).parent / name)
            for name in ("tfidf_retriever.py", "retrieval_common.py", "segment_data.py")}


def validate_config(config: dict) -> None:
    if config["schema_version"] != 1 or config["normalization"] != "NFC_whitespace":
        raise ValueError("Unsupported TF-IDF config")
    params = config["vectorizer"]
    if params["analyzer"] != "word" or params["strip_accents"] is not None or params["norm"] != "l2":
        raise ValueError("Pilot requires word features, retained accents and L2 normalization")
    TfidfVectorizer(**{**params, "ngram_range": tuple(params["ngram_range"])})._validate_params()


def fit_modality(texts: list[str], config: dict):
    params = {**config["vectorizer"], "ngram_range": tuple(config["vectorizer"]["ngram_range"])}
    vectorizer = TfidfVectorizer(**params)
    normalized = [normalize_text(text) for text in texts]
    analyzer = vectorizer.build_analyzer()
    if not any(analyzer(text) for text in normalized):
        return None, sparse.csr_matrix((len(texts), 0), dtype=np.float64)
    return vectorizer, vectorizer.fit_transform(normalized).tocsr()


def collect_records(video_ids, root: Path):
    corpora = {video_id: load_corpus(video_id, root=root) for video_id in video_ids}
    # Both retrieval methods receive the same IDs through the stage-5 reader.
    documents = load_search_documents(video_ids, mode="both", root=root)
    lookup = {row["segment_id"]: row for corpus in corpora.values() for row in corpus["segments"]}
    if len(lookup) != sum(len(corpus["segments"]) for corpus in corpora.values()):
        raise ValueError("Segment IDs must be unique across indexed videos")
    records = []
    for document in documents:
        corpus = corpora[document["video_id"]]
        row = copy.deepcopy(lookup[document["segment_id"]])
        row.update({"title": corpus["title"], "video_path": corpus["video_path"], "corpus_id": corpus["corpus_id"]})
        records.append(row)
    if not records:
        raise ValueError("No nonempty search documents; complete stage 5 first")
    return corpora, records


def build_index(video_ids=("v01",), *, index_dir: Path = DEFAULT_INDEX,
                config: dict | None = None, policy: dict | None = None, root: Path = ROOT) -> dict:
    if isinstance(video_ids, str):
        video_ids = [video_ids]
    if not video_ids or len(set(video_ids)) != len(video_ids):
        raise ValueError("Specify unique, nonempty video IDs")
    root, index_dir = Path(root).resolve(), Path(index_dir).resolve()
    if not index_dir.is_relative_to(root / "index/tfidf") or index_dir == root / "index/tfidf":
        raise ValueError("Use a new version directory inside index/tfidf/")
    if index_dir.exists():
        raise FileExistsError(f"Index already exists: {index_dir}; keep it and choose a new version directory")
    config = copy.deepcopy(config if config is not None else read_json(ROOT / "config/tfidf_pilot.json"))
    policy = copy.deepcopy(policy if policy is not None else read_json(ROOT / "config/retrieval_pilot.json"))
    validate_config(config)
    validate_policy(policy)
    started = perf_counter()
    corpora, records = collect_records(video_ids, root)
    fitting_started = perf_counter()
    vectors, matrices = {}, {}
    for mode, field in (("speech", "asr_text"), ("slide", "ocr_text")):
        vectors[mode], matrices[mode] = fit_modality([row[field] for row in records], config)
    if all(vectorizer is None for vectorizer in vectors.values()):
        raise ValueError("No indexable word tokens in either modality")
    fit_seconds = perf_counter() - fitting_started
    corpus_refs = {video_id: {"corpus_id": corpus["corpus_id"],
        "path": f"processed/segments/{video_id}.json",
        "sha256": sha256(root / f"processed/segments/{video_id}.json")} for video_id, corpus in corpora.items()}
    index_id = canonical_sha256({"schema_version": 1, "method": "tfidf_cosine",
        "config": config, "policy": policy, "corpora": corpus_refs,
        "records_sha256": canonical_sha256(records), "implementation": implementation_hashes()})
    index_dir.mkdir(parents=True, exist_ok=False)
    save_json(index_dir / "config.json", {"tfidf": config, "retrieval_policy": policy})
    save_json(index_dir / "segments.json", records)
    joblib.dump(vectors, index_dir / "vectorizers.joblib", compress=3)
    for mode, matrix in matrices.items():
        sparse.save_npz(index_dir / f"{mode}_matrix.npz", matrix)
    files = ("config.json", "segments.json", "vectorizers.joblib", "speech_matrix.npz", "slide_matrix.npz")
    metadata = {"schema_version": 1, "method": "tfidf_cosine", "index_id": index_id,
        "created_at": datetime.now(timezone(timedelta(hours=7))).isoformat(),
        "video_ids": list(video_ids), "corpora": corpus_refs, "document_count": len(records),
        "excluded_empty_segments": [row["segment_id"] for corpus in corpora.values() for row in corpus["segments"] if not row["search_text"]],
        "modalities": {mode: {"shape": list(matrix.shape), "nnz": matrix.nnz,
            "nonzero_documents": int(np.count_nonzero(np.diff(matrix.indptr)))} for mode, matrix in matrices.items()},
        "runtime_versions": {name: version(name) for name in RUNTIME_PACKAGES},
        "implementation_sha256": implementation_hashes(),
        "artifacts_sha256": {name: sha256(index_dir / name) for name in files},
        "timing": {"fit_seconds": round(fit_seconds, 6), "build_seconds": round(perf_counter() - started, 6)},
        "note": "First lexical baseline on unchanged ASR/OCR. Word regex units plus bigrams; no Vietnamese lexical word segmentation, synonym model, manual transcript replacement or relevance labels."}
    save_json(index_dir / "metadata.json", metadata)
    return metadata


class TFIDFRetriever:
    def __init__(self, index_dir: Path = DEFAULT_INDEX, *, root: Path = ROOT):
        self.index_dir, self.root = Path(index_dir).resolve(), Path(root).resolve()
        self.metadata = read_json(self.index_dir / "metadata.json")
        if self.metadata["schema_version"] != 1 or self.metadata["method"] != "tfidf_cosine":
            raise ValueError("Unsupported TF-IDF index")
        if self.metadata["runtime_versions"] != {name: version(name) for name in RUNTIME_PACKAGES}:
            raise ValueError("Index/library versions differ; rebuild into a new index directory")
        if self.metadata["implementation_sha256"] != implementation_hashes():
            raise ValueError("Retrieval implementation changed; rebuild into a new index directory")
        for name, digest in self.metadata["artifacts_sha256"].items():
            if sha256(self.index_dir / name) != digest:
                raise ValueError(f"Index artifact changed: {name}")
        for video_id, expected in self.metadata["corpora"].items():
            corpus = load_corpus(video_id, root=self.root)
            if corpus["corpus_id"] != expected["corpus_id"] or sha256(self.root / expected["path"]) != expected["sha256"]:
                raise ValueError("Corpus changed; rebuild TF-IDF and E5 on the same new corpus")
        effective = read_json(self.index_dir / "config.json")
        self.config, self.policy = effective["tfidf"], effective["retrieval_policy"]
        validate_config(self.config)
        validate_policy(self.policy)
        self.records = read_json(self.index_dir / "segments.json")
        self.vectorizers = joblib.load(self.index_dir / "vectorizers.joblib")
        self.matrices = {mode: sparse.load_npz(self.index_dir / f"{mode}_matrix.npz").tocsr() for mode in ("speech", "slide")}
        if len(self.records) != self.metadata["document_count"] or len({row["segment_id"] for row in self.records}) != len(self.records):
            raise ValueError("Invalid document/row mapping")
        for mode, matrix in self.matrices.items():
            vectorizer = self.vectorizers[mode]
            feature_count = 0 if vectorizer is None else len(vectorizer.vocabulary_)
            if matrix.shape != (len(self.records), feature_count) or list(matrix.shape) != self.metadata["modalities"][mode]["shape"]:
                raise ValueError("Invalid matrix/feature dimensions")
            if not np.all(np.isfinite(matrix.data)) or np.any(matrix.data < 0):
                raise ValueError("Invalid TF-IDF matrix values")
        self.feature_names = {mode: vectorizer.get_feature_names_out() if vectorizer is not None else []
                              for mode, vectorizer in self.vectorizers.items()}
        self.last_query_info = {}

    def _query_vectors(self, text):
        return {mode: vectorizer.transform([text]) if vectorizer is not None else None
                for mode, vectorizer in self.vectorizers.items()}

    def _matched_terms(self, mode, query_vector, row_index):
        if query_vector is None:
            return []
        products = self.matrices[mode].getrow(row_index).multiply(query_vector).tocsr()
        terms = [{"term": str(self.feature_names[mode][index]), "contribution": float(value)}
                 for index, value in zip(products.indices, products.data) if value > 0]
        return sorted(terms, key=lambda row: (-row["contribution"], row["term"]))[:8]

    def search(self, query: str, mode: str = "both", top_k: int = 5,
               *, deduplicate: bool | None = None) -> list[dict]:
        validate_search_arguments(query, mode, top_k)
        text = normalize_text(query)
        self.last_query_info = {"normalized_query": text, "mode": mode, "query_features": {}, "positive_candidates": 0}
        if not text:
            self.last_query_info["reason"] = "empty_query"
            return []
        queries = self._query_vectors(text)
        scores = {}
        for name, vector in queries.items():
            self.last_query_info["query_features"][name] = 0 if vector is None else vector.nnz
            scores[name] = (np.zeros(len(self.records)) if vector is None or vector.nnz == 0
                            else np.clip(cosine_similarity(vector, self.matrices[name]).ravel(), 0.0, 1.0))
        weights = self.policy["weights"]
        combined = weights["speech"] * scores["speech"] + weights["slide"] * scores["slide"] if mode == "both" else scores[mode]
        candidates = [{"row_index": index, "segment_id": row["segment_id"], "video_id": row["video_id"],
            "start": row["start"], "end": row["end"], "score": float(combined[index]),
            "score_speech": float(scores["speech"][index]), "score_slide": float(scores["slide"][index]),
            "ocr_state_ids": [item["state_id"] for item in row["ocr_evidence"]]}
            for index, row in enumerate(self.records)]
        selected = rank_candidates(candidates, mode, top_k, self.policy, deduplicate=deduplicate)
        self.last_query_info["positive_candidates"] = int(np.count_nonzero(combined > self.policy["minimum_score_exclusive"]))
        self.last_query_info["reason"] = "returned_matches" if selected else "no_lexical_match"
        results = []
        for rank, candidate in enumerate(selected, 1):
            row_index = candidate["row_index"]
            result = copy.deepcopy(self.records[row_index])
            result.update({key: value for key, value in candidate.items() if key != "row_index"})
            result.update({"rank": rank, "method": "tfidf_cosine", "mode": mode, "index_id": self.metadata["index_id"],
                "matched_terms": {name: self._matched_terms(name, queries[name], row_index) for name in ("speech", "slide")}})
            results.append(result)
        return results


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="Build a new, versioned index directory")
    build.add_argument("--video-ids", nargs="+", default=["v01"])
    build.add_argument("--index-dir", type=Path, default=DEFAULT_INDEX)
    build.add_argument("--config", type=Path, default=ROOT / "config/tfidf_pilot.json")
    build.add_argument("--policy", type=Path, default=ROOT / "config/retrieval_pilot.json")
    search_parser = sub.add_parser("search", help="Load the stored index and transform a query without fitting")
    search_parser.add_argument("--index-dir", type=Path, default=DEFAULT_INDEX)
    search_parser.add_argument("--query", required=True)
    search_parser.add_argument("--mode", choices=MODES, default="both")
    search_parser.add_argument("--top-k", type=int, default=5)
    search_parser.add_argument("--raw", action="store_true", help="Show ranking before overlap/repeated-slide suppression")
    args = parser.parse_args()
    try:
        if args.command == "build":
            output = build_index(args.video_ids, index_dir=args.index_dir,
                                 config=read_json(args.config), policy=read_json(args.policy))
        else:
            started = perf_counter()
            retriever = TFIDFRetriever(args.index_dir)
            load_seconds = perf_counter() - started
            started = perf_counter()
            results = retriever.search(args.query, args.mode, args.top_k, deduplicate=False if args.raw else None)
            output = {"query": args.query, "mode": args.mode, "index_id": retriever.metadata["index_id"],
                "index_load_seconds": round(load_seconds, 6), "query_seconds": round(perf_counter() - started, 6),
                "diagnostics": retriever.last_query_info, "results": results}
    except (ValueError, FileNotFoundError, FileExistsError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
