"""Check the expanded app's real media delivery; not a real-browser test."""
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen

from websockets.sync.client import connect
from check_demo_server import collect, frame_digest
from tfidf_retriever import TFIDFRetriever

ROOT = Path(__file__).resolve().parents[1]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    base = "http://127.0.0.1:8501"
    folder = ROOT / "results/pilot_expansion/PILOT4-001"
    output = folder / "server_checks_complete.json"
    if output.exists():
        raise FileExistsError("Preserve previous checks")
    predictions = json.loads((folder / "smoke_predictions.json").read_text(encoding="utf-8"))
    rows = json.loads((ROOT / "index/tfidf/TFIDF-pilot4-001/segments.json").read_text(encoding="utf-8"))
    lookup = {row["segment_id"]: row for row in rows}
    cases = [row for row in predictions if row["method"] == "tfidf" and row["mode"] == "slide"]
    cases += [row for row in predictions if row["method"] == "e5" and row["mode"] == "both" and row["query"] == "Spotify"]
    # A separate source-delivery probe exercises v02, which need not rank first
    # for the broad fixed smoke query Machine Learning. This is not a quality label.
    lexical = TFIDFRetriever(ROOT / "index/tfidf/TFIDF-pilot4-001")
    source_probe = lexical.search("Product-driven", mode="slide")
    assert source_probe and source_probe[0]["video_id"] == "v02"
    cases.append({"method": "tfidf", "query": "Product-driven", "mode": "slide", "results": source_probe,
        "scope": "extra_v02_media_delivery_probe_not_a_relevance_benchmark"})
    checks = []
    with connect(base.replace("http://", "ws://") + "/_stcore/stream", origin=base,
            subprotocols=["streamlit"], open_timeout=10, max_size=8 * 1024 * 1024) as ws:
        initial = collect(ws)
        assert any(element.HasField("markdown") and "4 bài giảng" in element.markdown.body for element in initial)
        widgets = {}
        for element in initial:
            kind = element.WhichOneof("type")
            if kind in ("text_input", "selectbox", "button"):
                widget = getattr(element, kind)
                widgets[widget.id.rsplit("-", 1)[-1]] = widget
        query = widgets["query_input"]
        method = widgets["method_input"]
        mode = widgets["mode_input"]
        submit = next(widget for widget in widgets.values() if getattr(widget, "is_form_submitter", False))
        for case in cases:
            elements = collect(ws, [(query.id, "string_value", case["query"]),
                (method.id, "string_value", method.options[0 if case["method"] == "tfidf" else 1]),
                (mode.id, "string_value", mode.options[{"both": 0, "speech": 1, "slide": 2}[case["mode"]]]),
                (submit.id, "trigger_value", True)])
            selected = lookup[case["results"][0]["segment_id"]]
            video = next(element.video for element in elements if element.HasField("video"))
            assert video.start_time == max(0, int(selected["start"] - 2))
            texts = [element.text.body for element in elements if element.HasField("text")]
            assert selected["asr_text"] in texts and selected["ocr_text"] in texts
            url = base + video.url
            response = urlopen(Request(url, headers={"Range": "bytes=0-1023"}), timeout=15)
            assert response.status == 206 and len(response.read()) == 1024
            actual = frame_digest(url, video.start_time)
            assert actual == frame_digest(str(ROOT / selected["video_path"]), video.start_time)
            checks.append({"method": case["method"], "query": case["query"], "mode": case["mode"],
                "segment_id": selected["segment_id"], "video_id": selected["video_id"],
                "start_time": video.start_time, "http_range_status": 206,
                "decoded_source_frame_equal": True, "asr_ocr_equal": True,
                "query_scope": case.get("scope", "fixed_engineering_smoke")})
    report = {"status": "passed", "scope": "Expanded app real WebSocket, media HTTP and FFmpeg source-frame equality",
        "app_video_count": 4, "checks": checks, "media_video_ids_checked": sorted({row["video_id"] for row in checks}),
        "actual_browser_playback": "not_verified", "human_listening": "not_performed",
        "note": "The expected top hit comes from the saved same-version model output; this tests app integration, not relevance ground truth."}
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(checks), "media_video_ids": report["media_video_ids_checked"]}))


if __name__ == "__main__":
    main()
