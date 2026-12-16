"""Pinned local E5 encoder: prefixes, token audit, masked mean pooling and L2."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from segment_data import normalize_text

MODEL_FILES = ("config.json", "model.safetensors", "tokenizer.json", "tokenizer_config.json",
               "special_tokens_map.json", "sentencepiece.bpe.model", "modules.json",
               "sentence_bert_config.json", "1_Pooling/config.json")


def validate_config(config):
    required = {"schema_version": 1, "model": "intfloat/multilingual-e5-small",
        "revision": "614241f622f53c4eeff9890bdc4f31cfecc418b3",
        "weight_sha256": "1a55775f53449dac10a2bcbc312469fac40b96d53198c407081a831f81c98477",
        "normalization": "NFC_whitespace", "query_prefix": "query: ", "passage_prefix": "passage: ",
        "pooling": "attention_mask_mean", "normalize_embeddings": True, "embedding_dimension": 384,
        "max_tokens": 512, "overflow_policy": "error", "device": "cpu", "dtype": "float32",
        "attention_implementation": "eager"}
    if any(config.get(key) != value for key, value in required.items()):
        raise ValueError("Unsupported pinned E5 baseline configuration")
    for key in ("cpu_threads", "batch_size"):
        if isinstance(config[key], bool) or not isinstance(config[key], int) or config[key] <= 0:
            raise ValueError(f"{key} must be a positive integer")


def model_identity(model_dir: Path, config: dict) -> dict:
    files = {}
    for name in MODEL_FILES:
        path = model_dir / name
        if not path.is_file():
            raise FileNotFoundError(f"Missing cached E5 model file: {path}; run src/download_models.py")
        with path.open("rb") as stream:
            files[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    if files["model.safetensors"] != config["weight_sha256"]:
        raise ValueError("E5 weight checksum differs from the pinned revision")
    local_config = json.loads((model_dir / "config.json").read_text(encoding="utf-8"))
    if local_config["hidden_size"] != config["embedding_dimension"] or local_config["max_position_embeddings"] != config["max_tokens"]:
        raise ValueError("E5 dimension/token limit does not match the local model")
    return {"model": config["model"], "revision": config["revision"], "files_sha256": files}


def masked_mean_normalize(hidden, attention_mask):
    import torch.nn.functional as functional
    masked = hidden.masked_fill(~attention_mask[..., None].bool(), 0.0)
    pooled = masked.sum(dim=1) / attention_mask.sum(dim=1).clamp(min=1)[..., None]
    return functional.normalize(pooled, p=2, dim=1)


class E5Encoder:
    def __init__(self, model_dir: Path, config: dict):
        validate_config(config)
        self.config, self.model_dir = config, Path(model_dir).resolve()
        self.identity = model_identity(self.model_dir, config)
        import torch
        from transformers import AutoModel, AutoTokenizer
        self.torch = torch
        torch.set_num_threads(config["cpu_threads"])
        self.tokenizer = AutoTokenizer.from_pretrained(str(self.model_dir), local_files_only=True)
        self.model = AutoModel.from_pretrained(str(self.model_dir), local_files_only=True,
            use_safetensors=True, attn_implementation=config["attention_implementation"])
        self.model.to(device="cpu", dtype=torch.float32).eval()
        self.encode_calls = {"query": 0, "passage": 0}

    def prepare(self, texts: list[str], kind: str):
        if kind not in ("query", "passage"):
            raise ValueError("Encoding kind must be query or passage")
        normalized = [normalize_text(text) for text in texts]
        if any(not text for text in normalized):
            raise ValueError("Do not embed empty text; empty sources must remain zero vectors")
        formatted = [self.config[f"{kind}_prefix"] + text for text in normalized]
        encoded = self.tokenizer(formatted, add_special_tokens=True, truncation=False,
                                 return_attention_mask=False, verbose=False)
        counts = [len(ids) for ids in encoded["input_ids"]]
        if any(count > self.config["max_tokens"] for count in counts):
            raise ValueError(f"E5 {kind} exceeds {self.config['max_tokens']} tokens including prefix/special tokens: {max(counts)}. Shorten the query or create a new shared segment version; no text was truncated.")
        return formatted, counts

    def encode(self, texts: list[str], *, kind: str):
        if not texts:
            return np.zeros((0, self.config["embedding_dimension"]), dtype=np.float32), []
        formatted, counts = self.prepare(texts, kind)
        vectors = []
        with self.torch.inference_mode():
            for offset in range(0, len(formatted), self.config["batch_size"]):
                batch = self.tokenizer(formatted[offset:offset + self.config["batch_size"]],
                    padding=True, truncation=False, return_tensors="pt")
                hidden = self.model(**batch).last_hidden_state
                vectors.append(masked_mean_normalize(hidden, batch["attention_mask"]).cpu().numpy())
        self.encode_calls[kind] += len(texts)
        return np.concatenate(vectors).astype(np.float32, copy=False), counts
