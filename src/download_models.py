"""Download only the model files needed for the CPU pilot, at pinned revisions."""

import json
import hashlib
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
config = json.loads((ROOT / "config/environment.local.json").read_text(encoding="utf-8"))
cache = Path(config["model_cache_root"])
cache.mkdir(parents=True, exist_ok=True)
config["asr_model_path"] = str(cache / "whisper-small")
config["embedding_model_path"] = str(cache / "e5-small")
os.environ.setdefault("HF_HOME", str(cache / "huggingface"))
os.environ.setdefault("HF_XET_CACHE", str(cache / "xet"))
os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT", "60")

from huggingface_hub import snapshot_download

models = [
    ("Systran/faster-whisper-small", config["asr_revision"], config["asr_model_path"],
     ["config.json", "model.bin", "tokenizer.json", "vocabulary.txt"]),
    (config["embedding_model"], config["embedding_revision"], config["embedding_model_path"],
     ["config.json", "model.safetensors", "modules.json", "1_Pooling/config.json",
      "sentence_bert_config.json", "sentencepiece.bpe.model", "special_tokens_map.json",
      "tokenizer.json", "tokenizer_config.json"]),
]
weight_hashes = {
    "Systran/faster-whisper-small": ("model.bin", "3e305921506d8872816023e4c273e75d2419fb89b24da97b4fe7bce14170d671"),
    "intfloat/multilingual-e5-small": ("model.safetensors", "1a55775f53449dac10a2bcbc312469fac40b96d53198c407081a831f81c98477"),
}
manifest = []
for repo, revision, folder, files in models:
    model_dir = Path(folder)
    weight, expected = weight_hashes[repo]
    ready = all((model_dir / name).is_file() for name in files)
    if ready:
        with (model_dir / weight).open("rb") as f:
            ready = hashlib.file_digest(f, "sha256").hexdigest() == expected
    if not ready:
        print(f"Downloading {repo} at {revision} into {folder}", flush=True)
        snapshot_download(repo_id=repo, revision=revision, local_dir=folder, allow_patterns=files, max_workers=1)
    with (model_dir / weight).open("rb") as f:
        actual = hashlib.file_digest(f, "sha256").hexdigest()
    if actual != expected:
        raise RuntimeError(f"Model checksum mismatch: {repo}")
    manifest.append({"repo": repo, "revision": revision, "path": folder, "weight_sha256": actual})
    print(f"Ready: {repo}", flush=True)
output = ROOT / "results/environment_check/model_downloads.json"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
