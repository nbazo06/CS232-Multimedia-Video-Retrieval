"""Build an E5 index when a few passages exceed 512 tokens, without truncating any text.

A passage longer than the limit (prefix and special tokens included) is split at line breaks
into consecutive chunks that each fit; every chunk is encoded with the unchanged pinned E5
encoder, and the passage vector is the L2-normalised mean of the chunk vectors. Passages within
the limit are encoded exactly as semantic_retriever.py does. Queries are never chunked.

The index is written by the unchanged semantic_retriever.build_index (passed through its
encoder= hook), so the implementation hashes stay those of the pilot code. The chunked passages
are listed in <index-dir>/chunked_passages.json.

  python src/build_e5_chunked.py --video-ids v01 ... v08 --index-dir index/embeddings/E5-pilot8-001
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

from e5_backend import E5Encoder, normalize_text
from semantic_retriever import ROOT, build_index, default_model_dir, read_json


class ChunkedE5Encoder(E5Encoder):
    def __init__(self, model_dir, config):
        super().__init__(model_dir, config)
        self.chunked: list[dict] = []

    def token_count(self, text: str) -> int:
        formatted = self.config["passage_prefix"] + normalize_text(text)
        return len(self.tokenizer(formatted, add_special_tokens=True, truncation=False, verbose=False)["input_ids"])

    def split(self, text: str) -> list[str]:
        pieces, current = [], []
        units = [line for line in text.splitlines() if line.strip()]
        for unit in units:
            if self.token_count(unit) > self.config["max_tokens"]:
                units_words = unit.split()
                raise ValueError(f"One line alone exceeds the limit ({len(units_words)} words); split rule needs words")
            if current and self.token_count("\n".join(current + [unit])) > self.config["max_tokens"]:
                pieces.append("\n".join(current))
                current = []
            current.append(unit)
        if current:
            pieces.append("\n".join(current))
        return pieces

    def encode(self, texts, *, kind):
        if kind != "passage":
            return super().encode(texts, kind=kind)
        counts = [self.token_count(text) for text in texts]
        short = [index for index, count in enumerate(counts) if count <= self.config["max_tokens"]]
        vectors = np.zeros((len(texts), self.config["embedding_dimension"]), dtype=np.float32)
        if short:
            encoded, _ = super().encode([texts[index] for index in short], kind="passage")
            vectors[short] = encoded
        for index, count in enumerate(counts):
            if count <= self.config["max_tokens"]:
                continue
            chunks = self.split(texts[index])
            encoded, chunk_counts = super().encode(chunks, kind="passage")
            mean = encoded.mean(axis=0)
            vectors[index] = mean / np.linalg.norm(mean)
            counts[index] = max(chunk_counts)
            self.chunked.append({"text_sha256": hashlib.sha256(texts[index].encode("utf-8")).hexdigest(),
                                 "tokens_unsplit": count, "chunk_tokens": chunk_counts})
        return vectors, counts


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--video-ids", nargs="+", required=True)
    parser.add_argument("--index-dir", type=Path, required=True)
    parser.add_argument("--model-dir", type=Path)
    parser.add_argument("--config", type=Path, default=ROOT / "config/e5_pilot.json")
    parser.add_argument("--policy", type=Path, default=ROOT / "config/retrieval_pilot.json")
    args = parser.parse_args()
    config = read_json(args.config)
    model_dir = args.model_dir or default_model_dir()
    encoder = ChunkedE5Encoder(model_dir, config)
    metadata = build_index(args.video_ids, index_dir=args.index_dir, model_dir=model_dir, config=config,
                           policy=read_json(args.policy), encoder=encoder)
    index_dir = Path(args.index_dir).resolve()
    records = read_json(index_dir / "segments.json")
    by_hash = {}
    for row in records:
        for field in ("asr_text", "ocr_text"):
            by_hash.setdefault(hashlib.sha256(row[field].encode("utf-8")).hexdigest(), []).append(f"{row['segment_id']}:{field}")
    for item in encoder.chunked:
        item["segments"] = by_hash.get(item["text_sha256"], [])
    (index_dir / "chunked_passages.json").write_text(json.dumps({
        "rule": "split at line breaks into chunks <= max_tokens (prefix and special tokens included); mean of L2-normalised chunk vectors, then L2-normalised",
        "builder": "src/build_e5_chunked.py", "builder_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "passages": encoder.chunked}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"index_id": metadata["index_id"], "documents": metadata["document_count"],
                      "chunked_passages": len(encoder.chunked)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
