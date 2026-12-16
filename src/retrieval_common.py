"""Ranking policy shared by lexical retrieval and the future E5 retriever."""
from __future__ import annotations

import math

MODES = ("speech", "slide", "both")


def validate_policy(policy: dict) -> None:
    weights = policy["weights"]
    if set(weights) != {"speech", "slide"} or any(isinstance(v, bool) or not math.isfinite(v) or v < 0 for v in weights.values()):
        raise ValueError("Expected nonnegative finite speech/slide weights")
    if not math.isclose(sum(weights.values()), 1.0, abs_tol=1e-9):
        raise ValueError("Speech and slide weights must sum to one")
    minimum = policy["minimum_score_exclusive"]
    threshold = policy["deduplication"]["overlap_over_shorter_threshold"]
    if not math.isfinite(minimum) or not 0 <= minimum < 1 or not math.isfinite(threshold) or not 0 < threshold <= 1:
        raise ValueError("Invalid minimum score or overlap threshold")


def validate_search_arguments(query: str, mode: str, top_k: int) -> None:
    if not isinstance(query, str):
        raise ValueError("query must be a string")
    if mode not in MODES:
        raise ValueError("mode must be speech, slide or both")
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k <= 0:
        raise ValueError("top_k must be a positive integer")


def overlap_over_shorter(first: dict, second: dict) -> float:
    if first["video_id"] != second["video_id"]:
        return 0.0
    intersection = max(0.0, min(first["end"], second["end"]) - max(first["start"], second["start"]))
    return intersection / min(first["end"] - first["start"], second["end"] - second["start"])


def slide_dominates(row: dict, mode: str, policy: dict) -> bool:
    if mode == "slide":
        return row["score_slide"] > 0
    if mode != "both" or row["score_slide"] <= 0:
        return False
    if not policy["deduplication"]["require_slide_dominance_in_both"]:
        return True
    weights = policy["weights"]
    return weights["slide"] * row["score_slide"] >= weights["speech"] * row["score_speech"]


def rank_candidates(candidates: list[dict], mode: str, top_k: int, policy: dict,
                    *, deduplicate: bool | None = None) -> list[dict]:
    """Greedy suppression after sorting by score; shared states refer to occurrences.

    Revisited slides with new state IDs are not collapsed solely for identical text.
    A speech-dominated result is not collapsed merely for sharing an OCR slide.
    """
    enabled = policy["deduplication"]["enabled"] if deduplicate is None else deduplicate
    ordered = sorted((row for row in candidates if math.isfinite(row["score"]) and row["score"] > policy["minimum_score_exclusive"]),
                     key=lambda row: (-row["score"], row["video_id"], row["start"], row["segment_id"]))
    selected = []
    for row in ordered:
        repeated = False
        if enabled:
            for previous in selected:
                if row["video_id"] != previous["video_id"]:
                    continue
                if overlap_over_shorter(row, previous) >= policy["deduplication"]["overlap_over_shorter_threshold"]:
                    repeated = True
                    break
                if (policy["deduplication"]["collapse_shared_slide_state"]
                        and slide_dominates(row, mode, policy) and slide_dominates(previous, mode, policy)
                        and set(row["ocr_state_ids"]).intersection(previous["ocr_state_ids"])):
                    repeated = True
                    break
        if not repeated:
            selected.append(row)
            if len(selected) == top_k:
                break
    return selected
