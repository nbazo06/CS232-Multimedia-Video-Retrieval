"""Human annotation workspace, isolated from retrieval predictions and model prompts."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
from app import get_video_bytes
from demo_backend import file_stamp, load_metadata, project_path
from query_annotations import (csv_text, load_working, metadata_durations, save_working,
    validate, working_digest)


def numeric_or_none(value):
    return None if value in ("", None) else float(value)


def main():
    st.set_page_config(page_title="Gán nhãn truy vấn development", page_icon="📝", layout="wide")
    st.title("Gán nhãn truy vấn development")
    st.write("Xem video gốc, viết/chỉnh câu hỏi và ghi mọi khoảng đáp án liên quan. Người còn lại kiểm tra chéo.")
    st.info("20 câu hiện là gợi ý của trợ lý, chưa phải câu hỏi do nhóm viết hoặc đáp án chuẩn. Các mốc và nguồn bằng chứng đều để trống. Trang này không hiển thị thứ hạng TF-IDF/E5 để gợi đáp án.")
    metadata = load_metadata("data/pilots/metadata.csv")
    if "annotation" not in st.session_state:
        st.session_state.annotation = load_working()
        st.session_state.annotation_digest = working_digest()
    if st.button("Nạp lại bản đang làm từ đĩa"):
        st.session_state.pop("annotation", None)
        st.session_state.pop("annotation_digest", None)
        st.rerun()
    state = st.session_state.annotation
    manifest = {row["query_id"]: row for row in state["draft_manifest"]["queries"]}
    question_ids = list(dict.fromkeys(row["query_id"] for row in state["rows"]))
    query_id = st.selectbox("Câu cần làm", question_ids,
        format_func=lambda key: f"{key} · giao {manifest[key]['assigned_author']} · {manifest[key]['proposed_video_id']}")
    answers = [row for row in state["rows"] if row["query_id"] == query_id]
    review = state["reviews"].get(query_id, {})
    viewer, editor = st.columns([1, 1.05], gap="large")
    with viewer:
        video_id = st.selectbox("Video gốc để đối chiếu", list(metadata),
            index=list(metadata).index(manifest[query_id]["proposed_video_id"]),
            format_func=lambda key: f"{key} · {metadata[key]['title']}", key=f"source_{query_id}")
        seconds = st.number_input("Xem từ giây (tự chọn, không phải đáp án)", min_value=0,
            max_value=int(metadata[video_id]["duration_seconds"]), value=0, step=1, key=f"seek_{query_id}_{video_id}")
        video = project_path(metadata[video_id]["video_path"])
        with st.container(key=f"annotation_video_{query_id}_{video_id}_{seconds}"):
            st.video(get_video_bytes(str(video), file_stamp(video)), start_time=seconds)
        st.caption("Đọc đồng hồ trên trình phát để nhập mốc. Đáp án có thể nằm ở nhiều khoảng/video; thêm từng dòng, không làm tròn về cửa sổ tìm kiếm 30 giây.")
    with editor:
        with st.form(f"annotation_{query_id}"):
            query = st.text_area("Câu truy vấn do nhóm viết/chỉnh", value=answers[0]["query"])
            query_type = st.selectbox("Kiểu diễn đạt", ["keyword", "paraphrase"],
                index=["keyword", "paraphrase"].index(answers[0]["query_type"]))
            st.caption("Nguồn bằng chứng speech/slide/both là thuộc tính của đáp án, độc lập với keyword/paraphrase.")
            intervals = []
            for index, answer in enumerate(answers):
                st.markdown(f"**Khoảng đáp án {index + 1}**")
                cols = st.columns([1, 1, 1])
                with cols[0]:
                    interval_video = st.selectbox("Video", list(metadata), index=list(metadata).index(answer["video_id"]), key=f"answer_video_{query_id}_{index}")
                with cols[1]:
                    start = st.number_input("Bắt đầu (giây)", min_value=0.0, value=numeric_or_none(answer["start_seconds"]), step=0.1, format="%.3f", key=f"start_{query_id}_{index}")
                with cols[2]:
                    end = st.number_input("Kết thúc (giây)", min_value=0.0, value=numeric_or_none(answer["end_seconds"]), step=0.1, format="%.3f", key=f"end_{query_id}_{index}")
                sources = ["speech", "slide", "both"]
                evidence = st.selectbox("Nguồn bằng chứng", sources,
                    index=sources.index(answer["evidence_source"]) if answer["evidence_source"] in sources else None,
                    placeholder="Xác minh từ video rồi chọn", key=f"evidence_{query_id}_{index}")
                remove = st.checkbox("Bỏ khoảng này khi lưu", key=f"remove_{query_id}_{index}")
                if not remove:
                    intervals.append({"video_id": interval_video, "start_seconds": "" if start is None else start,
                        "end_seconds": "" if end is None else end, "evidence_source": evidence or ""})
            author = st.text_input("Người viết/chỉnh câu hỏi", value=review.get("author", manifest[query_id]["assigned_author"]))
            reviewer = st.text_input("Người kiểm tra chéo", value=review.get("reviewer", ""))
            human = st.checkbox("Người viết đã xem video và tự viết hoặc chỉnh câu hỏi này", value=review.get("human_question_confirmed", False))
            source = st.checkbox("Đã xác minh các khoảng đáp án và nguồn bằng chứng từ video gốc", value=review.get("source_video_verified", False))
            cross = st.checkbox("Người còn lại đã kiểm tra chéo câu hỏi và mọi khoảng đáp án", value=review.get("cross_reviewed", False))
            note = st.text_area("Ghi chú khi còn tranh luận/lỗi nguồn", value=review.get("note", ""))
            saved = st.form_submit_button("Lưu câu này", type="primary")
            add_interval = st.form_submit_button("Lưu và thêm một khoảng đáp án")
        if saved or add_interval:
            replacement = [{"query_id": query_id, "query": query.strip(), "query_type": query_type,
                **row} for row in intervals]
            if add_interval:
                replacement.append({"query_id": query_id, "query": query.strip(), "query_type": query_type,
                    "video_id": video_id, "start_seconds": "", "end_seconds": "", "evidence_source": ""})
            if not replacement:
                st.error("Cần ít nhất một dòng để giữ câu hỏi. Nếu chưa có đáp án, để trống thời gian.")
            else:
                if review.get("cross_reviewed") and (csv_text(answers) != csv_text(replacement)
                        or author.strip() != review.get("author") or reviewer.strip() != review.get("reviewer")):
                    cross = False
                    st.info("Câu hỏi/đáp án hoặc người phụ trách đã đổi; đã bỏ xác nhận kiểm tra chéo để người còn lại xem lại.")
                candidate = {**state, "rows": [row for row in state["rows"] if row["query_id"] != query_id] + replacement,
                    "reviews": {**state["reviews"], query_id: {"author": author.strip(), "reviewer": reviewer.strip(),
                        "human_question_confirmed": human, "source_video_verified": source, "cross_reviewed": cross,
                        "note": note, "updated_at_utc": datetime.now(timezone.utc).isoformat()}}}
                order = {key: index for index, key in enumerate(manifest)}
                candidate["rows"].sort(key=lambda row: order[row["query_id"]])
                try:
                    digest = save_working(candidate, st.session_state.annotation_digest)
                    st.session_state.annotation = state = candidate
                    st.session_state.annotation_digest = digest
                    st.success("Đã lưu bản đang làm; các lần ghi trước được giữ riêng trong lịch sử.")
                    if add_interval:
                        st.rerun()
                except ValueError as error:
                    st.error(str(error))
    report = validate(state["rows"], state["reviews"], metadata_durations())
    st.divider()
    st.caption(f"{report['query_count']} câu · keyword: {report['query_types'].get('keyword', 0)} · paraphrase: {report['query_types'].get('paraphrase', 0)}. Mục tiêu khoảng 10 câu mỗi kiểu.")
    if report["ready_for_evaluation"]:
        st.success("Đã đủ 20 câu, mốc đáp án hợp lệ và xác nhận kiểm tra chéo được ghi nhận. Có thể xuất CSV và nhật ký duyệt để bước 9 kiểm tra tiếp.")
    else:
        pending = len({row.get("query_id") for row in report["issues"] if row.get("query_id")})
        st.warning(f"Chưa sẵn sàng đánh giá: {pending} câu còn thiếu mốc/nguồn hoặc xác nhận. Chỉ lưu bản đang làm, chưa coi là đáp án chuẩn.")
    buttons = st.columns(3)
    with buttons[0]:
        st.download_button("Tải bản đang làm (JSON)", json.dumps(state, ensure_ascii=False, indent=2, allow_nan=False),
            file_name="annotation_working.json", mime="application/json")
    with buttons[1]:
        st.download_button("Xuất CSV đã chốt", "\ufeff" + csv_text(state["rows"]), file_name="queries_dev.csv",
            mime="text/csv", disabled=not report["ready_for_evaluation"])
    with buttons[2]:
        st.download_button("Xuất nhật ký duyệt (JSON)", json.dumps({"reviews": state["reviews"]}, ensure_ascii=False, indent=2),
            file_name="queries_dev_reviews.json", mime="application/json", disabled=not report["ready_for_evaluation"])
    with st.expander("Các mục còn thiếu"):
        for issue in report["issues"]:
            st.caption(f"{issue.get('query_id', 'Toàn bộ tập')}: {issue['problem']}")


if __name__ == "__main__":
    main()
