"""Preserve an experiment's configs, outputs and evidence without overwriting history."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]


def file_sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def project_file(value: str) -> Path:
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ValueError(f"Expected a file inside the project: {value}")
    return path


def write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def record(spec_path: Path) -> Path:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    experiment_id = spec["experiment_id"]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", experiment_id):
        raise ValueError("Invalid experiment ID")
    if spec["status"] not in ("baseline", "completed", "rejected"):
        raise ValueError("Only completed work or a measured baseline can be archived; keep plans in the journal")
    for field in ("title", "problem", "change", "evaluation_scope", "metrics", "decision", "limitations"):
        if field not in spec:
            raise ValueError(f"Missing experiment field: {field}")
    # Validate the complete file list before creating a new archive folder.
    snapshots = [project_file(value) for value in spec["snapshot_files"]]
    references = [project_file(value) for value in spec.get("reference_files", [])]
    if not snapshots or len(set(snapshots + references)) != len(snapshots + references):
        raise ValueError("Need snapshot files and no duplicate file entries")
    output = ROOT / "results/experiments" / experiment_id
    if output.exists():
        raise FileExistsError(f"History already exists: {output}; choose a new experiment ID")
    output.mkdir(parents=True, exist_ok=False)
    (output / "experiment.json").write_bytes(spec_path.read_bytes())
    captured_at = datetime.now(timezone.utc).isoformat()
    manifest = {"schema_version": 1, "experiment_id": experiment_id,
                "captured_at_utc": captured_at,
                "event_date": spec.get("event_date"),
                "retrospective": spec.get("retrospective", False),
                "source_spec": spec_path.relative_to(ROOT).as_posix(),
                "source_spec_sha256": file_sha256(spec_path), "files": [],
                "note": "Snapshots preserve bytes at capture time. References preserve hashes only, not file contents. Historical execution timestamps/code versions are not inferred."}
    for mode, paths in (("snapshot", snapshots), ("reference", references)):
        for path in paths:
            relative = path.relative_to(ROOT)
            stat = path.stat()
            item = {"source_path": relative.as_posix(), "mode": mode,
                    "size_bytes": stat.st_size, "source_mtime_ns": stat.st_mtime_ns}
            if mode == "snapshot":
                data = path.read_bytes()
                digest = hashlib.sha256(data).hexdigest()
                target = output / "files" / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                item["snapshot_path"] = target.relative_to(output).as_posix()
                if file_sha256(target) != digest:
                    raise ValueError(f"Snapshot checksum failed: {relative}")
            else:
                digest = file_sha256(path)
            if file_sha256(path) != digest or path.stat().st_mtime_ns != stat.st_mtime_ns:
                raise ValueError(f"Source changed during capture: {relative}; archive is incomplete")
            item["sha256"] = digest
            manifest["files"].append(item)
    write_json(output / "metrics.json", {"experiment_id": experiment_id, "status": spec["status"],
        "evaluation_scope": spec["evaluation_scope"], "metrics": spec["metrics"],
        "decision": spec["decision"], "limitations": spec["limitations"]})
    write_json(output / "manifest.json", manifest)
    return output


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, help="Experiment JSON specification relative to the project")
    args = parser.parse_args()
    try:
        output = record(project_file(args.spec))
    except (ValueError, FileExistsError, KeyError) as error:
        parser.error(str(error))
    print(output.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
