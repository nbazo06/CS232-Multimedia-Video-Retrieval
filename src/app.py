"""Streamlit pilot: query -> ranked evidence -> source video playback."""
from __future__ import annotations

import logging
import mimetypes
from base64 import b64encode
from html import escape
from pathlib import Path
import sys
from time import perf_counter

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
from demo_backend import (ALL_LECTURES, INDEX_METHODS, METHOD_LABELS, MODE_LABELS, DemoError, HybridResource,
    SearchResource, file_stamp, index_context, load_metadata, load_settings, prepare_results, preview, timestamp)

from lecture_ui import library, short_title

LOGGER = logging.getLogger(__name__)


@st.cache_resource(max_entries=2, show_spinner=False)
def get_search_resource(method: str, index_dir: str, signature: tuple):
    return SearchResource(method, index_dir)


@st.cache_resource(max_entries=2, show_spinner=False)
def get_video_bytes(path: str, signature: tuple):
    return Path(path).read_bytes()


def clear_results():
    for key in ("search_run", "selected_segment", "selected_autoplay"):
        st.session_state.pop(key, None)


def select_result(segment_id: str):
    st.session_state.selected_segment = segment_id
    st.session_state.selected_autoplay = True
    st.session_state.playback_nonce = st.session_state.get("playback_nonce", 0) + 1


def render_player(row: dict):
    st.html(f'<div class="now">{escape(row["video_id"].upper())} · {escape(short_title(row["title"]))}</div>')
    st.caption(f"Đoạn {timestamp(row['start'])} – {timestamp(row['end'])} · Phát từ {timestamp(row['playback_start'])} (sớm tối đa 2 giây)")
    try:
        video = get_video_bytes(row["resolved_video"], file_stamp(Path(row["resolved_video"])))
        # A new keyed container remounts the player, including replaying the same hit.
        with st.container(key=f"playback_{st.session_state.get('playback_nonce', 0)}"):
            st.video(video, start_time=row["playback_start"], autoplay=st.session_state.get("selected_autoplay", False))
    except OSError:
        st.error("Không mở được video. Kiểm tra file nguồn rồi tìm lại.")
    tabs = st.tabs(["Lời giảng", "Chữ trên slide", "Ảnh slide"])
    for tab, field, fallback in [(tabs[0], "asr_text", "Chưa có lời giảng."), (tabs[1], "ocr_text", "Chưa có chữ trên slide.")]:
        with tab:
            st.html(f'<div class="transcript">{escape(row[field] or fallback)}</div>')
    with tabs[2]:
        if row["resolved_thumbnail"] and Path(row["resolved_thumbnail"]).is_file():
            st.image(row["resolved_thumbnail"], caption=f"Ảnh trong đoạn tại {timestamp(row['thumbnail_timestamp'])}", width="stretch")
        else:
            st.info("Chưa có ảnh đại diện cho đoạn này.")
    with st.expander("Điểm xếp hạng"):
        st.write(f"Điểm dùng để xếp hạng: {row['score']:.4f}")
        st.caption(f"Lời nói: {row['score_speech']:.4f} · Slide: {row['score_slide']:.4f}")
        if row.get("components"):
            parts = [f"{METHOD_LABELS[name]}: hạng {part['rank'] or 'ngoài danh sách'}"
                     for name, part in row["components"].items()]
            st.caption("Xếp hạng lai = tổng 1/(60 + hạng) của từng phương pháp. " + " · ".join(parts))
        st.caption("Điểm không phải xác suất đúng và không so trực tiếp giữa các phương pháp.")


def main():
    st.set_page_config(page_title="Tìm trong bài giảng", page_icon="🎓", layout="wide")
    st.html(Path(__file__).with_name("lecture.css"))
    try:
        settings = load_settings()
        metadata = load_metadata(settings["metadata_path"])
    except (OSError, ValueError, KeyError) as error:
        st.error(str(error) if isinstance(error, DemoError) else "Chưa đọc được dữ liệu demo. Kiểm tra metadata và config/app_pilot.json.")
        st.stop()
    model = "Medium" if "medium" in settings["indexes"]["tfidf"].lower() else "Small"
    st.html(f"""<div class="brandbar"><div class="wordmark"><div class="logo"><i></i><i></i><i></i><i></i></div>LectureLens</div>
        <div class="stats">CS232 <b>Whisper {model}</b></div></div>""")
    st.html('<div class="headline">Tìm trong bài giảng</div>')
    with st.form("search_form", clear_on_submit=False):
        field, submit = st.columns([5, 1])
        with field:
            query = st.text_input("Bạn muốn tìm nội dung gì?", placeholder="Tìm từ khóa hoặc đặt câu hỏi về bài giảng…",
                                  icon=":material/search:", label_visibility="collapsed", key="query_input")
        with submit:
            submitted = st.form_submit_button("Tìm kiếm", type="primary", width="stretch")
        method_column, mode_column, lecture_column = st.columns([1, 1, 1.22])
        with method_column:
            method = st.selectbox("Phương pháp", list(METHOD_LABELS), format_func=METHOD_LABELS.get, key="method_input")
        with mode_column:
            mode = st.selectbox("Tìm trong", list(MODE_LABELS), format_func=MODE_LABELS.get, key="mode_input")
        with lecture_column:
            lecture = st.selectbox("Bài giảng", [ALL_LECTURES, *metadata], key="lecture_input",
                format_func=lambda value: "Tất cả bài giảng" if value == ALL_LECTURES else f"{value} · {short_title(metadata[value]['title'])}")
    try:
        parts = {name: index_context(settings["indexes"][name])
                 for name in (INDEX_METHODS if method == "rrf" else (method,))}
        if method == "rrf" and parts["tfidf"]["metadata"]["video_ids"] != parts["e5"]["metadata"]["video_ids"]:
            raise DemoError("Hai chỉ mục TF-IDF và E5 không cùng danh sách bài giảng. Hãy lập lại cả hai trên cùng dữ liệu.")
        context = {"parts": parts, "signature": tuple(part["signature"] for part in parts.values())}
        available = next(iter(parts.values()))["metadata"]
        if any(video_id not in metadata for video_id in available["video_ids"]):
            raise DemoError("Metadata thiếu bài giảng đã lập chỉ mục. Kiểm tra lại dữ liệu.")
        if lecture != ALL_LECTURES and lecture not in available["video_ids"]:
            raise DemoError(f"Bài {lecture} chưa được lập chỉ mục. Hãy chọn bài khác hoặc “Tất cả bài giảng”.")
    except (OSError, ValueError, KeyError) as error:
        clear_results()
        st.error(str(error) if isinstance(error, DemoError) else "Chưa nạp được dữ liệu hoặc chỉ mục. Kiểm tra nguồn ASR/OCR, corpus và cache mô hình theo hướng dẫn chạy demo.")
        st.stop()
    if "search_run" in st.session_state and st.session_state.search_run["signature"] != context["signature"]:
        clear_results()
        st.info("Dữ liệu hoặc chỉ mục đã thay đổi. Hãy tìm lại để xem kết quả mới.")
    if submitted:
        clear_results()
        if not query.strip():
            st.warning("Hãy nhập câu truy vấn trước khi tìm kiếm.")
        else:
            try:
                with st.spinner("Đang nạp chỉ mục và tìm đoạn liên quan…"):
                    resources = {name: get_search_resource(name, part["folder"], part["signature"])
                                 for name, part in context["parts"].items()}
                    resource = HybridResource(resources["tfidf"], resources["e5"]) if method == "rrf" else resources[method]
                    started = perf_counter()
                    results = resource.search(query, mode=mode, top_k=settings["top_k"],
                                              video_ids=None if lecture == ALL_LECTURES else [lecture])
                    search_ms = (perf_counter() - started) * 1000
                    results = prepare_results(results, metadata, settings["pre_roll_seconds"])
                st.session_state.search_run = {"query": query.strip(), "method": method, "mode": mode, "lecture": lecture,
                    "results": results, "search_ms": search_ms, "signature": context["signature"]}
                if results:
                    st.session_state.selected_segment = results[0]["segment_id"]
                    st.session_state.selected_autoplay = False
                    st.session_state.playback_nonce = st.session_state.get("playback_nonce", 0) + 1
            except (OSError, ValueError, KeyError, RuntimeError) as error:
                LOGGER.exception("Demo search failed")
                if "exceeds 512 tokens" in str(error):
                    st.error("Câu truy vấn vượt giới hạn 512 token của E5. Hãy viết ngắn hơn; chương trình không tự cắt câu hỏi.")
                else:
                    st.error(str(error) if isinstance(error, DemoError) else "Không thể tìm kiếm với chỉ mục hiện tại. Kiểm tra phiên bản dữ liệu, mô hình và chỉ mục theo hướng dẫn chạy demo.")
    run = st.session_state.get("search_run")
    if run is None:
        library(metadata, available["video_ids"])
        return
    with st.container(key="summary"):
        summary, reset = st.columns([5, 1], vertical_alignment="center")
        with summary:
            where = "Tất cả bài giảng" if run["lecture"] == ALL_LECTURES else f"Chỉ bài {run['lecture']}"
            st.html(f'<div class="now">{len(run["results"])} kết quả cho “{escape(run["query"])}”</div>')
            st.caption(f"{METHOD_LABELS[run['method']]} · {MODE_LABELS[run['mode']]} · {where} · {run['search_ms']:.0f} ms")
        with reset:
            st.button("Thư viện", key="back_library", icon=":material/grid_view:", on_click=clear_results, width="stretch")
    if not run["results"]:
        st.info("Chưa tìm thấy đoạn phù hợp. Hãy thử cách diễn đạt khác hoặc chế độ kết hợp.")
        return
    with st.container(key="workspace"):
        result_column, player_column = st.columns([.85, 1.25])
        with result_column, st.container(key="hits"):
            for position, row in enumerate(run["results"], 1):
                selected = row["segment_id"] == st.session_state.get("selected_segment")
                with st.container(key=f"hit_{position}"):
                    start = timestamp(row["start"])
                    thumb = thumbnail_html(row.get("resolved_thumbnail"))
                    st.html(f"""<div class="hit {'active' if selected else ''}">{thumb}<div class="hit-info">
                        <div class="hit-title"><span>#{position} · {escape(row['video_id'].upper())}</span>
                        <span>{'↻ Phát lại' if selected else '▶ Phát'} · {start}</span></div>
                        <strong>{escape(short_title(row['title']))}</strong>
                        <div class="snip">{escape(preview(row,run['mode']))}</div></div></div>""")
                    st.button(f"Phát đoạn {position} · {start}", key=f"play_{row['segment_id']}",
                              width="stretch", on_click=select_result, args=(row["segment_id"],))
        with player_column, st.container(key="player"):
            selected = next((row for row in run["results"] if row["segment_id"] == st.session_state.get("selected_segment")), run["results"][0])
            render_player(selected)


def thumbnail_html(path):
    if not path or not Path(path).is_file():
        return ""
    mime = mimetypes.guess_type(path)[0]
    if mime not in ("image/png", "image/jpeg", "image/webp"):
        return ""
    try:
        encoded = b64encode(Path(path).read_bytes()).decode("ascii")
    except OSError:
        return ""
    return f'<img alt="" src="data:{mime};base64,{encoded}">'


if __name__ == "__main__":
    main()
