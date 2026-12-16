"""Build/load E5 passage vectors and search the same corpus/policy as TF-IDF."""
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

import numpy as np

from e5_backend import E5Encoder, validate_config
from retrieval_common import MODES, rank_candidates, validate_policy, validate_search_arguments
from segment_data import ROOT, canonical_sha256, load_corpus, load_search_documents, normalize_text
from transcribe import save_json

DEFAULT_INDEX = ROOT / "index/embeddings/E5-v01-001"
RUNTIME_PACKAGES = ("numpy", "torch", "transformers", "tokenizers", "safetensors")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def implementation_hashes():
    return {name: sha256(Path(__file__).parent / name)
            for name in ("semantic_retriever.py", "e5_backend.py", "retrieval_common.py", "segment_data.py")}


def default_model_dir():
    return Path(read_json(ROOT / "config/environment.local.json")["model_cache_root"]) / "e5-small"


def collect_records(video_ids, root):
    corpora = {video_id: load_corpus(video_id, root=root) for video_id in video_ids}
    documents = load_search_documents(video_ids, mode="both", root=root)
    lookup = {row["segment_id"]: row for corpus in corpora.values() for row in corpus["segments"]}
    if len(lookup) != sum(len(corpus["segments"]) for corpus in corpora.values()):
        raise ValueError("Segment IDs must be unique across videos")
    records = []
    for document in documents:
        corpus = corpora[document["video_id"]]
        row = copy.deepcopy(lookup[document["segment_id"]])
        row.update({"title": corpus["title"], "video_path": corpus["video_path"], "corpus_id": corpus["corpus_id"]})
        records.append(row)
    if not records:
        raise ValueError("No nonempty search documents; complete stage 5 first")
    return corpora, records


def validate_vectors(matrix, nonempty, dimension):
    if matrix.shape != (len(nonempty), dimension) or matrix.dtype != np.float32 or not np.isfinite(matrix).all():
        raise ValueError("Invalid E5 vector shape, dtype or values")
    norms = np.linalg.norm(matrix, axis=1)
    if not np.allclose(norms[np.asarray(nonempty, dtype=bool)], 1.0, atol=1e-5):
        raise ValueError("Nonempty passage vectors must be L2-normalized")
    if np.any(matrix[~np.asarray(nonempty, dtype=bool)] != 0):
        raise ValueError("Empty sources must have exactly zero vectors")


def build_index(video_ids=("v01",), *, index_dir=DEFAULT_INDEX, model_dir=None,
                config=None, policy=None, root=ROOT, encoder=None):
    if isinstance(video_ids, str):
        video_ids = [video_ids]
    if not video_ids or len(set(video_ids)) != len(video_ids):
        raise ValueError("Specify unique, nonempty video IDs")
    root, index_dir = Path(root).resolve(), Path(index_dir).resolve()
    if not index_dir.is_relative_to(root / "index/embeddings") or index_dir == root / "index/embeddings":
        raise ValueError("Use a new version directory inside index/embeddings/")
    if index_dir.exists():
        raise FileExistsError(f"Index already exists: {index_dir}; preserve it and choose a new version directory")
    config = copy.deepcopy(config if config is not None else read_json(ROOT / "config/e5_pilot.json"))
    policy = copy.deepcopy(policy if policy is not None else read_json(ROOT / "config/retrieval_pilot.json"))
    validate_config(config)
    validate_policy(policy)
    started = perf_counter()
    corpora, records = collect_records(video_ids, root)
    model_dir = Path(model_dir) if model_dir is not None else default_model_dir()
    loading_started = perf_counter()
    encoder = encoder if encoder is not None else E5Encoder(model_dir, config)
    load_seconds = perf_counter() - loading_started
    matrices, audit, encoding_times = {}, {}, {}
    for mode, field in (("speech", "asr_text"), ("slide", "ocr_text")):
        nonempty = [bool(normalize_text(row[field])) for row in records]
        indices = [index for index, present in enumerate(nonempty) if present]
        matrix = np.zeros((len(records), config["embedding_dimension"]), dtype=np.float32)
        encoding_started = perf_counter()
        vectors, counts = encoder.encode([records[index][field] for index in indices], kind="passage")
        encoding_times[mode] = round(perf_counter() - encoding_started, 6)
        if len(counts) != len(indices) or any(not 0 < count <= config["max_tokens"] for count in counts):
            raise ValueError("Invalid passage token counts")
        matrix[indices] = vectors
        validate_vectors(matrix, nonempty, config["embedding_dimension"])
        token_counts = dict(zip(indices, counts))
        audit[mode] = [{"segment_id": row["segment_id"], "token_count": token_counts.get(index, 0),
                        "encoded": nonempty[index], "truncated": False} for index, row in enumerate(records)]
        matrices[mode] = matrix
    corpus_refs = {video_id: {"corpus_id": corpus["corpus_id"], "path": f"processed/segments/{video_id}.json",
        "sha256": sha256(root / f"processed/segments/{video_id}.json")} for video_id, corpus in corpora.items()}
    index_id = canonical_sha256({"schema_version": 1, "method": "e5_cosine", "config": config,
        "policy": policy, "corpora": corpus_refs, "model_identity": encoder.identity,
        "records_sha256": canonical_sha256(records), "implementation": implementation_hashes()})
    index_dir.mkdir(parents=True, exist_ok=False)
    save_json(index_dir / "config.json", {"e5": config, "retrieval_policy": policy})
    save_json(index_dir / "segments.json", records)
    save_json(index_dir / "token_audit.json", {"prefix": config["passage_prefix"],
        "max_tokens_including_prefix_and_special_tokens": config["max_tokens"], "modalities": audit})
    for mode, matrix in matrices.items():
        np.save(index_dir / f"{mode}_vectors.npy", matrix, allow_pickle=False)
    files = ("config.json", "segments.json", "token_audit.json", "speech_vectors.npy", "slide_vectors.npy")
    metadata = {"schema_version": 1, "method": "e5_cosine", "index_id": index_id,
        "created_at": datetime.now(timezone(timedelta(hours=7))).isoformat(), "video_ids": list(video_ids),
        "corpora": corpus_refs, "document_count": len(records), "model_path": str(model_dir.resolve()),
        "model_identity": encoder.identity,
        "excluded_empty_segments": [row["segment_id"] for corpus in corpora.values() for row in corpus["segments"] if not row["search_text"]],
        "modalities": {mode: {"shape": list(matrix.shape), "nonzero_documents": int(np.count_nonzero(np.linalg.norm(matrix, axis=1))),
            "max_tokens": max(row["token_count"] for row in audit[mode]), "truncated_documents": 0}
            for mode, matrix in matrices.items()},
        "runtime_versions": {name: version(name) for name in RUNTIME_PACKAGES},
        "implementation_sha256": implementation_hashes(), "artifacts_sha256": {name: sha256(index_dir / name) for name in files},
        "timing": {"model_load_and_hash_seconds": round(load_seconds, 6), "passage_encoding_seconds": encoding_times,
                   "build_seconds": round(perf_counter() - started, 6)},
        "note": "Pinned pretrained E5, no fine-tuning. Same corpus and ranking policy as TF-IDF. No passage truncation; missing sources stay zero. Cosine scores are not probabilities or directly comparable to TF-IDF values."}
    save_json(index_dir / "metadata.json", metadata)
    return metadata


class SemanticRetriever:
    def __init__(self, index_dir=DEFAULT_INDEX, *, model_dir=None, root=ROOT, encoder=None):
        self.index_dir, self.root = Path(index_dir).resolve(), Path(root).resolve()
        self.metadata = read_json(self.index_dir / "metadata.json")
        if self.metadata["schema_version"] != 1 or self.metadata["method"] != "e5_cosine":
            raise ValueError("Unsupported E5 index")
        if self.metadata["runtime_versions"] != {name: version(name) for name in RUNTIME_PACKAGES}:
            raise ValueError("Index/library versions differ; rebuild into a new version directory")
        if self.metadata["implementation_sha256"] != implementation_hashes():
            raise ValueError("E5 implementation changed; rebuild into a new version directory")
        for name, expected in self.metadata["artifacts_sha256"].items():
            if sha256(self.index_dir / name) != expected:
                raise ValueError(f"Index artifact changed: {name}")
        for video_id, expected in self.metadata["corpora"].items():
            corpus = load_corpus(video_id, root=self.root)
            if corpus["corpus_id"] != expected["corpus_id"] or sha256(self.root / expected["path"]) != expected["sha256"]:
                raise ValueError("Corpus changed; rebuild both TF-IDF and E5 on the same new corpus")
        effective = read_json(self.index_dir / "config.json")
        self.config, self.policy = effective["e5"], effective["retrieval_policy"]
        validate_config(self.config)
        validate_policy(self.policy)
        self.records = read_json(self.index_dir / "segments.json")
        if len(self.records) != self.metadata["document_count"] or len({row["segment_id"] for row in self.records}) != len(self.records):
            raise ValueError("Invalid E5 document/row mapping")
        self.matrices = {mode: np.load(self.index_dir / f"{mode}_vectors.npy", allow_pickle=False) for mode in ("speech", "slide")}
        for mode, field in (("speech", "asr_text"), ("slide", "ocr_text")):
            validate_vectors(self.matrices[mode], [bool(normalize_text(row[field])) for row in self.records], self.config["embedding_dimension"])
        model_dir = model_dir if model_dir is not None else self.metadata["model_path"]
        self.encoder = encoder if encoder is not None else E5Encoder(model_dir, self.config)
        if self.encoder.identity != self.metadata["model_identity"]:
            raise ValueError("Query model/tokenizer differs from the indexed passage model")
        self.last_query_info = {}

    def search(self, query: str, mode: str = "both", top_k: int = 5, *, deduplicate: bool | None = None):
        validate_search_arguments(query, mode, top_k)
        text = normalize_text(query)
        self.last_query_info = {"normalized_query": text, "mode": mode, "positive_candidates": 0}
        if not text:
            self.last_query_info["reason"] = "empty_query"
            return []
        encoded, counts = self.encoder.encode([text], kind="query")
        validate_vectors(encoded, [True], self.config["embedding_dimension"])
        if len(counts) != 1 or not 0 < counts[0] <= self.config["max_tokens"]:
            raise ValueError("Invalid query token count")
        scores = {name: np.clip(matrix @ encoded[0], -1.0, 1.0) for name, matrix in self.matrices.items()}
        weights = self.policy["weights"]
        combined = weights["speech"] * scores["speech"] + weights["slide"] * scores["slide"] if mode == "both" else scores[mode]
        candidates = [{"row_index": index, "segment_id": row["segment_id"], "video_id": row["video_id"],
            "start": row["start"], "end": row["end"], "score": float(combined[index]),
            "score_speech": float(scores["speech"][index]), "score_slide": float(scores["slide"][index]),
            "ocr_state_ids": [source["state_id"] for source in row["ocr_evidence"]]} for index, row in enumerate(self.records)]
        selected = rank_candidates(candidates, mode, top_k, self.policy, deduplicate=deduplicate)
        self.last_query_info.update({"query_tokens_including_prefix_and_special_tokens": counts[0], "truncated": False,
            "positive_candidates": int(np.count_nonzero(combined > self.policy["minimum_score_exclusive"])),
            "reason": "returned_nearest_vectors" if selected else "no_scores_above_policy_threshold"})
        results = []
        for rank, candidate in enumerate(selected, 1):
            result = copy.deepcopy(self.records[candidate["row_index"]])
            result.update({key: value for key, value in candidate.items() if key != "row_index"})
            result.update({"rank": rank, "method": "e5_cosine", "mode": mode, "index_id": self.metadata["index_id"]})
            results.append(result)
        return results


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("--video-ids", nargs="+", default=["v01"])
    build.add_argument("--index-dir", type=Path, default=DEFAULT_INDEX)
    build.add_argument("--model-dir", type=Path)
    build.add_argument("--config", type=Path, default=ROOT / "config/e5_pilot.json")
    build.add_argument("--policy", type=Path, default=ROOT / "config/retrieval_pilot.json")
    search = sub.add_parser("search")
    search.add_argument("--index-dir", type=Path, default=DEFAULT_INDEX)
    search.add_argument("--model-dir", type=Path)
    search.add_argument("--query", required=True)
    search.add_argument("--mode", choices=MODES, default="both")
    search.add_argument("--top-k", type=int, default=5)
    search.add_argument("--raw", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "build":
            output = build_index(args.video_ids, index_dir=args.index_dir, model_dir=args.model_dir,
                config=read_json(args.config), policy=read_json(args.policy))
        else:
            started = perf_counter()
            retriever = SemanticRetriever(args.index_dir, model_dir=args.model_dir)
            load_seconds = perf_counter() - started
            started = perf_counter()
            results = retriever.search(args.query, args.mode, args.top_k, deduplicate=False if args.raw else None)
            output = {"query": args.query, "mode": args.mode, "index_id": retriever.metadata["index_id"],
                "index_load_and_model_seconds": round(load_seconds, 6), "query_seconds": round(perf_counter() - started, 6),
                "diagnostics": retriever.last_query_info, "results": results}
    except (ValueError, FileNotFoundError, FileExistsError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
