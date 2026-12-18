# Hướng dẫn đánh giá (bước 9)

Chương trình [src/evaluate.py](src/evaluate.py) chạy 2 phương pháp (TF-IDF, E5) × 3 nguồn (lời nói, slide, kết hợp) trên cùng bộ câu hỏi có nhãn, rồi tính chỉ số và xuất bảng. Quy tắc chấm nằm ở [config/eval_pilot.json](config/eval_pilot.json), được chốt ngày 16/12/2026 **trước khi chạy lần nào**.

## Chạy

Cần có `processed/segments/`, hai chỉ mục pilot4 trong `index/` và mô hình E5 (xem README).

```powershell
.\.venv\Scripts\python.exe -X utf8 src/evaluate.py --eval-id EVAL-pilot4-001
```

Nếu chỉ mục E5 được lập trên máy khác, thêm `--model-dir <model_cache_root>/e5-small`. Kết quả nằm ở `results/evaluation/EVAL-pilot4-001/`. Chương trình từ chối ghi đè một ID đã có.

| File | Nội dung |
| --- | --- |
| `BAO_CAO_DANH_GIA.md` | Bảng tổng hợp để chép vào báo cáo |
| `pilot_metrics.csv` | Chỉ số của 6 cấu hình, theo các nhóm: tất cả, đáp án ngắn, từ khóa, diễn đạt lại |
| `pilot_per_query.csv` | Kết quả từng câu × cấu hình, thứ hạng đúng đầu tiên, độ lệch mốc phát |
| `pilot_predictions.csv` | Top 10 của từng lượt, đánh dấu đúng/sai |
| `pilot_errors.csv` | Các lượt trượt top 5, có gợi ý loại lỗi tự động; nhóm điền cột `loai_loi_nguoi_xac_nhan` |
| `summary.json` | Cấu hình, hash bộ câu hỏi, ID chỉ mục, thời gian |

## Quy tắc chấm

- **Kết quả đúng:** cùng video với đáp án và phần giao chiếm ít nhất 50% khoảng ngắn hơn (đoạn 30 giây hoặc khoảng đáp án). Ví dụ đáp án 70–145 giây: đoạn 60–90 đúng (giao 20/30), đoạn 50–80 sai (giao 10/30). Đáp án ngắn 100–110 nằm trọn trong đoạn 90–120 vẫn đúng.
- **Success@k:** câu được tính 1 nếu có ít nhất một kết quả đúng trong top k (k = 1 và 5).
- **MRR@10:** trung bình của 1/hạng của kết quả đúng đầu tiên trong top 10; không có thì bằng 0. Mỗi câu lấy 10 kết quả, có lọc trùng như demo.
- **Phát đúng mốc:** với kết quả đúng đầu tiên, điểm phát `floor(start − 2)` phải nằm trong `[đầu đáp án − 5 giây, cuối đáp án)`. Cũng ghi độ lệch so với đầu đáp án.
- **Đáp án dài:** 5 câu có khoảng đáp án dài hơn 300 giây được giữ nguyên nhãn. Bảng có thêm nhóm "chỉ câu có đáp án ngắn" để thấy ảnh hưởng của chúng.
- **Độ nhạy:** chấm lại bằng hai quy tắc khác (giao bất kỳ; đoạn nằm ít nhất 80% trong đáp án) để kiểm tra kết luận có đổi khi quy tắc đổi không.
- **Khoảng tin cậy:** bootstrap 10.000 lần trên các câu hỏi, seed 232. So sánh cặp E5 − TF-IDF trên cùng câu hỏi, kèm số câu mỗi bên thắng.
- **Thời gian:** sau khi nạp mô hình và chỉ mục, chạy làm nóng 1 câu, đo mỗi câu 3 lần lấy trung vị; báo trung vị và p95 trên các câu.

Vì 20 câu đều là dữ liệu development, kết quả dùng để phân tích và chọn cấu hình, chưa dùng để kết luận chất lượng cuối cùng. Tập test cần câu hỏi do nhóm viết mới trên các bài v05 trở đi.

## Phân tích lỗi

`pilot_errors.csv` có cột `goi_y_tu_dong`, chỉ là gợi ý:

| Gợi ý | Ý nghĩa |
| --- | --- |
| `asr_hoac_tu_vung` | Từ truy vấn có trên slide của đoạn đúng nhưng không có trong lời ASR (ví dụ "multimedia" bị nghe thành "beauty media") |
| `tu_vung` | Đoạn đúng không chứa từ nào của truy vấn; TF-IDF không thể tìm ra |
| `xep_hang_gan` | Đoạn đúng đứng trong top 10 trước khi lọc trùng nhưng bị đẩy khỏi top 5 |
| `xep_hang` | Đoạn đúng có điểm thấp hơn nhiều đoạn khác |
| `chia_doan` | Không có đoạn 30 giây nào đủ giao với đáp án |

Nhóm xem lại từng dòng, điền loại lỗi cuối cùng (ASR, OCR, chia đoạn, xếp hạng, phát video) và chọn vài ví dụ thành công/thất bại cho báo cáo.

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -X utf8 -m unittest tests.test_evaluate tests.test_asr_wer
```

Các test dùng bộ tìm kiếm giả, không cần video hay mô hình.

## Chỉ số ASR

[src/asr_wer.py](src/asr_wer.py) tính WER/CER của ASR so với bản nghe chép tay trong `results/asr/v0X_review.csv`. Đơn vị là âm tiết cách nhau bởi khoảng trắng; chuẩn hóa NFC, chữ thường, bỏ dấu câu, giữ dấu tiếng Việt.

```powershell
.\.venv\Scripts\python.exe -X utf8 src/asr_wer.py --output results/asr/ASR-baseline-wer.json
```

[src/asr_experiment.py](src/asr_experiment.py) cắt đúng các clip đã nghe từ video gốc, chạy lại Whisper với nhiều cấu hình (mặc định: không gợi ý và có gợi ý thuật ngữ lấy từ OCR slide) và so WER trên cùng audio. Cần video và `processed/segments/`.
