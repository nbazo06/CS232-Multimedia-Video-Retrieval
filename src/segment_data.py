"""Shared corpus reader for both retrieval methods; no model-specific processing."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
HASH_FIELDS = ("schema_version", "video_id", "duration_seconds", "config", "sources", "segments")


def normalize_text(text: str) -> str:
    """Keep accents, case and punctuation; normalize Unicode and whitespace only."""
    return " ".join(unicodedata.normalize("NFC", text).split())


def canonical_sha256(value: object) -> str:
    serialized = json.dumps(value, ensure_ascii=False, sort_keys=True,
                            separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(serialized).hexdigest()


def corpus_digest(corpus: dict) -> str:
    return canonical_sha256({key: corpus[key] for key in HASH_FIELDS})


def validate_corpus(corpus: dict) -> None:
    if corpus["schema_version"] != 1:
        raise ValueError("Unsupported corpus schema")
    if corpus_digest(corpus) != corpus["corpus_id"]:
        raise ValueError("Corpus checksum mismatch: rebuild the shared corpus")
    duration = corpus["duration_seconds"]
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid corpus duration")
    identifiers = set()
    previous_start = -1
    for row in corpus["segments"]:
        if row["video_id"] != corpus["video_id"] or row["segment_id"] in identifiers:
            raise ValueError("Duplicate segment ID or inconsistent video ID")
        identifiers.add(row["segment_id"])
        start, end = row["start"], row["end"]
        if not all(math.isfinite(v) for v in (start, end)) or not 0 <= start < end <= duration:
            raise ValueError("Invalid segment time bounds")
        if start <= previous_start:
            raise ValueError("Segments must be in chronological order")
        previous_start = start
        expected = "\n".join(text for text in (row["asr_text"], row["ocr_text"]) if text)
        if row["search_text"] != expected:
            raise ValueError("search_text does not match the two modalities")
        if row["source_flags"] != {"asr": bool(row["asr_text"]), "ocr": bool(row["ocr_text"])}:
            raise ValueError("Incorrect source flags")
        if not start <= row["thumbnail_timestamp"] < end:
            raise ValueError("Thumbnail must be inside its search segment")


def load_corpus(video_id: str = "v01", *, root: Path = ROOT) -> dict:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", video_id):
        raise ValueError("Invalid video ID")
    path = root / "processed/segments" / f"{video_id}.json"
    corpus = json.loads(path.read_text(encoding="utf-8"))
    validate_corpus(corpus)
    if corpus["video_id"] != video_id:
        raise ValueError("Unexpected video ID in corpus")
    # Prevent either method from silently using a stale corpus after ASR/OCR changes.
    for source in corpus["sources"].values():
        if hashlib.sha256((root / source["path"]).read_bytes()).hexdigest() != source["sha256"]:
            raise ValueError(f"Source changed: {source['path']}; rebuild the shared corpus")
    return corpus


def load_search_documents(video_ids=("v01",), mode: str = "both", *, root: Path = ROOT) -> list[dict]:
    """Return identical candidates/text for TF-IDF and E5 in the selected mode.

    Empty documents in that mode are omitted, but remain in the source corpus.
    Apply the E5 passage prefix only after calling this shared reader.
    """
    fields = {"asr": "asr_text", "ocr": "ocr_text", "both": "search_text"}
    if mode not in fields:
        raise ValueError("mode must be asr, ocr or both")
    if isinstance(video_ids, str):
        video_ids = (video_ids,)
    if len(set(video_ids)) != len(video_ids):
        raise ValueError("Duplicate video IDs")
    documents = []
    for video_id in video_ids:
        corpus = load_corpus(video_id, root=root)
        for row in corpus["segments"]:
            text = row[fields[mode]]
            if text:
                documents.append({"segment_id": row["segment_id"], "video_id": video_id,
                                  "start": row["start"], "end": row["end"], "text": text,
                                  "corpus_id": corpus["corpus_id"]})
    return documents
