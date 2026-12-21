"""Local demo adapter; existing corpora, indexes and ranking stay unchanged."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from threading import RLock

ROOT = Path(__file__).resolve().parents[1]
INDEX_METHODS = ("tfidf", "e5")
METHOD_LABELS = {"tfidf": "TF-IDF", "e5": "Multilingual E5", "rrf": "Lai TF-IDF + E5 (RRF)"}
ALL_LECTURES = "__all__"
MODE_LABELS = {"both": "Kết hợp lời nói và slide", "speech": "Lời nói", "slide": "Chữ trên slide"}


class DemoError(ValueError):
    """An actionable message suitable for the local demo UI."""


def project_path(value: str, *, root: Path = ROOT, must_exist: bool = True) -> Path:
    path = (root / value).resolve()
    if not path.is_relative_to(root.resolve()):
        raise DemoError("Đường dẫn dữ liệu phải nằm trong thư mục đồ án.")
    if must_exist and not path.is_file():
        raise DemoError(f"Chưa tìm thấy file: {value}. Kiểm tra lại dữ liệu trong thư mục đồ án.")
    return path


def load_settings(*, root: Path = ROOT) -> dict:
    settings = json.loads((root / "config/app_pilot.json").read_text(encoding="utf-8"))
    if (settings["schema_version"] != 1 or settings["top_k"] != 5
            or settings["pre_roll_seconds"] != 2 or set(settings["indexes"]) != set(INDEX_METHODS)):
        raise DemoError("Cấu hình demo không hợp lệ. Kiểm tra config/app_pilot.json.")
    return settings


def load_metadata(path: str, *, root: Path = ROOT) -> dict:
    source = project_path(path, root=root)
    result = {}
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["video_id", "title", "video_path", "pdf_path", "duration_seconds"]:
            raise DemoError("Metadata cần đủ 5 cột video_id, title, video_path, pdf_path, duration_seconds.")
        for row in reader:
            if not row["video_id"] or row["video_id"] in result or not row["title"].strip():
                raise DemoError("Metadata có mã video trùng/rỗng hoặc thiếu tiêu đề.")
            duration = float(row["duration_seconds"])
            if not math.isfinite(duration) or duration <= 0:
                raise DemoError("Thời lượng video trong metadata không hợp lệ.")
            row["duration_seconds"] = duration
            result[row["video_id"]] = row
    if not result:
        raise DemoError("Metadata chưa có bài giảng. Hãy chuẩn bị dữ liệu trước khi tìm kiếm.")
    return result


def file_stamp(path: Path) -> tuple:
    info = path.stat()
    return str(path.resolve()), info.st_size, info.st_mtime_ns


def index_context(index_path: str, *, root: Path = ROOT) -> dict:
    """Cheap cache invalidation; retriever performs full hash validation on load."""
    folder = project_path(index_path, root=root, must_exist=False)
    if not (folder / "metadata.json").is_file():
        raise DemoError("Chưa có chỉ mục cho phương pháp này. Hãy hoàn thành bước 6 hoặc kiểm tra config/app_pilot.json.")
    metadata = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
    if metadata["document_count"] <= 0 or not metadata["video_ids"]:
        raise DemoError("Chỉ mục chưa có đoạn tìm kiếm. Hãy xử lý dữ liệu và lập chỉ mục trước.")
    paths = [folder / "metadata.json", *[folder / name for name in metadata["artifacts_sha256"]]]
    for name in metadata["implementation_sha256"]:
        paths.append(project_path(f"src/{name}", root=root))
    for corpus_info in metadata["corpora"].values():
        corpus_path = project_path(corpus_info["path"], root=root)
        paths.append(corpus_path)
        corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
        paths += [project_path(item["path"], root=root) for item in corpus["sources"].values()]
    if "model_identity" in metadata:
        from hybrid_retriever import e5_model_dir
        model_path = e5_model_dir(folder)
        paths += [model_path / name for name in metadata["model_identity"]["files_sha256"]]
    return {"folder": str(folder), "metadata": metadata,
            "signature": tuple(file_stamp(path) for path in dict.fromkeys(paths))}


class SearchResource:
    """A cached retriever guarded against concurrent session mutations."""
    def __init__(self, method: str, index_dir: str):
        if method == "tfidf":
            from tfidf_retriever import TFIDFRetriever
            self.retriever = TFIDFRetriever(Path(index_dir))
        elif method == "e5":
            from hybrid_retriever import e5_model_dir
            from semantic_retriever import SemanticRetriever
            self.retriever = SemanticRetriever(Path(index_dir), model_dir=e5_model_dir(Path(index_dir)))
        else:
            raise DemoError("Phương pháp tìm kiếm không hợp lệ.")
        self.lock = RLock()

    def search(self, query: str, mode: str, top_k: int, video_ids=None):
        with self.lock:
            if video_ids is None:
                return self.retriever.search(query, mode=mode, top_k=top_k)
            from hybrid_retriever import scoped_search
            return scoped_search(self.retriever, query, mode, top_k, video_ids=video_ids)


class HybridResource:
    """RRF over the two cached single-method resources; no second copy of either index."""
    def __init__(self, tfidf: SearchResource, e5: SearchResource):
        from hybrid_retriever import HybridRetriever
        self.parts = (tfidf, e5)
        self.retriever = HybridRetriever(tfidf.retriever, e5.retriever)

    def search(self, query: str, mode: str, top_k: int, video_ids=None):
        with self.parts[0].lock, self.parts[1].lock:
            return self.retriever.search(query, mode=mode, top_k=top_k, video_ids=video_ids)


def prepare_results(rows: list[dict], metadata: dict, pre_roll: int, *, root: Path = ROOT) -> list[dict]:
    """Resolve source metadata and verify playback/evidence before displaying."""
    prepared = []
    for row in rows:
        info = metadata.get(row["video_id"])
        if info is None or info["video_path"] != row["video_path"]:
            raise DemoError("Kết quả không khớp metadata. Hãy kiểm tra và lập lại cả hai chỉ mục trên cùng dữ liệu.")
        start, end = float(row["start"]), float(row["end"])
        if not all(math.isfinite(value) for value in (start, end)) or not 0 <= start < end <= info["duration_seconds"] + 0.1:
            raise DemoError("Mốc phát nằm ngoài thời lượng video trong metadata.")
        video = project_path(info["video_path"], root=root)
        thumbnail = project_path(row["thumbnail"], root=root, must_exist=False) if row.get("thumbnail") else None
        prepared.append({**row, "title": info["title"], "resolved_video": str(video),
            "resolved_thumbnail": str(thumbnail) if thumbnail and thumbnail.is_file() else None,
            "playback_start": max(0, math.floor(start - pre_roll))})
    return prepared


def timestamp(seconds: float) -> str:
    seconds = max(0, math.floor(seconds))
    hours, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    return f"{hours:d}:{minutes:02d}:{seconds:02d}" if hours else f"{minutes:02d}:{seconds:02d}"


def preview(row: dict, mode: str, length: int = 150) -> str:
    fields = ("asr_text",) if mode == "speech" else ("ocr_text",) if mode == "slide" else ("asr_text", "ocr_text")
    text = " ".join(" ".join(row[field].split()) for field in fields if row.get(field))
    return text if len(text) <= length else text[:length].rstrip() + "…"
