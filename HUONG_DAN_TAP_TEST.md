# Hướng dẫn tạo tập test (bước 10)

Tập test dùng để báo cáo kết quả cuối. Khác bộ development 20 câu, tập test phải:

1. **Do nhóm tự viết**, sau khi xem video, không lấy câu do trợ lý AI gợi ý.
2. **Viết trước khi chạy tìm kiếm** trên các video đó, và không sửa câu hay nhãn sau khi xem kết quả.
3. **Chỉ dùng các bài mới** (v05 trở đi), để không trùng chủ đề với bộ development.

## Số lượng gợi ý

| Mục | Gợi ý |
| --- | --- |
| Số câu | 40–60 (10–15 câu mỗi bài v05–v08) |
| Kiểu câu | Khoảng nửa từ khóa (`keyword`), nửa diễn đạt lại (`paraphrase`) |
| Nguồn bằng chứng | Có cả câu chỉ nghe trong lời giảng (`speech`), chỉ thấy trên slide (`slide`) và cả hai (`both`) |
| Độ dài đáp án | Ưu tiên khoảng 20 giây – 3 phút; tránh khoảng dài hơn 5 phút |
| Phân công | Mỗi người viết một nửa, người kia kiểm tra chéo |

Câu diễn đạt lại nên dùng từ khác với slide, ví dụ "làm sao chọn số cụm phù hợp" thay cho "Elbow method".

## Cách điền

Chép [data/pilots/queries_test.template.csv](data/pilots/queries_test.template.csv) thành `data/pilots/queries_test.csv`. Mỗi dòng là một khoảng đáp án; một câu có nhiều chỗ đúng thì thêm nhiều dòng cùng `query_id`.

| Cột | Ý nghĩa |
| --- | --- |
| `query_id` | `test01`, `test02`, … |
| `query` | Câu hỏi đúng như người dùng gõ |
| `video_id` | Video chứa đáp án |
| `start_seconds`, `end_seconds` | Mốc giây trên video gốc, lấy khi xem video |
| `query_type` | `keyword` hoặc `paraphrase` |
| `evidence_source` | `speech`, `slide` hoặc `both` |

Sau đó tạo `data/pilots/queries_test_reviews.json` ghi người viết và người kiểm tra chéo:

```json
{"reviews": {"test01": {"author": "A", "reviewer": "B", "human_question_confirmed": true,
                        "source_video_verified": true, "cross_reviewed": true}}}
```

## Kiểm tra và chạy

```powershell
.\.venv\Scripts\python.exe -X utf8 src/query_annotations.py --csv data/pilots/queries_test.csv --reviews data/pilots/queries_test_reviews.json --allow-draft
.\.venv\Scripts\python.exe -X utf8 src/evaluate.py --eval-id EVAL-test-001 --queries data/pilots/queries_test.csv --reviews data/pilots/queries_test_reviews.json --tfidf-index <chỉ mục mới> --e5-index <chỉ mục mới>
```

Validator độc lập mặc định đòi đủ 20 câu và có câu cho mọi video (vì viết cho bộ dev), nên với tập test hãy dùng `--allow-draft` và chỉ xem các lỗi khác ngoài hai lỗi đó. `evaluate.py` tự lấy số câu theo file và chỉ đòi câu cho các video có trong file, nên tập test hợp lệ chạy bình thường, không cần `--allow-unreviewed`.
