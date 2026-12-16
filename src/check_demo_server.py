"""Integration probe for the running local Streamlit server, not a browser test."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from urllib.request import Request, urlopen

from websockets.sync.client import connect
from streamlit.proto.BackMsg_pb2 import BackMsg
from streamlit.proto.ForwardMsg_pb2 import ForwardMsg

ROOT = Path(__file__).resolve().parents[1]


def collect(ws, state=None):
    message = BackMsg()
    message.rerun_script.query_string = ""
    if state:
        for identifier, kind, value in state:
            widget = message.rerun_script.widget_states.widgets.add(id=identifier)
            setattr(widget, kind, value)
    ws.send(message.SerializeToString())
    elements = []
    for _ in range(1000):
        result = ForwardMsg.FromString(ws.recv(timeout=60))
        if result.HasField("delta") and result.delta.HasField("new_element"):
            element = result.delta.new_element
            assert element.WhichOneof("type") != "exception", element
            elements.append(element)
        if result.HasField("script_finished"):
            assert result.script_finished == 0, result
            return elements
    raise RuntimeError("Server did not complete the app run")


def frame_digest(source: str, seconds: int) -> str:
    command = ["ffmpeg", "-v", "error", "-ss", str(seconds), "-i", source,
        "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"]
    result = subprocess.run(command, capture_output=True, check=True, timeout=45)
    assert len(result.stdout) == 1920 * 1080 * 3
    return hashlib.sha256(result.stdout).hexdigest()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8501")
    parser.add_argument("--output", type=Path, default=ROOT / "results/demo/APP-v01-001/server_checks.json")
    args = parser.parse_args()
    args.output = args.output.resolve()
    if not args.output.is_relative_to(ROOT):
        parser.error("Keep the probe evidence inside the project")
    if args.output.exists():
        parser.error("Use a new output path; preserve existing evidence")
    base = args.url.rstrip("/")
    assert base.startswith("http://127.0.0.1:"), "Probe only the local demo"
    health = urlopen(base + "/_stcore/health", timeout=10)
    assert health.status == 200 and health.read() == b"ok"
    predictions = json.loads((ROOT / "results/tfidf/TFIDF-v01-001/predictions.json").read_text(encoding="utf-8"))
    e5_predictions = json.loads((ROOT / "results/embeddings/E5-v01-001/predictions.json").read_text(encoding="utf-8"))
    cases = [row for row in predictions["queries"][:6] if row["query"] != "Spotify"]
    checks, widgets = [], {}
    with connect(base.replace("http://", "ws://") + "/_stcore/stream", origin=base,
            subprotocols=["streamlit"], open_timeout=10, max_size=8 * 1024 * 1024) as ws:
        elements = collect(ws)
        for element in elements:
            kind = element.WhichOneof("type")
            if kind in ("text_input", "selectbox", "button"):
                widget = getattr(element, kind)
                widgets[widget.id.rsplit("-", 1)[-1]] = widget
        query_id = widgets["query_input"].id
        method_widget = widgets["method_input"]
        mode_widget = widgets["mode_input"]
        submit_id = next(widget.id for widget in widgets.values() if getattr(widget, "is_form_submitter", False))
        cases += [next(row for row in predictions["queries"] if row["query"] == "Spotify")]
        for case in cases:
            method = "e5" if case["query"] == "Spotify" else "tfidf"
            elements = collect(ws, [(query_id, "string_value", case["query"]),
                (method_widget.id, "string_value", method_widget.options[1 if method == "e5" else 0]),
                (mode_widget.id, "string_value", mode_widget.options[0]),
                (submit_id, "trigger_value", True)])
            videos = [element.video for element in elements if element.HasField("video")]
            assert len(videos) == 1
            video = videos[0]
            baseline_case = next(row for row in e5_predictions["queries"] if row["query"] == case["query"]) if method == "e5" else case
            expected = next(run for run in baseline_case["runs"] if run["mode"] == "both")["results"][0]
            assert video.start_time == max(0, int(expected["start"] - 2))
            texts = [element.text.body for element in elements if element.HasField("text")]
            assert expected["asr_text"] in texts and expected["ocr_text"] in texts
            media_url = base + video.url
            partial = urlopen(Request(media_url, headers={"Range": "bytes=0-1023"}), timeout=15)
            assert partial.status == 206 and len(partial.read()) == 1024
            assert partial.headers["Content-Type"].startswith("video/mp4")
            media_hash = None
            if not checks:
                response = urlopen(media_url, timeout=20)
                digest = hashlib.sha256()
                while chunk := response.read(1024 * 1024):
                    digest.update(chunk)
                with (ROOT / expected["video_path"]).open("rb") as stream:
                    source_hash = hashlib.file_digest(stream, "sha256").hexdigest()
                media_hash = digest.hexdigest()
                assert media_hash == source_hash
            local_frame = frame_digest(str(ROOT / expected["video_path"]), video.start_time)
            server_frame = frame_digest(media_url, video.start_time)
            assert local_frame == server_frame
            checks.append({"query": case["query"], "method": method, "mode": "both",
                "segment_id": expected["segment_id"], "segment_start": expected["start"],
                "player_start_time": video.start_time, "media_url": video.url,
                "http_range_status": partial.status, "frame_at_start_sha256": server_frame,
                "server_and_source_frame_equal": True, "whole_video_sha256_checked": media_hash,
                "raw_asr_ocr_match_frozen_result": True})
    report = {"status": "passed", "scope": "Real local server WebSocket + media HTTP + FFmpeg decoding, not browser playback or relevance judgement",
        "implementation_sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            for name in ("src/app.py", "src/demo_backend.py", "src/check_demo_server.py", "config/app_pilot.json", ".streamlit/config.toml")},
        "url": base, "health_status": 200, "search_cases": checks,
        "actual_browser_playback": "not_tested_browser_access_host_unavailable",
        "note": "Five TF-IDF hits and one E5 hit; same query IDs, ranking and data as existing baselines. No UI renderer, autoplay or human listening claims."}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": len(checks), "frame_checks": len(checks),
        "browser_playback": report["actual_browser_playback"], "output": str(args.output.relative_to(ROOT))}, indent=2))


if __name__ == "__main__":
    main()
