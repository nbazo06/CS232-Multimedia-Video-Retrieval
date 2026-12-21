# Nhật ký cải tiến đồ án tìm kiếm nội dung trong video bài giảng

## APP-pilot8-002 · Kiểm tra demo Medium và 7 câu trượt ngày 21/12/2026

Nhóm chấm mốc phát và phát lại đạt cả 5 lượt, nội dung đạt 3/5. Cả 5 lượt dùng hai nguồn. Mốc tính bằng phút và giây.

| Lượt | Phương pháp và phạm vi | Câu hỏi | Dự kiến | Nhóm ghi | Nội dung | Ghi chú của nhóm |
|---|---|---|---|---|---|---|
| 1 | TF-IDF · Tất cả bài giảng | Ảnh hưởng của outlier tới K-means | v05 44:38 | v05 44:38 | Chưa đạt | sai đoạn, đúng phải là từ 41:38 |
| 2 | Lai TF-IDF + E5 (RRF) · Tất cả bài giảng | Điểm ở gần nên có ảnh hưởng lớn hơn điểm ở xa khi dự đoán như thế nào? | v06 64:38 | v06 64:38 | Đạt | chưa rõ |
| 3 | Multilingual E5 · Tất cả bài giảng | Information gain | v07 45:58 | v07 45:58 | Đạt | chưa rõ |
| 4 | Multilingual E5 · v08 | Khoảng cách giữa hai mặt biên được tính như thế nào? | v08 20:58 | v08 20:58 | Đạt | chưa rõ |
| 5 | Lai TF-IDF + E5 (RRF) · v05 | Vì sao thuật toán này không tìm được các cụm có hình dạng cong? | v05 61:38 | v05 24:38 | Chưa đạt | sai bài, đúng phải từ 61:00 |

Lượt 1 nằm trong đáp án rộng nhưng thiếu phần giải thích người học cần. 4/5 mốc khớp với cấu hình ghi trên phiếu. Lượt 5 ghi v05 24:38. AppTest kiểm tra lại lượt 4 rồi lượt 5 với RRF và E5 trên v05, lần lượt trả về 20:58, 61:38 và 24:38. Không thể suy ra thao tác gốc từ kết quả tái hiện. Đối chiếu 7 câu trượt với hai nguồn và hai phạm vi ở [mục 6](BAO_CAO_DO_AN_NHAP.md). Cả 7 nguyên nhân chưa được nhóm xác nhận. Không thay đổi mã tìm kiếm, nhãn hoặc chỉ mục. Không đo thời gian. Hồ sơ [APP-pilot8-002](results/experiments/APP-pilot8-002/experiment.json).

## ASR-pilot8-WER-001 · Đo WER ngày 21/12/2026

Bổ sung 30 bản chép chung cho v03–v08, trước đó có 10 đoạn v01–v02. Đối chiếu văn bản Small nhận dạng toàn bài trích theo mốc với bản tham chiếu. Mỗi bài có 5 đoạn 20 giây. Tách theo khoảng trắng, giữ dấu tiếng Việt. Kết quả cũ là 82/614 (13,36%), nhóm mới là 418/1.400 (29,86%), gộp là 500/2.014 (24,83%), CER gộp 19,86%. Mẫu cũ được sửa từ chữ ASR, mẫu mới chép khi ẩn chữ. Không suy diễn thay đổi chất lượng từ hai nhóm khác nhau. Không so với thí nghiệm nhận dạng lại từng clip.

Đã đưa vào mục 4.3. Giữ nguyên đầu ra mô hình và chỉ mục. Chưa đo Medium trên cùng 40 đoạn. Kiểm thử cũ kỳ vọng 10 đoạn, đã giữ kiểm tra riêng cho nhóm này và kiểm tra đủ 40 đoạn. 5 kiểm thử qua trong 0,503 giây. Không đo thời gian suy luận. Xem [ASR-pilot8-WER-001](results/experiments/ASR-pilot8-WER-001/experiment.json).

## RET-pilot8-TEST-001 · Đánh giá chính thức ngày 21/12/2026

Mục tiêu là kiểm tra RRF so với TF-IDF và E5 trên cùng nhãn đã duyệt. Bốn lượt độc lập theo cấu hình Small hoặc Medium, toàn bộ 8 bài hoặc chỉ bài chứa đáp án. Mỗi lượt dùng 1.269 đoạn, 48 câu QTEST-pilot8-001, ba phương pháp và ba nguồn. Không chỉnh tham số theo tập test. Giữ k = 60, trọng số lời nói và slide bằng nhau, ngưỡng giao 50% khoảng ngắn hơn. Mỗi lượt chạy một lần, đo độ trễ ba lần trên mỗi câu sau khi làm nóng.

Khi tìm toàn kho với hai nguồn, Top 5 theo thứ tự TF-IDF, E5, RRF là 30, 31, 34 câu trên Small và 34, 33, 38 câu trên Medium. RRF Medium đạt 22/48 ở Top 1, MRR@10 bằng 0,5867 và độ trễ trung vị 47,9 ms. Khi biết đúng bài, Top 5 của RRF Medium đạt 43/48. Khuyến nghị dùng RRF Medium để minh họa tìm toàn kho, giữ các cấu hình đối chứng. Khoảng tin cậy 95% của chênh lệch Top 5 trên Medium toàn kho với từng đối chứng đều chứa 0. Bản nháp đã từng được chạy thử, nhãn được duyệt chung và có 18 khoảng dài hơn 5 phút. Không so trực tiếp với điểm trên nhãn nháp.

Xem [báo cáo 48 câu](results/evaluation/RET-pilot8-TEST-001/BAO_CAO_DANH_GIA.md) và hồ sơ [RET-pilot8-TEST-001](results/experiments/RET-pilot8-TEST-001/experiment.json). Chưa xác nhận nguyên nhân lỗi thủ công.

## QTEST-pilot8-001 · Duyệt chung tập test ngày 21/12/2026

Hai thành viên cho biết đã ngồi cùng duyệt, dùng một lần xuất của Poc. Đã đối chiếu và lưu CSV trong dự án cùng JSON gốc tìm thấy trong Downloads. Gói gốc ghi 48 xác nhận chính và 0 lượt kiểm tra chéo. Giữ nguyên từng xác nhận, thêm khai báo buổi duyệt chung riêng ở cấp bộ nhãn và gắn SHA-256 của CSV. Không thêm tên người duyệt thứ hai. Trình kiểm tra chỉ chấp nhận chế độ này cho đúng bộ test01–test48, đủ v05–v08, có xác nhận nguồn từng câu và mã tệp khớp. Quy trình cũ giữ nguyên khi không khai báo duyệt chung.

So với bản nháp, nhóm giữ cách viết 48 câu do Claude soạn, sửa các mốc của 39 câu. Có 24 keyword và 24 paraphrase, 58 khoảng gồm 54 both và 4 speech. Có 18 khoảng trên 5 phút. Ở test06, khoảng 825–860 nằm trong 600–922. Ở test30, khoảng 3406–4790 dài 23 phút 04 giây. Giữ nguyên nhãn do nhóm chọn. Các mốc rộng có thể làm phép chấm theo giao thời gian dễ đạt hơn. Bộ nháp từng được dùng thử nên cần nêu giới hạn này khi báo cáo.

Đã xác minh cấu trúc, 19 kiểm thử công cụ qua trong 3,078 giây và 5 kiểm tra âm tính qua. Chưa đánh giá chính thức, chưa nghe lại để xác minh nội dung. Không đổi mô hình, chỉ mục, cách tính điểm hoặc tham số. [Hồ sơ](results/experiments/QTEST-pilot8-001/experiment.json) giữ bản trước và sau, mã cùng bằng chứng. Chạy đánh giá từ kho chính với cùng nhãn cho hai bản ASR.

Ngày bắt đầu ghi tập trung: **03/12/2026**. Phạm vi hiện tại: pilot `v01–v04`.

Tài liệu này ghi lại vì sao thay đổi, đã thử gì, kết quả trước/sau, cấu hình được chọn và giới hạn còn lại. Checklist công việc tiếp tục nằm ở [TIEN_DO_DO_AN.md](TIEN_DO_DO_AN.md).

Các mục đầu tiên được **ghi lại từ bằng chứng đang còn trên máy**, sau khi người dùng yêu cầu lưu lịch sử. Không suy ra giờ chạy chính xác hoặc phiên bản mã nguồn lịch sử nếu trước đây chưa ghi. Bản sao được tạo lúc lập hồ sơ; ngày/giờ chụp bản sao nằm trong `manifest.json`, khác với thời điểm thực nghiệm.

## 1. Danh sách phiên bản và thử nghiệm

| ID | Nội dung | Trạng thái / quyết định | Bằng chứng đã lưu riêng |
| --- | --- | --- | --- |
| `ASR-v01-000` | Whisper small, bản nhận dạng ban đầu | Baseline; còn nhiều lỗi từ, chưa được cải thiện | [Hồ sơ](results/experiments/ASR-v01-000/experiment.json), [kết quả](results/experiments/ASR-v01-000/metrics.json) |
| `OCR-v01-001` | So sánh nguyên khung và crop | Chọn nguyên khung để giữ nhãn sát mép; crop không sửa được dấu | [Hồ sơ](results/experiments/OCR-v01-001/experiment.json), [kết quả](results/experiments/OCR-v01-001/metrics.json) |
| `OCR-v01-002` | Paddle → thử Tesseract → kết hợp theo dòng | Chọn kết hợp: cụm Việt 1/10 → 8/10, cụm Anh giữ 10/10 | [Hồ sơ](results/experiments/OCR-v01-002/experiment.json), [kết quả](results/experiments/OCR-v01-002/metrics.json) |
| `SEG-v01-001` | Hiệu chỉnh mốc OCR cuối bài | Dùng slide Spotify đến trước giây 997 thay vì 1002; bỏ tài liệu outro rỗng khi tìm kiếm | [Hồ sơ](results/experiments/SEG-v01-001/experiment.json), [kết quả](results/experiments/SEG-v01-001/metrics.json) |
| `TFIDF-v01-001` | Chỉ mục TF-IDF đầu tiên, hai nguồn riêng | Baseline unigram/bigram, 12 truy vấn × 3 chế độ; chưa đo độ liên quan | [Hồ sơ](results/experiments/TFIDF-v01-001/experiment.json), [kết quả](results/experiments/TFIDF-v01-001/metrics.json) |
| `E5-v01-001` | Chỉ mục E5 đầu tiên trên cùng corpus với TF-IDF | Baseline pretrained; lưu cả kết quả thuận lợi và trường hợp xếp hạng chưa phù hợp, chưa đo độ liên quan | [Hồ sơ](results/experiments/E5-v01-001/experiment.json), [kết quả](results/experiments/E5-v01-001/metrics.json) |
| `APP-v01-001` | Demo nhập truy vấn, bằng chứng và trình phát | Đã triển khai/kiểm tra tự động và media server; phát trực tiếp trong trình duyệt chưa kiểm chứng | [Hồ sơ](results/experiments/APP-v01-001/experiment.json), [kết quả](results/experiments/APP-v01-001/metrics.json) |
| `RET-v01-001` | Chẩn đoán truy vấn `multimedia` sau phản hồi demo | Tái hiện TF-IDF lời nói rỗng do không có từ này trong ASR; OCR bổ sung bằng chứng, E5 trả được kết quả. Không đổi thuật toán/dữ liệu | [Hồ sơ](results/experiments/RET-v01-001/experiment.json), [kết quả](results/experiments/RET-v01-001/metrics.json) |
| `PILOT4-001` | Mở rộng dữ liệu và demo sang bốn video | Hai chỉ mục chung 230 đoạn; gợi ý 20 câu và công cụ gán nhãn đã có, nhãn do nhóm xác minh còn chờ | [Hồ sơ](results/experiments/PILOT4-001/experiment.json), [kết quả](results/experiments/PILOT4-001/metrics.json) |
| `QDEV-pilot4-001` | Chốt nhãn development từ bản nhóm lưu | 20 câu/20 khoảng, đủ xác nhận A/B và kiểm tra xuất/đọc lại; giữ nguyên 5 khoảng dài hơn 300 giây, chưa đánh giá retrieval | [Hồ sơ](results/experiments/QDEV-pilot4-001/experiment.json), [kiểm tra](results/query_annotation/QDEV-pilot4-001/readiness.json) |
| `ASR-WER-000` | Đo WER/CER của ASR gốc trên 10 clip đã nghe (v01, v02) | WER 13,4%, CER 9,5%; mốc so sánh cho mọi lần thử ASR sau | `results/asr/ASR-baseline-wer.json` |
| `EVAL-protocol-001` | Chốt quy tắc chấm bước 9 trước khi chạy | Giao ≥ 50% khoảng ngắn hơn; Success@1/5, MRR@10, phát đúng mốc, bootstrap; chưa chạy trên dữ liệu thật | `config/eval_pilot.json`, [hướng dẫn](HUONG_DAN_DANH_GIA.md) |
| `EVAL-pilot4-001` | Đánh giá bước 9: 2 phương pháp × 3 nguồn trên 20 câu dev, dữ liệu release v1.0-pilot | Kết hợp tốt nhất (TF-IDF S@5 0,95; E5 MRR@10 0,84); E5 − TF-IDF chưa khác biệt có ý nghĩa | `results/evaluation/EVAL-pilot4-001/` |
| `ASR-v01-001` | Gợi ý thuật ngữ từ OCR slide cho Whisper small | **Không chọn**: WER clip 21,0% → 26,1% (tệ hơn) | `results/asr_experiment/ASR-v01-001/` |
| `ASR-v01-002` | Whisper medium so với small, không gợi ý | **Tốt hơn rõ**: WER 21,0% → 14,5%, chậm hơn 2,8 lần; chưa áp dụng cho toàn bộ dữ liệu | `results/asr_experiment/ASR-v01-002/` |

Số cụm OCR giữ đúng trong bảng là phép kiểm tra development nhỏ, **không phải độ chính xác toàn bộ OCR**. Kiểm tra cấu trúc/timeline qua cũng không xác nhận chữ ASR/OCR đã đúng.

## 2. ASR-v01-000 — giữ mốc ban đầu trước khi cải thiện

**Vấn đề:** bản nhận dạng có nhiều từ sai, nhất là thuật ngữ và một số từ tiếng Việt. Ví dụ quan sát được: `multimedia` thành `beauty media` hoặc biến thể khác; `dữ liệu` thành `giữ liệu`; `môn học` thành `môn hồng`. Đây là ví dụ để mô tả lỗi, không phải quy tắc thay chữ tự động.

**Cấu hình:** Whisper `small` qua Faster-Whisper 1.2.1, tiếng Việt, CPU int8, 4 luồng, VAD, beam size 5, word timestamps. `initial_prompt=None`, `hotwords=None`. Cấu hình đầy đủ, phiên bản và revision nằm trong bản JSON đã lưu.

**Đã thực hiện và kiểm tra:**

- Nhận dạng toàn bộ video 1009.255329 giây: 385 đoạn ASR, 3.024 mục từ theo Whisper.
- Thời gian suy luận toàn bài: 438.681 giây trong lượt chạy đã ghi; chưa phải số trung bình nhiều lần.
- Người dùng đã nghe và điền bản chép tham chiếu cho 5 clip, tổng 100 giây; cả 5 có `has_errors`.
- Ban đầu CSV ghi `timestamp_ok=no`; sau đó người dùng làm rõ thời điểm phát khá đúng, chỉ sai chữ. Cột này đã đổi sang `yes` với ghi chú nguồn xác nhận; bản CSV cũ vẫn ở `tmp/backups/v01_review_user_20261203.csv`.
- Sau khi xem trang 10 đoạn ghép ở bước 5, người dùng tiếp tục xác nhận ASR còn khá nhiều lỗi từ, còn OCR khá ổn. Đây là phản hồi tổng thể, chưa gán lỗi riêng từng đoạn và chưa đo lại timestamp.

**Quyết định:** giữ nguyên bản gốc làm baseline và ưu tiên thử cải thiện ASR. Chưa có số WER/CER; chưa chạy bản ASR cải tiến. Không dùng bản chép tay để thay vào corpus hoặc làm gợi ý chứa đáp án cho mô hình.

**Bản đã bảo quản:** [transcript gốc](results/experiments/ASR-v01-000/files/processed/transcripts/v01.json), [5 bản chép tham chiếu](results/experiments/ASR-v01-000/files/results/asr/v01_review.csv), [cấu hình môi trường](results/experiments/ASR-v01-000/files/config/environment.local.json), báo cáo và phản hồi người dùng. Audio/video giữ ở nguồn hiện tại, được ghi hash trong manifest thay vì sao chép file lớn.

## 3. OCR-v01-001 — nguyên khung hay crop

**Vấn đề:** cần chọn vùng ảnh giữ đủ nội dung slide; đồng thời người dùng thấy tiếng Việt thiếu dấu.

**Cách thử:** dùng cùng 10 thời điểm 30, 50, 100, 175, 220, 260, 390, 510, 750, 940 giây; mỗi ảnh chạy Paddle với nguyên khung và crop, tổng 20 lần nhận dạng. Crop chuẩn hóa: `[0.045, 0.025, 0.985, 0.975]`.

| Quan sát | Nguyên khung | Crop |
| --- | ---: | ---: |
| Tổng dòng nhận dạng thô trên 10 ảnh | 222 | 215 |
| Khắc phục được lỗi dấu tiếng Việt | Chưa | Chưa |

**Quyết định:** chọn **nguyên khung**, dựa trên đối chiếu ảnh để giữ tiêu đề và nhãn sát mép sơ đồ. Không dùng số dòng nhiều hơn làm độ chính xác. Lượt so sánh ban đầu ghi tổng thời gian 188.291 giây, gồm nạp mô hình và xử lý cả hai cách.

**Bằng chứng:** [đầu ra của đủ 20 lần](results/experiments/OCR-v01-001/files/results/ocr/v01/sample_comparison.json), [cấu hình đã chọn](results/experiments/OCR-v01-001/files/config/ocr_v01.paddle.json). [Trang đối chiếu đang có](results/ocr/v01/sample_comparison.html) dùng để xem nhanh; bản JSON trong hồ sơ là mốc lưu lịch sử.

## 4. OCR-v01-002 — cải thiện dấu tiếng Việt

### Hiện tượng và kiểm tra nguyên nhân

Paddle nhận tiếng Anh khá tốt nhưng tiếng Việt thường thiếu dấu. Kiểm tra từ điển `latin_PP-OCRv5_mobile_rec` đang cài: 836 ký tự, thiếu cả 90 ký tự trong dải U+1EA0–U+1EF9. Kết quả kiểm tra ở [dictionary_audit.json đã lưu](results/experiments/OCR-v01-002/files/results/ocr/v01/dictionary_audit.json). Đây là giới hạn của bản mô hình được kiểm tra tại máy này.

### Các phương án đã thử

1. **Paddle Latin:** giữ làm baseline.
2. **Tesseract vie+eng trên toàn ảnh:** cải thiện nhiều cụm Việt nhưng mất một số nhãn tiếng Anh trong phép kiểm tra.
3. **Kết hợp theo dòng:** giữ vùng chữ do Paddle phát hiện; Tesseract nhận dạng lại ảnh của từng vùng. Chọn Tesseract khi confidence ≥ 0.5, có ít nhất 4 chữ cái và có ký tự đặc trưng tiếng Việt; các trường hợp còn lại giữ Paddle. Ngưỡng tối thiểu 4 chữ cái giúp tránh chọn một số ký tự nhiễu từ biểu tượng. Đây là quy tắc kinh nghiệm, không phải bộ phân loại ngôn ngữ hoàn hảo.

Không thêm dấu bằng tay, không lấy chữ PDF thay OCR và không chèn ký tự vào từ điển Paddle mà không huấn luyện lại. Mỗi dòng giữ cả hai ứng viên, confidence và tên nguồn được chọn để truy vết.

### Kết quả trước/sau

Trên **cùng 10 ảnh**, kiểm tra 10 cụm Việt và 10 cụm Anh. So khớp sau chuẩn hóa NFC, chữ thường, dấu câu thành khoảng trắng và gom khoảng trắng; **vẫn giữ dấu tiếng Việt**.

| Phương án | Cụm Việt giữ đúng / 10 | Cụm Anh giữ đúng / 10 | Quyết định |
| --- | ---: | ---: | --- |
| Paddle Latin | 1 | 10 | Giữ baseline |
| Tesseract toàn ảnh | 8 | 8 | Không chọn làm đầu ra mặc định |
| Paddle + Tesseract theo dòng | 8 | 10 | Chọn cho pilot |

Đây là bộ development dùng để lựa chọn cấu hình, chưa phải test độc lập, CER/WER hoặc độ chính xác toàn slide. [Nhãn cụm từ cuối cùng](results/experiments/OCR-v01-002/files/results/ocr/v01/phrase_checks.json) và [chi tiết từng phép kiểm tra](results/experiments/OCR-v01-002/files/results/ocr/v01/engine_comparison/benchmark.json) đã được lưu.

Trong quá trình làm có sửa nhãn thử ban đầu của cụm VR từ “thực tại ảo” thành đúng chữ trên ảnh “thực tế ảo”. Bảng trên dùng nhãn cuối cùng cho tất cả phương án. Bản benchmark trước khi sửa nhãn không được lưu riêng; không trình bày nó như một lần đánh giá độc lập. Từ các lần thử tiếp theo phải giữ cả thay đổi nhãn và phiên bản kết quả.

### Áp dụng toàn bài và chi phí

- Chạy bổ sung trên đủ 22 trạng thái, giữ ảnh, polygon, ID và mốc nguồn.
- 431 dòng thô: 104 dòng chọn Tesseract, 327 dòng giữ Paddle. Có 320 dòng qua bộ lọc, tính cả ngoài bài giảng.
- Suy luận Paddle ban đầu: **176.494 giây**; Tesseract bổ sung: **22.895 giây**; tổng hai bước: **199.389 giây**. Không dùng thời gian đọc checkpoint làm thời gian suy luận.
- Tesserocr 2.13.0, Tesseract 5.5.4; `tessdata_best` cố định revision `e12c65a915945e4c28e237a9b52bc4a8f39a0cec`, bộ ngôn ngữ `vie+eng`. Mã tải và cấu hình lưu trong hồ sơ.

**Phản hồi người dùng:** dấu tiếng Việt đã cải thiện khá ổn, còn một số lỗi thiếu/nhầm dấu; sau khi xem 10 đoạn ở bước 5, người dùng đánh giá OCR khá ổn.

**Lỗi còn lại đã ghi:** `TIN` thay `TIỆN`, `sb hóa` thay `số hóa`, `thực tế áo` thay `thực tế ảo`, `Assemby` thay `Assembly`. Xem [refinement_errors.json](results/experiments/OCR-v01-002/files/results/ocr/v01/refinement_errors.json).

**Bản trước/sau đã bảo quản:** [Paddle baseline](results/experiments/OCR-v01-002/files/processed/ocr/v01_paddle.json), [OCR kết hợp](results/experiments/OCR-v01-002/files/processed/ocr/v01.json), [cấu hình](results/experiments/OCR-v01-002/files/config/ocr_v01.json), các báo cáo, danh sách phiên bản thư viện và mã xử lý hiện có lúc lập hồ sơ. Mã nguồn chụp ở thời điểm lưu hồ sơ không được coi là bằng chứng về commit gốc của mọi lần thử trước đó.

## 5. SEG-v01-001 — sửa mốc OCR lấn sang outro

**Phát hiện khi kiểm tra bước 5:** đoạn 1000–1009.255329 giây bị gắn chữ slide Spotify, nhưng ảnh tại giây 1001 đã là logo kết thúc.

**Đối chiếu:** các ảnh mẫu giây 990–996 vẫn có slide Spotify; giây 997 là chuyển cảnh trắng; các giây sau là outro. Bộ gom trạng thái chờ ảnh ổn định trong cảnh động nên giữ mốc gốc đến giây 1002.

**Thay đổi:** dùng hiệu chỉnh riêng ở `config/ocr_timeline_v01.json` để giới hạn chữ slide Spotify trong `[891,997)`. Giữ nguyên OCR gốc `[891,1002)`, lưu cả `source_start/source_end` và `effective_start/effective_end` trong corpus. File hiệu chỉnh gắn SHA-256 nguồn OCR và frame 996/997.

**Kết quả:**

- Corpus vẫn có 51 cửa sổ 30 giây/dịch 20 giây.
- 50 đoạn có nội dung; đoạn cuối rỗng được giữ để kiểm tra timeline, bỏ qua khi đọc tài liệu cho tìm kiếm.
- Phủ đủ 3.024 mục từ ASR và 17 trạng thái slide; khử 87 lần xuất hiện dòng OCR lặp trong các đoạn, giữ mọi nguồn.
- Kiểm tra cấu trúc và ghép nội dung qua; **không có kết luận độ chính xác chữ hoặc retrieval** từ kiểm tra này.

**Giới hạn:** đây là hiệu chỉnh development riêng cho pilot bằng ảnh 1 Hz, chưa phải sửa tổng quát thuật toán chuyển slide hoặc đo mốc đến từng frame. Bản corpus trung gian trước hiệu chỉnh chưa được lưu riêng; OCR gốc vẫn còn đầy đủ để đối chiếu. Bản corpus hiện tại đã được lưu trước khi tiếp tục cải thiện.

**Bằng chứng đã bảo quản:** [hiệu chỉnh](results/experiments/SEG-v01-001/files/config/ocr_timeline_v01.json), [ảnh cuối bài](results/experiments/SEG-v01-001/files/results/segments/v01/end_boundary_contact.jpg), [corpus sau hiệu chỉnh](results/experiments/SEG-v01-001/files/processed/segments/v01.json), [báo cáo kiểm tra](results/experiments/SEG-v01-001/files/results/segments/v01/validation.json).

## 6. ASR-v01-001 — kế hoạch, chưa chạy

**Mục tiêu:** giảm lỗi từ/thuật ngữ đã được người dùng xác nhận, giữ được timestamp và đo chi phí xử lý.

1. Giữ `ASR-v01-000` làm baseline; xuất ứng viên ra file/thư mục riêng.
2. Chạy cấu hình không gợi ý và cấu hình có ngữ cảnh thuật ngữ trên **cùng 5 clip, cùng phạm vi audio**. Không lấy kết quả chạy toàn bài so với clip ngắn rồi quy toàn bộ chênh lệch cho prompt.
3. Dùng bản chép người dùng chỉ để đánh giá; thuật ngữ gợi ý phải có nguồn độc lập như nội dung bài/slide. Ghi lại toàn bộ prompt/hotwords, mô hình, phiên bản và tham số.
4. Chốt quy tắc chuẩn hóa và đơn vị tính trước khi tính WER/CER; với tiếng Việt phải nói rõ có tách từ hay dùng đơn vị cách nhau bởi khoảng trắng. Ghi giới hạn ở ranh giới clip/bản chép nếu có.
5. Nếu chưa đủ tốt, tạo ID khác cho thử nghiệm mô hình lớn hơn hoặc chuyên tiếng Việt. Không ghi “cải thiện” khi chưa có đối chiếu.
6. Khi chấp nhận ứng viên: lưu hồ sơ thực nghiệm, nhận dạng lại toàn v01, giữ baseline, tạo lại corpus và kiểm tra mẫu. Cả TF-IDF/E5 dùng chung corpus mới.

**Kết quả hiện tại: chưa có.** Mục này là kế hoạch, không phải thông báo đã nâng cấp ASR.

## 7. Quy trình lưu cho những lần cải tiến tiếp theo

### Nội dung bắt buộc của một mục

- ID, ngày, trạng thái: baseline / đã chạy / không chọn / chưa chạy.
- Vấn đề và bằng chứng trước khi sửa.
- Thay đổi cụ thể: mô hình/revision, prompt, ngôn ngữ, ngưỡng, tiền xử lý, cấu hình máy.
- Phạm vi dữ liệu và nhãn tham chiếu; quy tắc tính chỉ số.
- Kết quả trước/sau trên cùng điều kiện, thời gian nếu đã đo, lỗi còn lại.
- Quyết định sử dụng hay không, lý do và các đầu ra phụ thuộc cần tạo lại.
- File cấu hình, đầu ra và báo cáo được lưu bằng bản sao; hash nhận diện dữ liệu lớn được tham chiếu.

### Lưu bản sao bằng công cụ của dự án

Các hồ sơ hiện tại nằm ở `config/experiments/`. Mỗi hồ sơ JSON mô tả thử nghiệm và liệt kê `snapshot_files` (sao chép nội dung) cùng `reference_files` (chỉ ghi hash).

Sau khi có kết quả thực tế, tạo JSON cho **ID mới** theo mẫu của một hồ sơ đã có, rồi chạy:

```powershell
.\.venv\Scripts\python.exe src/record_experiment.py --spec config/experiments/ASR-v01-001.json
```

`ASR-v01-001.json` trong lệnh là ví dụ cho lần thử sắp tới; file này chưa được tạo vì chưa chạy. Không sao chép chỉ số cũ sang làm kết quả mới.

Công cụ tạo `results/experiments/<ID>/` với:

| File/thư mục | Mục đích |
| --- | --- |
| `experiment.json` | Bản sao mô tả và danh sách file của lần thử |
| `metrics.json` | Phạm vi, kết quả, quyết định và giới hạn |
| `manifest.json` | Thời điểm lưu, SHA-256, kích thước, đường dẫn từng nguồn/bản sao |
| `files/` | Bản sao cấu hình, đầu ra và bằng chứng được yêu cầu |

Công cụ **từ chối ghi đè ID đã có**; không có `--force`. Tạo ID tiếp theo nếu cần thử lại hoặc sửa kết quả, ghi quan hệ với bản trước trong nhật ký. Một hồ sơ chỉ hoàn chỉnh khi có manifest và mọi bản sao khớp hash; nếu lưu bị ngắt, giữ thư mục chưa hoàn chỉnh để kiểm tra và dùng ID mới khi lưu lại.

Video/audio/trọng số lớn không được sao chép mặc định. Hash giúp nhận diện thay đổi nhưng **không khôi phục nội dung** nếu file tham chiếu bị xóa; cần giữ các nguồn đó hoặc sao lưu riêng khi bàn giao.

Từ thời điểm này, lưu baseline trước khi thay đầu ra đang dùng, lưu cả phương án không được chọn, rồi cập nhật nhật ký và checklist. Không sửa hồ sơ trong `results/experiments/` để thay lịch sử cũ. Quy tắc này cũng được ghi trong [AGENTS.md](AGENTS.md) để tiếp tục áp dụng ở các lượt làm việc sau.

## 8. TFIDF-v01-001 — baseline tìm kiếm đầu tiên, bước 6.1

Ngày thực hiện: **03/12/2026**. Trước lần này chưa có chỉ mục tìm kiếm. Sau lần này có TF-IDF chạy được trên corpus v01 hiện tại; đây là **mốc baseline**, không phải kết luận chất lượng được cải thiện so với một phương pháp trước đó.

**Đầu vào được giữ nguyên:** corpus `5abc6d283bba54df66f4235b33dbea69bd38090a494b5503c86172ad066639e4`, 50 đoạn có chữ; ASR Whisper small vẫn còn lỗi, OCR dùng bản kết hợp. Các hồ sơ ASR/OCR/SEG cũ không bị sửa. Kế hoạch ASR-v01-001 ở mục 6 chưa chạy.

**Triển khai:**

- Hai vectorizer và ma trận riêng ASR/OCR, cùng thứ tự ID qua hàm đọc chung bước 5.
- NFC, khoảng trắng, chữ thường, giữ dấu; token regex Unicode, unigram và bigram, chưa tách từ tiếng Việt chuyên biệt.
- TF đếm thô, IDF smoothing, chuẩn hóa L2, cosine. Query chỉ transform theo vectorizer đã fit.
- Ba chế độ `speech`, `slide`, `both`; kết hợp 0.5/0.5, nguồn rỗng hoặc không có từ trùng cho điểm 0, không tự chia lại trọng số.
- Lọc giao thời gian theo `intersection/shorter >= 0.3`; gộp cùng trạng thái slide khi OCR chiếm ưu thế. Tham số được chốt trước khi xem kết quả smoke, chưa tối ưu theo các câu này. `src/retrieval_common.py` dành cho E5 dùng lại.

**Phạm vi và kết quả thực tế:**

| Hạng mục | Kết quả |
| --- | --- |
| Chỉ mục | `index/tfidf/TFIDF-v01-001/` |
| Ma trận ASR / OCR | `(50,1923)` / `(50,1178)` |
| Bộ truy vấn | 12 câu do trợ lý soạn trước khi xem kết quả: 6 từ khóa, 6 diễn đạt lại; không có nhãn đáp án |
| Số lượt | 36 = 12 × 3 chế độ; 33 lượt có phản hồi không rỗng, **không phải 33 câu đúng** |
| Đánh giá retrieval | Chưa có Success@5/MRR; chưa thay bộ 20 câu gán nhãn ở bước 8 |
| Thời gian fit / build | 0.027263 / 0.227507 giây theo một lượt chạy |
| Nạp chỉ mục | 61.5904 ms, chưa gồm import thư viện |
| Truy vấn sau nạp | p50 4.3059 ms, p95 4.808475 ms; một lượt nhỏ đã làm nóng, chưa là benchmark nhiều lần |
| Kiểm tra | 16 test qua; kiểm tra ma trận/IDF độc lập và 1.020 điểm; nạp lại cho cùng kết quả, ID/mốc/chữ khớp nguồn |

**Quan sát để phân tích sau:** `multimedia`, `Capture devices`, `HTML5 JavaScript` không có từ trùng trong ASR hiện tại nhưng tìm được bằng OCR. `Spotify` đứng đầu ở 900–930 giây; câu diễn đạt lại về nền tảng nghe nhạc đứng đầu ở 940–970 giây. Câu hỏi đưa nội dung qua mạng lại xếp slide Nội dung 40–70 giây lên đầu. Đây là quan sát từ thứ hạng/văn bản, chưa chấm đáp án độc lập từ video. Không sửa ASR, thêm từ đồng nghĩa hoặc đổi trọng số chỉ để làm đẹp các kết quả này.

**Quyết định:** giữ cấu hình này làm baseline cho bước 6.2. E5 cần dùng cùng corpus, bộ truy vấn và chính sách lọc để có đối chiếu ban đầu; đánh giá định lượng cần nhãn đáp án riêng. Mọi thay đổi dữ liệu/cấu hình sau này phải có ID mới và giữ bản TF-IDF này.

**Bằng chứng:** [cấu hình](config/tfidf_pilot.json), [chính sách chung](config/retrieval_pilot.json), [12 truy vấn](data/pilots/queries_smoke.json), [kết quả đủ 3 chế độ](results/tfidf/TFIDF-v01-001/predictions.json), [kiểm tra](results/tfidf/TFIDF-v01-001/validation.json), [trang xem hiện tại](results/tfidf/TFIDF-v01-001/review.html). Hồ sơ `results/experiments/TFIDF-v01-001/` giữ bản sao cấu hình, chỉ mục, nguồn corpus, mã và kết quả; thư mục phiên bản từ chối ghi đè.

**Giới hạn:** lỗi ASR còn nguyên, không dùng mô hình đồng nghĩa; tham số lọc trùng là baseline và có thể bỏ bớt một số cửa sổ liên quan. Kiểm tra toán/nguồn thành công không chứng minh kết quả đúng về nội dung. Trang HTML đã kiểm tra liên kết, cú pháp và logic phát bằng trình phát giả lập; chưa phát video trực tiếp trong trình duyệt hoặc có phản hồi người dùng về độ liên quan ở trang mới.

## 9. E5-v01-001 — phương pháp tìm kiếm thứ hai, bước 6.2

Ngày thực hiện: **06/12/2026**. **Vấn đề:** đã có TF-IDF nhưng còn thiếu phương pháp embedding để thử tìm kiếm ngữ nghĩa và so sánh trên cùng dữ liệu. Đây là baseline E5 đầu tiên, chưa phải một lần tinh chỉnh E5 hoặc kết luận E5 tốt hơn TF-IDF.

**Phạm vi và baseline được giữ:** corpus `5abc6d283bba54df66f4235b33dbea69bd38090a494b5503c86172ad066639e4`, SHA-256 file `e81af7f0596eb78e2c9ea0471963af6d69b429ec3865f6936fa1597ef3e43cdc`, 50 đoạn không rỗng của v01. E5 và TF-IDF có cùng thứ tự ID, ASR/OCR, bằng chứng, 12 truy vấn smoke và chính sách xếp hạng. Không thay transcript, OCR hoặc corpus; không dùng bản chép tham chiếu để sửa dữ liệu. TF-IDF vẫn có cùng kết quả trên cả 36 lượt. ASR-v01-001 tiếp tục là kế hoạch **chưa chạy**.

**Cấu hình:** `intfloat/multilingual-e5-small`, revision `614241f622f53c4eeff9890bdc4f31cfecc418b3`, trọng số SHA-256 `1a55775f53449dac10a2bcbc312469fac40b96d53198c407081a831f81c98477`. CPU 4 luồng, float32, eager attention, batch 8; NFC/khoảng trắng, prefix `query: `/`passage: `, attention-mask mean pooling, chuẩn L2, 384 chiều, không fine-tune. Tối đa 512 token kể cả prefix/special token; vượt giới hạn báo lỗi, không cắt ngầm. Hai ma trận ASR/OCR riêng; nguồn thiếu 0, kết hợp 0.5/0.5 và bộ lọc trùng chung giữ nguyên. Cấu hình lưu ở [config/e5_pilot.json](config/e5_pilot.json).

**Phạm vi nhãn:** cùng 12 câu do trợ lý soạn trước khi xem kết quả TF-IDF (6 từ khóa, 6 diễn đạt lại), SHA-256 `62a4a85d9b06832187eba69799bba21b2559188876a5578feb9e88f2c1a19ce7`; chưa có khoảng đáp án được nhóm gán nhãn. Không tính Success@5/MRR; chưa thay thế bộ 20 câu ở bước 8. Thêm một chuỗi vô nghĩa để kiểm tra hành vi trả vector gần nhất, không dùng làm cơ sở chọn ngưỡng.

| Hạng mục đo/kiểm tra | Kết quả thực tế |
| --- | --- |
| Chỉ mục E5 | `index/embeddings/E5-v01-001/`, hai ma trận `(50,384)` |
| Token ASR/OCR lớn nhất | 130 / 322, không đoạn nào bị cắt |
| Phản hồi không rỗng | TF-IDF 33/36 → E5 36/36; **không phải số lượt đúng** |
| Tạo chỉ mục | 16.354778 giây; nạp/kiểm tra mô hình 11.298181 giây, mã hóa ASR 1.456111 giây, OCR 3.429667 giây |
| Nạp trong lượt đánh giá | 7080.7608 ms, gồm hash mô hình và import backend khi cần |
| Truy vấn sau làm nóng | p50 16.7004 ms, p95 21.1795 ms trên 36 lượt; một lượt nhỏ, chưa là benchmark lặp |
| Kiểm thử | 26 test qua: 8 ghép đoạn, 8 TF-IDF, 8 cơ chế E5, 2 helper encoder |
| Kiểm tra mô hình thật | 3 vector khớp SentenceTransformer cùng mô hình/prefix, sai lệch tuyệt đối lớn nhất 0.0 trong phép kiểm tra |
| Kiểm tra điểm | 1.800 điểm chưa lọc đối chiếu cosine sklearn float64, qua sai số cho phép |
| Lưu/nạp và giao diện | Kết quả nạp lại khớp; không mã hóa lại passage khi nạp/tìm; hai phương pháp có cùng tham số/trường kết quả chính |
| Trang xem | 905 liên kết tồn tại, 180 nút phát; cú pháp và 5 trường hợp sự kiện giả lập qua, chưa phát video thật trong trình duyệt |

**Quan sát trước/sau phương pháp:**

- `Spotify`: hai phương pháp đều xếp 900–930 giây đầu tiên ở cả ba chế độ. Câu diễn đạt lại về nền tảng nghe nhạc: TF-IDF kết hợp 940–970 → E5 900–930 giây; đều nằm ở phần Spotify.
- `HTML5 JavaScript`: kết hợp đều 740–770 giây. E5 có thể trả kết quả lời nói dù không có từ trùng chính xác; điều này chưa chứng minh kết quả đúng hơn.
- Câu hỏi đưa nội dung qua mạng: TF-IDF kết hợp 40–70 giây (Nội dung) → E5 380–410 giây (thiết bị), vẫn chưa xếp phần truyền tải đầu tiên. E5 không tự giải quyết mọi câu diễn đạt lại.
- `MPEG-DASH`, chỉ slide: TF-IDF 780–810 → E5 520–550 giây, xếp phần khác chủ đề lên trước. `Capture devices`, chỉ lời nói: E5 đứng đầu 980–1009 giây ở cuối bài; đây là trường hợp cần phân tích tiếp.
- Chuỗi vô nghĩa `zzqvxyzzqvunseenlexeme` vẫn có điểm E5 kết hợp khoảng 0.802 ở 740–770 giây. Điểm cao không phải độ tin cậy hoặc xác suất đúng. Chưa chọn ngưỡng từ chối, không thay cấu hình để sửa riêng các ví dụ này.

Các nhận xét dựa trên thứ hạng, ảnh và văn bản nguồn; chưa có lượt chấm đáp án độc lập từ video. Thời gian nạp TF-IDF/E5 trước đây có phạm vi import khác nhau nên không so trực tiếp như benchmark công bằng. Unit test cơ chế dùng encoder giả lập; kiểm tra mô hình thật và độ đúng công thức là bằng chứng riêng, không phải độ chính xác retrieval.

**Quyết định:** giữ `E5-v01-001` làm baseline pretrained cùng `TFIDF-v01-001`, chưa chỉnh trọng số, prompt, ngưỡng hoặc văn bản theo kết quả smoke. Bước 6.3 cũng đủ điều kiện vì hai lớp tìm kiếm đã được kiểm tra cùng hợp đồng gọi và bộ lọc. Tiếp theo làm giao diện bước 7; đánh giá chất lượng cần nhãn độc lập ở bước 8–9.

**Bằng chứng:** [hướng dẫn chạy](HUONG_DAN_E5.md), [bảng so sánh đủ top 5](results/embeddings/E5-v01-001/comparison.json), [dự đoán E5](results/embeddings/E5-v01-001/predictions.json), [kiểm tra encoder/cosine/nguồn](results/embeddings/E5-v01-001/validation.json), [giao diện chung](results/embeddings/E5-v01-001/shared_api_checks.json), [trang đối chiếu](results/embeddings/E5-v01-001/review.html). Hồ sơ [E5-v01-001](results/experiments/E5-v01-001/experiment.json) được lưu bằng `src/record_experiment.py --spec config/experiments/E5-v01-001.json`, giữ bản sao vector/cấu hình/nguồn/mã/kết quả và hash tham chiếu video/ảnh/trang HTML. Trọng số lớn ở cache D không sao chép, hash mô hình/tokenizer được giữ trong metadata.

**Giới hạn còn lại:** lỗi ASR vẫn còn; OCR vẫn có lỗi nhỏ; dữ liệu chỉ một video và 12 câu chưa có nhãn. Mean pooling đoạn có thể ưu tiên ngữ cảnh chung; nguồn OCR nhiều chữ/ASR sai từ và bộ lọc chồng lấn có thể ảnh hưởng thứ hạng, chưa có thí nghiệm tách tác động để kết luận nguyên nhân. Không có số độ chính xác toàn bộ hoặc phản hồi người dùng về trang E5 mới. Nếu thay ASR/OCR, tạo corpus mới và xây lại cả hai chỉ mục, giữ các phiên bản này để đối chiếu.

## 10. APP-v01-001 — ứng dụng tìm kiếm và phát video, bước 7

Ngày thực hiện: **06/12/2026**. **Vấn đề trước thay đổi:** hai phương pháp đã tìm được bằng CLI và trang HTML có truy vấn cố định, chưa có ứng dụng nhập câu hỏi mới rồi chọn kết quả để phát video. **Sau thay đổi:** có `src/app.py` chạy Streamlit cục bộ, dùng adapter `src/demo_backend.py`, chọn TF-IDF/E5 và ba nguồn, hiển thị tối đa 5 kết quả, bằng chứng ASR/OCR/ảnh và trình phát.

**Cấu hình/phạm vi:** Streamlit 1.68.0; Python 3.11, `.venv` hiện có, loopback `127.0.0.1:8501`. Dùng nguyên hai chỉ mục `TFIDF-v01-001`, `E5-v01-001` và corpus `5abc6d283bba54df66f4235b33dbea69bd38090a494b5503c86172ad066639e4`: 50 đoạn của v01, cùng ASR/OCR và chính sách 0.5/0.5/lọc trùng ở bước 6. Không thử mô hình hoặc cấu hình xếp hạng mới, không điều chỉnh theo truy vấn. Video/tiêu đề đọc từ metadata; mốc phát `max(0,start-2)`, truyền số giây nguyên cho `st.video`. Các cửa sổ hiện có bắt đầu tại giây nguyên.

**Thay đổi sản phẩm:** form nhập câu hỏi/phương pháp/nguồn; cache mô hình/chỉ mục khi dùng lần đầu, cache video có giới hạn, khóa tài nguyên khi tìm ở nhiều phiên. Dấu thay đổi nguồn làm mới cache; retriever kiểm tra lại hash khi nạp. Có thông báo khi thiếu metadata/chỉ mục/video/ảnh, truy vấn rỗng hoặc E5 vượt 512 token. Chọn kết quả giữ ID/mốc/chữ nguồn; nhấn phát lại tăng phiên bản container để yêu cầu dựng lại trình phát. Hành vi thật của frontend còn cần kiểm tra trên trình duyệt.

**Đã chạy và đo:**

| Phép kiểm tra | Kết quả |
| --- | --- |
| Toàn bộ unittest cuối | 35 qua: 26 cũ, 6 adapter demo, 3 AppTest; thời gian lệnh khoảng 16.234 giây, không phải benchmark ứng dụng |
| Tìm kiếm trong AppTest | Hai phương pháp × ba chế độ dùng mô hình thật; mỗi resource nạp một lần qua nhiều lần chạy; kết quả mẫu/ID/mốc và ASR/OCR khớp baseline |
| Trạng thái phát | Tham số start_time, chọn kết quả khác và tăng nonce khi phát lại cùng kết quả đã kiểm tra; không xác nhận frontend đã tua/phát |
| Máy chủ thật | Health 200; 5 truy vấn TF-IDF + Spotify E5 ở chế độ kết hợp qua WebSocket, có cùng kết quả/bằng chứng như baseline |
| Media thật | HTTP Range 206; hash toàn bộ video ở lượt đầu khớp nguồn; FFmpeg giải mã tại 6 mốc phát, hash ảnh khớp video gốc cùng thời điểm |
| Không đổi baseline | 161 mục trong hai manifest cũ được đối chiếu hash; ASR/OCR/corpus/mã retrieval/chỉ mục/dự đoán cũ không đổi |
| Phát trên trình duyệt | **Chưa kiểm chứng**: browser access host unavailable; truy cập cửa sổ Chrome cũng không lấy được trạng thái |
| Nhãn đáp án/độ liên quan | Không có nhãn mới; không tính Success@5/MRR hoặc độ đúng mốc phát bằng nghe |

**Quá trình kiểm tra và các lần không được dùng làm bằng chứng cuối:**

- Lượt kiểm thử đầu có 35 test qua. Sau đó bổ sung xử lý ảnh mất giữa các lần rerun và tình huống kiểm tra tương ứng; một lượt fixture lỗi vì gọi ô nhập ngay sau khi giả lập metadata thiếu làm trang `st.stop`. Đã cho AppTest dựng lại trang bình thường trước khi nhập; lượt cuối 35 test qua. Giữ log lỗi ở `unittest.log`, log cuối ở `unittest_final.log`.
- Probe máy chủ đầu đã qua 6 trường hợp. Khi thêm hash mã và truyền đường dẫn output tương đối, báo cáo đã được ghi nhưng lệnh lỗi ở bước in đường dẫn tóm tắt do trộn relative/absolute. Đã resolve output trước, giữ `server_checks_final.json` và ghi lỗi công cụ trong `trial_notes.json`.
- Probe trước đó chỉ đối chiếu chữ cho 5 lượt TF-IDF; cờ `false` ở lượt E5 có nghĩa chưa chạy kiểm tra đó, không phải đã phát hiện chữ sai. Đã bổ sung đối chiếu với dự đoán E5 tương ứng và dùng `server_checks_complete.json` làm bằng chứng cuối: cả 6 lượt đều kiểm tra chữ và khớp. Giữ các báo cáo cũ để truy vết.
- Đã thử công cụ browser, nhận lỗi kết nối; không thay phép kiểm tra server/AppTest thành tuyên bố đã xem/nghe trong trình duyệt. Không đổi thiết lập trình duyệt hoặc yêu cầu cài tiện ích để vượt lỗi này.

**Quyết định:** giữ `APP-v01-001` làm demo cục bộ đầu tiên trên dữ liệu hiện có. Mã và kiểm tra tự động bước 7 đã hoàn thành; để riêng checkbox người dùng xem/nghe ít nhất 5 kết quả trước khi xác nhận toàn bộ bước. Bảng truy vấn/mốc trong [HUONG_DAN_DEMO.md](HUONG_DAN_DEMO.md) phục vụ kiểm tra luồng, không được coi là nhãn retrieval. Tiếp đó mở rộng pilot và gán nhãn ở bước 8.

**Bằng chứng:** [kiểm thử cuối](results/demo/APP-v01-001/test_checks.json), [log đầy đủ](results/demo/APP-v01-001/unittest_final.log), [máy chủ/media cuối](results/demo/APP-v01-001/server_checks_complete.json), [kiểm tra giữ baseline](results/demo/APP-v01-001/baseline_checks.json), [các lần thử/giới hạn browser](results/demo/APP-v01-001/trial_notes.json). [Hồ sơ APP-v01-001](results/experiments/APP-v01-001/experiment.json) được lưu bằng `src/record_experiment.py --spec config/experiments/APP-v01-001.json`, gồm mã/cấu hình/nguồn/chỉ mục và báo cáo; video/ảnh/trọng số lớn không sao chép mặc định.

**Giới hạn:** chưa xem bố cục, nghe tiếng, xác nhận autoplay, tua hay phát lại cùng đoạn trên trình duyệt thật; không coi hash ảnh giải mã là bằng chứng đã nghe/xem qua UI. Mốc phát là đầu cửa sổ có ngữ cảnh trước 2 giây, chưa căn tới từng câu. Chỉ v01 tìm được, ASR còn lỗi và E5 còn trường hợp sai chủ đề như mục 9. Cache dùng stat để phát hiện thay đổi rồi nạp/kiểm tra hash; không phải cơ chế theo dõi file bị cố ý thay mà giữ nguyên size/mtime. Chưa đo tải nhiều người dùng hoặc triển khai Internet.

## 11. RET-v01-001 — giải thích kết quả truy vấn multimedia

Ngày thực hiện: **07/12/2026**. Người dùng báo TF-IDF nguồn lời nói không ra kết quả, nguồn slide/kết hợp ra đúng; E5 cả ba nguồn khá đúng. Tin nhắn đầu viết “multi media”; sau câu hỏi đối chiếu, người dùng xác nhận đã gõ **`multimedia` viết liền**. Giữ nguyên cả tin nhắn và xác nhận ở [user_feedback.json](results/diagnostics/RET-v01-001/user_feedback.json), tách khỏi đầu ra mô hình.

**Vấn đề và cấu hình:** chẩn đoán sự khác biệt nguồn/phương pháp trên nguyên corpus 50 đoạn, TFIDF-v01-001 và E5-v01-001, ba chế độ, trọng số/lọc trùng cũ. TF-IDF dùng từ đơn + bigram giữ dấu; E5 pretrained với prefix/pooling/L2 ở mục 9. Không thay transcript, OCR, corpus, chỉ mục, cấu hình hoặc UI. So sánh thêm `multi media` để kiểm tra khác biệt cách gõ, không tự đổi truy vấn của người dùng.

**Kết quả đã chạy:**

| Chuỗi truy vấn | TF-IDF lời nói | TF-IDF slide | TF-IDF kết hợp | E5 lời nói / slide / kết hợp |
| --- | ---: | ---: | ---: | --- |
| `multimedia` | 0 | 5 | 5 | 5 / 5 / 5 |
| `multi media` | 5 | 2 | 5 | 5 / 5 / 5 |

Các số là số kết quả trả về sau lọc với top_k=5, **không phải số kết quả đúng**. Chạy tổng 12 lượt, không đo benchmark thời gian. Phản hồi “đúng/khá đúng” của người dùng chỉ áp dụng truy vấn đã xác nhận, chưa có khoảng đáp án, thứ hạng hoặc nhãn cho từng kết quả. Không tính Success@5/MRR hay suy ra chất lượng toàn bộ E5.

**Nguyên nhân kiểm chứng được:** từ vựng TF-IDF của ASR không có `multimedia`; vector câu hỏi viết liền ở nguồn lời nói có 0 phần tử khác 0, nên toàn bộ điểm lời nói bằng 0 và bị lọc. Văn bản ASR có dạng `beauty media` (ví dụ quanh 69.79–74.05 giây trong transcript), không có từ đúng để TF-IDF khớp. OCR có `multimedia` trong 30/50 cửa sổ được lập chỉ mục, nên nguồn slide tìm được; ở truy vấn này điểm kết hợp đến từ OCR. Đây là lỗi chữ đầu vào/giới hạn khớp từ, không phải bằng chứng giao diện không hiển thị kết quả có sẵn.

Với cách gõ có khoảng trắng, analyzer sinh `multi`, `media`, `multi media`; chỉ `media` có trong từ vựng ASR và xuất hiện ở 15/50 cửa sổ. Vì vậy cách này trả được kết quả lời nói, không tương đương truy vấn viết liền. E5 mã hóa câu hỏi thành vector thay vì yêu cầu cùng token; kết quả được người dùng đánh giá khá đúng trong ví dụ này, nhưng không sửa các lỗi chữ của ASR và chưa bảo đảm các truy vấn khác đúng.

**Quyết định:** giữ nguyên baseline để có ví dụ phân tích tác dụng bổ sung của OCR và khác biệt giữa tìm theo từ với embedding. Không thay `beauty media` thành `multimedia` bằng quy tắc chỉ để khớp câu hỏi, không ghép/tách chữ hoặc thêm từ đồng nghĩa riêng cho ví dụ đánh giá này. Ưu tiên kế hoạch ASR-v01-001 trên cùng 5 clip có bản chép đối chiếu; kế hoạch đó vẫn **chưa chạy**. Nếu chấp nhận ASR mới, tạo lại corpus và cả hai chỉ mục rồi so sánh trên cùng phạm vi.

**Bằng chứng:** [12 lượt và kiểm tra từ vựng](results/diagnostics/RET-v01-001/diagnostic.json), [phản hồi người dùng](results/diagnostics/RET-v01-001/user_feedback.json), [hồ sơ RET-v01-001](results/experiments/RET-v01-001/experiment.json). Hồ sơ được lưu bằng `src/record_experiment.py --spec config/experiments/RET-v01-001.json`, giữ cấu hình/nguồn/bằng chứng; không sửa các snapshot cũ. Việc người dùng đã thử tìm kiếm chưa xác nhận lượt phát/nghe đủ 5 kết quả của bước 7.

## 12. PILOT4-001 — mở rộng bốn bài và chuẩn bị gán nhãn, bước 8

Ngày thực hiện: **07/12/2026**. Người dùng yêu cầu tiếp tục bước 8. Đã tiến hành phần mở rộng; mục xác nhận phát/nghe trực tiếp ở bước 7 vẫn được để riêng, không suy ra hoàn tất chỉ từ yêu cầu đi tiếp.

**Trước/sau:** trước có hai chỉ mục cho 50 đoạn v01; sau có hai chỉ mục mới cho 230 đoạn v01–v04. Giữ nguyên transcript/OCR/corpus/chỉ mục v01 cũ và các snapshot trước. Đây là **baseline mở rộng dữ liệu**, không phải kết luận ASR hoặc retrieval đã chính xác hơn. Kế hoạch ASR-v01-001 vẫn chưa chạy.

**Cấu hình:** Whisper small CPU int8, 4 luồng, vi, VAD, beam 5, word timestamps, không prompt/hotwords. OCR vẫn Paddle + Tesseract vie+eng; video mới được xem frame đầu/giữa/cuối rồi đặt crop theo vùng trắng của slide để loại viền và dải người tham gia. Không dùng PDF/alignment làm đầu vào chữ OCR. Gom trạng thái với ngưỡng và độ ổn định cũ, 1 Hz; cửa sổ 30 giây/dịch 20 giây. TF-IDF/E5 giữ cấu hình và chính sách xếp hạng cũ, cùng corpus/thứ tự ID. E5 không cắt ngầm văn bản.

| Video mới | Frame | Trạng thái OCR | Đoạn ASR | Mục từ theo Whisper | Cửa sổ tìm kiếm | Suy luận ASR được dùng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| v02 | 1353 | 20 | 294 | 4027 | 68 | 536.272 giây |
| v03 | 983 | 12 | 207 | 2943 | 50 | 344.242 giây, lượt chạy lại thành công |
| v04 | 1226 | 15 | 208 | 3632 | 62 | 477.638 giây |

Đây là số đếm đầu ra, không phải độ đúng nhận dạng. Cộng v01 có 231 cửa sổ; một outro v01 rỗng bị bỏ qua, còn **230 tài liệu có cả ASR/OCR**. Ba bài mới có 47 trạng thái slide, gồm hiệu ứng xuất hiện từng phần và quay lại slide trước; không tương đương 47 trang PDF. v02 có slide Regularization ở cuối khoảng 1347–1352.539 giây, được giữ vì có trên hình thực tế.

**Các lần lỗi và quyết định xử lý:**

1. Lượt đầu chạy ASR/OCR/frame và công cụ kiểm tra có thời gian chồng lấn. ASR v03 bị `RuntimeError: mkl_malloc: failed to allocate memory` sau 373.339 giây tổng lệnh, chưa sinh JSON hoàn chỉnh. Giữ log chữ đã in và WAV gốc; không dựng lại timestamp từ log để giả làm đầu ra đủ. Sau khi v04/các tác vụ nặng khác xong, chạy lại toàn v03 với **cùng cấu hình** và stem mới `v03_retry`, thành công. JSON retry được giữ và sao chép nguyên byte sang đường dẫn active `v03.json`; TXT/SRT cũng có bản sao tên v03, còn audio vẫn được liên kết tới retry. Không gọi việc chạy lại này là cải thiện độ chính xác.
2. Nhánh UI gán nhãn đầu dùng `st.data_editor`/bảng Arrow bị lỗi pyarrow yêu cầu NumPy 2.0 trong khi môi trường đang dùng 1.26.4. Giữ mã nhánh không chọn ở `label_app_arrow_attempt.py`; chuyển sang các trường biểu mẫu, không nâng NumPy hoặc đổi môi trường mô hình để vượt lỗi. Các kiểm thử lưu/thêm khoảng/kiểm tra chéo sau đó qua.
3. Công cụ đối chiếu đoạn cũ kiểm tra liên kết tới `validation.json` trước khi file này có trong lần chạy đầu cho video mới. Giữ mã/trang lỗi ban đầu, sửa thứ tự ghi báo cáo rồi audit trang. Một lần sửa ban đầu bị lỗi thụt dòng và được sửa ngay; không thay thuật toán ghép hay nguồn corpus. Trang v02/v03/v04 cuối cùng đều qua kiểm tra nguồn, cách ghép, liên kết và anchor.

Các chi tiết/đường dẫn ở [trial_notes.json](results/pilot_expansion/PILOT4-001/trial_notes.json). Thời gian các lượt có mức tranh chấp tài nguyên và retry khác nhau, không dùng làm benchmark tốc độ công bằng.

**Kiểm tra dữ liệu:** đã xem contact sheet của toàn bộ 47 trạng thái mới và đối chiếu 9 mẫu chữ/ảnh. OCR vẫn có lỗi dấu/từ và công thức toán mất ký hiệu/chỉ số; không tính tỷ lệ đúng từ các mẫu này. Các trang OCR chỉ kiểm tra PTS, timeline, polygon, nguồn và tính nhất quán chữ. Có trang nghe 5 mốc cho mỗi bài mới và 10 đoạn ghép mỗi bài; người dùng chưa được ghi nhận đã nghe/chấm các mẫu mới. Không chạy lại 20 lượt nguyên khung/crop của v01 cho các bài mới và không tạo kết quả so sánh đó khi chưa chạy.

**Hai chỉ mục mới:**

- `TFIDF-pilot4-001`: ASR `(230,6478)`, OCR `(230,3178)`; fit 0.078087 giây, build 0.504300 giây trong lượt ghi nhận.
- `E5-pilot4-001`: mỗi nguồn `(230,384)`; tối đa 145 token ASR, 486 token OCR, 0 đoạn bị cắt. Build 27.971847 giây gồm nạp/hash 9.177636, mã hóa ASR 6.168404 và OCR 12.249645 giây.
- Cùng bản ghi/corpus/chính sách; kiểm tra nạp lại giữ kết quả và không mã hóa lại passage khi tìm. Demo dùng hai chỉ mục này; cấu hình cũ được giữ ở `config/app_pilot_v01_baseline.json`, CLI mặc định v01 cũ không tự bị đổi.
- 4 smoke query được cố định trước khi xem kết quả chỉ mục mở rộng × 3 chế độ × 2 phương pháp = 24 lượt; 22 phản hồi không rỗng, **không phải 22 lượt đúng**. TF-IDF lời nói rỗng với `Sampling`, `Linear regression`, tiếp tục phản ánh giới hạn chữ ASR/khớp từ.

**Kiểm thử và tích hợp:** 44 test qua (26 lõi, 9 hồi quy demo v01, 8 gán nhãn, 1 ứng dụng pilot4). Các kiểm thử v01 được ghim vào cấu hình baseline để không nhầm thay corpus với hồi quy mã. Kiểm tra máy chủ thật có 6 lượt, media HTTP Range 206, cấu hình mốc/ASR/OCR đúng nguồn và hash ảnh FFmpeg tại mốc phát khớp video gốc, bao phủ bốn file video. Lượt đầu chỉ phủ ba file, được giữ; thêm `Product-driven` làm **probe chuyển nguồn v02**, không thêm vào benchmark relevance hoặc bộ 20 câu development. Chưa xác nhận bố cục/phát/nghe bằng trình duyệt thật.

**Bộ development:** tạo CSV đúng 7 cột với 20 gợi ý của trợ lý, 8/4/4/4 và 10 keyword/10 paraphrase, phân công mỗi thành viên 10. Giữ seed và manifest; thời gian/nguồn đáp án trống, không lấy từ top kết quả của mô hình. Công cụ gán nhãn chỉ hiển thị video gốc và trường nhập; lưu bản đang làm riêng có lịch sử, hỗ trợ nhiều khoảng/video và kiểm tra người viết/duyệt khác nhau. Sửa câu đã duyệt làm mất xác nhận kiểm tra chéo. Các fixture kiểm thử có đáp án giả chỉ nằm trong thư mục tạm, không đưa vào bộ tham chiếu thực.

Validator xác định seed **chưa sẵn sàng đánh giá**. Chưa gọi 20 gợi ý là câu hỏi do hai thành viên viết, chưa đánh dấu nguồn hoặc đáp án thay nhóm, chưa có Success@5/MRR. Nhóm cần xem video, viết/chỉnh câu, gán mọi khoảng đáp án và kiểm tra chéo; mọi câu pilot này là development. Cách viết câu và nguồn bằng chứng là hai thuộc tính độc lập.

**Quyết định:** giữ baseline mở rộng để nhóm làm tiếp phần gán nhãn, chưa coi toàn bộ bước 8 hoàn thành. Giữ cả các lần thử lỗi/không chọn, không sửa ASR/OCR hoặc trọng số để khớp câu hỏi. Khi nhãn được chốt, ghi thành phiên bản nhãn riêng trước bước 9; nếu thay ASR/OCR, xây lại corpus và cả hai chỉ mục.

**Bằng chứng:** [hướng dẫn bước 8](HUONG_DAN_BUOC_8.md), [các kiểm tra retrieval](results/pilot_expansion/PILOT4-001/retrieval_checks.json), [test_checks.json](results/pilot_expansion/PILOT4-001/test_checks.json), [máy chủ/media cuối](results/pilot_expansion/PILOT4-001/server_checks_complete.json), [giữ baseline](results/pilot_expansion/PILOT4-001/baseline_checks.json), [hồ sơ PILOT4-001](results/experiments/PILOT4-001/experiment.json). Hồ sơ lưu bằng `src/record_experiment.py` qua `src/record_pilot4.py`, giữ bản sao cấu hình/mã/nguồn/chỉ mục và hash tham chiếu video/audio/ảnh; không sao chép trọng số lớn ở D.

## 13. QDEV-pilot4-001 — nhận nhãn của nhóm và hoàn tất bàn giao bước 8

Ngày thực hiện: **12/12/2026**. Người dùng gửi ảnh trang gán nhãn báo đủ 20 câu và yêu cầu làm các phần còn lại trong bước 8. Đã đọc bản `data/pilots/annotation_working.json` được nhóm lưu, thay vì suy ra đáp án từ ảnh hoặc dự đoán tìm kiếm.

**Trước/sau:** CSV active trước xuất là bản nháp 20 câu với mốc/nguồn trống, chưa có file nhật ký duyệt chốt. Sau xuất có `queries_dev.csv` đúng 7 cột, 20 câu/20 khoảng đáp án và `queries_dev_reviews.json`; validator báo `ready_for_evaluation=true`, không có mục thiếu. Có 10 keyword/10 paraphrase; phân bố v01–v04 là 8/4/4/4; 17 khoảng both, 3 slide. A và B mỗi người có 10 câu được xác nhận và duyệt chéo 10 câu. Cả 20 câu giữ nguyên cách viết của gợi ý trợ lý; xác nhận xem/chỉnh và duyệt do nhóm nhập, không gọi đây là 20 câu do nhóm tự viết mới.

**Cấu hình/phạm vi tham chiếu:** dùng nguyên `src/query_annotations.py` để kiểm tra thời gian hữu hạn, giới hạn theo metadata, người phụ trách khác nhau và đủ ba xác nhận. `src/finalize_dev_labels.py` xuất cùng định dạng với hai nút tải trên trang; không suy luận hoặc sửa câu hỏi, mốc, nguồn và tên người duyệt. Không chạy ASR/OCR hoặc tìm kiếm để tạo nhãn. TFIDF-pilot4-001, E5-pilot4-001, nguồn và chính sách chung giữ nguyên. Những câu này thuộc development vì nhóm có thể dùng để chỉnh hệ thống, không phải test cuối.

**Kiểm tra đã chạy:** xác nhận cấu trúc bản đang làm, xuất và đọc lại CSV/JSON cho cùng dữ liệu, giữ nguyên hash bản đang làm; CLI kiểm tra bộ đã xuất qua. Tám kiểm thử gán nhãn hiện có qua trong 1.473 giây theo unittest; đây là thời gian kiểm thử, không phải benchmark tốc độ. Kiểm tra toàn bộ snapshot của chín hồ sơ trước và các nguồn/corpus/chỉ mục hiện tại được chọn từ manifest PILOT4-001 đều khớp; danh sách cụ thể nằm ở `baseline_checks.json`. Không chạy lại toàn bộ kiểm thử mô hình vì không thay mô hình/thuật toán.

**Quan sát cần giữ cho bước 9:** độ dài khoảng đáp án nhỏ nhất/trung vị/lớn nhất là 53/108.5/779 giây. Năm khoảng dài hơn 300 giây: dev02 779 giây, dev10 và dev11 mỗi khoảng 522 giây, dev17 467 giây, dev19 312 giây. Mốc 300 giây chỉ là cờ mô tả, không phải ngưỡng đánh giá đúng/sai. Giữ nguyên nhãn; câu tổng quan có thể cần khoảng rộng, nhưng giao thời gian nhỏ không tự chứng minh đã định vị đúng nội dung. Bước 9 cần chốt quy tắc trước khi xem kết quả và phân biệt tìm đúng vùng chủ đề với định vị chính xác. Bộ này có 17 both/3 slide/0 speech riêng; cần nêu rõ phạm vi bằng chứng khi so sánh nguồn.

**Quyết định:** nhận phiên bản `QDEV-pilot4-001` làm bộ development để sang bước 9. Giữ CSV trước xuất ở `results/query_annotation/QDEV-pilot4-001/before_export/`, seed và lịch sử bản đang làm nguyên trạng. Bản chốt và hồ sơ không ghi đè ID cũ; nếu sửa nhãn phải lưu phiên bản mới. Cập nhật tiến độ và đầu hướng dẫn bước 8; chưa chạy đánh giá bước 9 theo yêu cầu hiện tại.

**Giới hạn:** xác nhận của nhóm được lưu đúng nhưng chưa có lượt nghe/xem độc lập mới để chấm lại ngữ nghĩa hay tìm hết mọi đáp án trong kho. Mỗi câu hiện chỉ có một khoảng. Không có Success@5/MRR, không có WER/CER mới hoặc số đo độ đúng timestamp; kiểm tra dữ liệu không thay các phép đo này. Các việc nghe mẫu ASR bài mới và xác nhận trình phát bước 7 vẫn được theo dõi riêng, không đánh dấu từ ảnh thông báo gán nhãn.

**Bằng chứng:** [bộ CSV](data/pilots/queries_dev.csv), [nhật ký duyệt](data/pilots/queries_dev_reviews.json), [readiness](results/query_annotation/QDEV-pilot4-001/readiness.json), [kiểm tra xuất](results/query_annotation/QDEV-pilot4-001/export_checks.json), [kiểm thử](results/query_annotation/QDEV-pilot4-001/test_checks.json), [bàn giao](results/query_annotation/QDEV-pilot4-001/README.md), [hồ sơ](results/experiments/QDEV-pilot4-001/experiment.json). Lưu bằng `src/record_experiment.py --spec config/experiments/QDEV-pilot4-001.json`; nhãn tham chiếu và xác nhận người dùng tách khỏi đầu ra mô hình.


## ASR-WER-000 và EVAL-protocol-001 (16/12/2026, Claude)

**ASR-WER-000.** Repo đã có bản nghe chép tay cho 5 clip v01 và 5 clip v02 (tổng khoảng 200 giây, 614 âm tiết) nhưng chưa tính WER. Script `src/asr_wer.py` so `asr_text` (chữ ASR toàn bài cắt theo mốc clip) với `verified_text`. Đơn vị âm tiết; chuẩn hóa NFC, chữ thường, bỏ dấu câu, giữ dấu.

| Phạm vi | Số clip | Âm tiết tham chiếu | WER | CER |
| --- | ---: | ---: | ---: | ---: |
| v01 | 5 | 301 | 12,0% | 9,2% |
| v02 | 5 | 313 | 14,7% | 9,9% |
| Tổng | 10 | 614 | **13,4%** | **9,5%** |

Giới hạn: mẫu nhỏ; chữ ASR lấy từ lượt chạy toàn bài nên có thể lệch nhẹ ở biên clip. Thí nghiệm `ASR-v01-001` phải chạy lại cả cấu hình gốc trên đúng audio clip (`src/asr_experiment.py`) để so công bằng, không so trực tiếp với số này.

**EVAL-protocol-001.** Quy tắc chấm bước 9 được ghi vào `config/eval_pilot.json` trước khi chạy đánh giá lần nào. Lý do chọn "giao ≥ 50% khoảng ngắn hơn": cửa sổ 30 giây chồng nhau 10 giây, nên một nội dung luôn thuộc ít nhất một cửa sổ có giao ≥ 50%; với đáp án ngắn hơn đoạn, quy tắc vẫn công nhận đoạn chứa trọn đáp án. Hai quy tắc phụ (giao bất kỳ; đoạn nằm ≥ 80% trong đáp án) chỉ dùng để kiểm tra độ nhạy, không dùng để chọn kết quả đẹp hơn.


## EVAL-pilot4-001, ASR-v01-001 và ASR-v01-002 (16/12/2026, Claude)

**EVAL-pilot4-001.** Chạy `src/evaluate.py` trên đúng gói release `v1.0-pilot` (SHA-256 `a4e3f707…cf22`) giải nén vào bản clone của Poc, hai chỉ mục pilot4 không đổi, mô hình E5 cùng revision và hash tại máy mới. Quy tắc chấm theo `config/eval_pilot.json` chốt trước. Kết quả chính (Success@5 / MRR@10): TF-IDF lời nói 0,80/0,68, slide 0,80/0,70, kết hợp 0,95/0,83; E5 lời nói 0,85/0,62, slide 0,80/0,72, kết hợp 0,85/0,84. So sánh cặp E5 − TF-IDF: cả ba khoảng tin cậy chứa 0. Thời gian truy vấn đo khi máy đang chạy pipeline v05 nên là giới hạn trên. Chi tiết và phân tích lỗi ở `results/evaluation/EVAL-pilot4-001/`.

**ASR-v01-001 (không chọn).** Cùng 10 clip đã nghe (5 v01, 5 v02), cắt lại từ video gốc và nhận dạng riêng từng clip. Gợi ý `initial_prompt` gồm 30 từ Latin xuất hiện nhiều nhất trong OCR slide của chính bài đó (không dùng bản chép tay). WER 21,0% → 26,1%, CER 15,7% → 22,0%. Danh sách từ lẫn mảnh tiếng Việt không dấu và chữ rác ("truy", "http", "John"), có thể làm mô hình lệch. Không thử chỉnh danh sách nhiều lần trên cùng 10 clip để tránh khớp quá mức với tập nhỏ.

**ASR-v01-002 (tốt hơn, chưa áp dụng).** Cùng 10 clip, không gợi ý: Whisper small 21,0% → Whisper medium (`Systran/faster-whisper-medium` revision `08e178d48790749d25932bbc082711ddcfdfbc4f`, CPU int8) **14,5%**, CER 15,7% → 11,5%; thời gian suy luận 31 s → 87 s. Lưu ý WER theo clip cao hơn số 13,4% của ASR-WER-000 vì clip 20 giây cắt ngang câu, mất ngữ cảnh; chỉ so các cấu hình trong cùng thí nghiệm. Áp dụng medium cho toàn bộ dữ liệu đòi nhận dạng lại, tạo corpus và hai chỉ mục mới (ID mới), rồi chạy lại đánh giá; chưa làm.


## ASR-v01-003, ASR-v01-004, ASR-v01-005 và nhãn tập test (16/12/2026, Claude)

**ASR-v01-003 (áp dụng cho toàn bộ dữ liệu).** Cài `nvidia-cublas-cu12` và `nvidia-cudnn-cu12` vào `.venv`, chạy Whisper medium trên GPU (RTX 4060 Laptop, float16). Cùng 10 clip: WER 15,8%, CER 12,7%, 14,6 s (CPU int8 là 14,5% và 87 s; chênh nhỏ do số học float16/int8). Đã nhận dạng lại cả 8 bài vào `processed/transcripts_medium/` (khoảng 25 phút), không ghi đè bản small. `src/transcribe.py` có thêm `--asr-model`, `--device`, `--compute-type`, `--output-dir`; mặc định giữ đúng cấu hình pilot.

**ASR-v01-004 (không chọn).** Whisper large-v3 (`Systran/faster-whisper-large-v3` revision `edaa852ec7e145841d8ffdb056a99866b5f0a478`), cấu hình mặc định: WER 17,9%. Tốt hơn medium ở 6/10 clip nhưng clip cuối v02 bị ảo giác ("cái cái cái…", "Cảm ơn các bạn đã theo dõi và hẹn gặp lại"), 38 lỗi.

**ASR-v01-005.** large-v3 với `condition_on_previous_text=False`, `word_timestamps=True`, `hallucination_silence_threshold=2`: **WER 13,7%, CER 10,9%**, hết ảo giác; chỉ tắt `condition_on_previous_text` thì chưa đủ (17,4%). Medium với cùng tùy chọn tắt điều kiện: 15,8%. Bản large-v3 cho v05–v08 nằm ở `processed/transcripts_large/` và **chỉ dùng để Claude đọc khi đề xuất nhãn tập test**, không đưa vào hệ thống, để nhãn không thiên vị bản ASR đang được đánh giá. Mẫu 10 clip còn nhỏ; mức chênh 2 điểm giữa medium và large-v3 chỉ để tham khảo.

**Lưu ý về tham chiếu v01/v02.** Bản chép tay v01/v02 được làm bằng cách sửa lại chữ của Whisper small, nên có thể nghiêng về small. Các bản so sánh trên vì thế là ước lượng thận trọng cho medium/large-v3. Từ v03 trở đi dùng trang `results/asr/listening.html` (không hiện chữ ASR) để nghe chép, 5 clip mỗi bài theo đúng quy trình `src/review_transcript.py`.

**Nhãn tập test (bản nháp, chờ người duyệt).** 48 câu ở `data/pilots/queries_test_draft.json`. Bước 1: mốc theo trang slide (`src/map_slide_pages.py`, lưu ở `results/query_annotation/test_draft/page_intervals_v1.csv`). Bước 2: Claude đọc lời giảng large-v3 quanh các mốc đó để thu hẹp về đoạn thầy thật sự giải thích (trung vị khoảng 2 phút, dài nhất 5 phút); lý do từng câu ghi ở `label_note`. 10 câu bị thay vì video 7.1 và 8.1 dừng ở khoảng trang 23 (rừng ngẫu nhiên, overfitting, giá trị thiếu, soft-margin, kernel, LibSVM để buổi sau); câu cũ lưu ở `replaced_queries`. Nhóm duyệt bằng `results/query_annotation/test_draft/review.html`.

## RET-pilot8-RRF-001: xếp hạng lai TF-IDF + E5 và lọc theo bài (16/12/2026, Claude)

- **Vấn đề:** Trên bản nháp tập test, TF-IDF mạnh ở câu từ khóa, còn E5 đỡ hơn ở câu diễn đạt lại và slide tiếng Anh. Không phương pháp nào thắng toàn diện. Ngoài ra, với 8 bài, người học thường biết mình cần tìm trong bài nào.
- **Thay đổi:** Thêm `src/hybrid_retriever.py`, cài Reciprocal Rank Fusion với k = 60.
  - k lấy theo bài báo gốc và chốt trong `config/hybrid_rrf.json` trước khi có kết quả; không dò.
  - Bộ lọc theo bài: chỉ xếp hạng các đoạn thuộc những bài đã chọn.
  - Điểm được tính lại bên ngoài các file đã khóa hash, nên chỉ mục cũ vẫn dùng được. Kết quả không lọc trùng khớp tuyệt đối với hàm tìm kiếm gốc (`tests/test_hybrid_retriever.py`).
  - `src/evaluate_hybrid.py` dùng lại đúng giao thức của `evaluate.py` và thêm tùy chọn `--scope lecture`.
  - Demo có thêm phương pháp "Lai TF-IDF + E5 (RRF)" và ô "Bài giảng".
- **Kết quả trên dev** (20 câu, Success@5 / MRR@10, chế độ kết hợp):

  | Phạm vi | TF-IDF | E5 | RRF |
  |---|---|---|---|
  | small, mọi bài | 0,95 / 0,825 | 0,85 / 0,839 | 0,95 / 0,866 |
  | medium, mọi bài | 0,95 / 0,802 | 0,85 / 0,832 | 0,95 / 0,823 |
  | small, chỉ bài chứa đáp án | 1,00 / 0,950 | 0,95 / 0,908 | 1,00 / 0,967 |
  | medium, chỉ bài chứa đáp án | 1,00 / 0,900 | 0,95 / 0,907 | 1,00 / 0,938 |

  - Mọi khoảng tin cậy của chênh lệch giữa RRF và phương pháp đơn tốt nhất đều chứa 0.
  - Ở chế độ chỉ lời nói, RRF thấp hơn TF-IDF một chút (MRR −0,05 đến −0,07), khoảng tin cậy cũng chứa 0.
  - Thời gian truy vấn trung vị: TF-IDF khoảng 7 ms, E5 khoảng 16 ms, RRF khoảng 28 ms.
- **Quyết định:** Giữ RRF làm phương pháp thứ ba trong demo và trong lần chạy test duy nhất. Không kết luận RRF tốt hơn dựa trên dev, vì dev đã gần mức trần. Giữ bộ lọc theo bài; trên test báo cả hai số "mọi bài" và "chỉ bài chứa đáp án".
- **Giới hạn:** Dev nhỏ và đã dùng trong lúc phát triển. Phạm vi "chỉ bài chứa đáp án" giả định người học chọn đúng bài. Thời gian đo trên laptop đang chạy việc khác.
- **Hồ sơ:** `results/experiments/RET-pilot8-RRF-001/`.

### Gói duyệt nhãn cho nhóm

- `build_test_review.py` có thêm `--bundle`: chép ảnh slide vào gói. Không có video thì mở YouTube đúng mốc giây, hoặc chọn file video trên máy.
- Trang duyệt có ô "Tên bạn", lọc theo video, nhập file của bạn kia, và ô tích tự đổi thành "Kiểm tra chéo" khi câu đã có người khác duyệt chính.
- `src/merge_test_reviews.py` gộp file xuất của hai người: chọn bản đã kiểm tra chéo, báo xung đột, sao lưu bản cũ, rồi chạy `validate`.
- Gói gửi đi: `Claude's works/04_Goi_duyet_nhan/Goi_duyet_nhan_CS232.zip`, gồm trang duyệt, trang nghe chép, 30 đoạn âm thanh và `HUONG_DAN.md`.
- Đã thử trên Edge không giao diện, mô phỏng hai người, và chạy thử script gộp. Chưa có nhãn thật nào được thay.
- Demo giờ trỏ vào chỉ mục 8 video (`config/app_pilot.json`); cấu hình cũ giữ ở `config/app_pilot_pilot4.json`. Bảy test demo cũ (`tests/test_demo.py`, `tests/test_pilot4_app.py`) vẫn lỗi y như trước khi sửa, vì chúng dựa vào chỉ mục v01 và chỉ mục 4 video đã cũ.

## APP-pilot8-001 · Chạy bản bàn giao trên máy nhóm ngày 20/12/2026

Trên máy mới, bước kiểm tra tệp của demo dùng đường dẫn mô hình E5 trên ổ H của máy tạo chỉ mục nên gặp FileNotFoundError. Cả demo và kiểm thử hybrid nay dùng cùng hàm e5_model_dir để tìm mô hình đã cấu hình ở ổ D khi thiếu thư mục gốc. Giữ nguyên kiểm tra mã băm, văn bản ASR/OCR, nhãn, chỉ mục và công thức RRF. Mã trước sửa và bằng chứng được lưu trong [hồ sơ APP-pilot8-001](results/experiments/APP-pilot8-001/experiment.json).

Đã sao chép dự án lên D, bổ sung video v05–v08 và tạo bản PDF v01 theo tên trong metadata. Việc cập nhật môi trường lần đầu bị khóa vì chạy từ chính Python cần cập nhật. Dùng Python hệ thống để tạo lại launcher, giữ thư viện đã cài và kiểm tra pip thành công. Windows khóa thư mục gốc cũ nên các thư mục dữ liệu ở đó trỏ đến bản dự phòng. Làm việc trong kho trên D.

Sau sửa, 21 kiểm thử Small qua trong 166,329 giây, gồm kiểm tra phương pháp lai, lọc bài, demo, bộ chấm và WER. Năm truy vấn kiểm tra máy chủ Medium dùng TF-IDF, E5 và RRF trả dữ liệu video HTTP 206 khớp kích thước và 4.096 byte đầu của tệp nguồn. Bốn lượt chọn v05–v08, một lượt tìm toàn kho. Phạm vi là kiểm tra tích hợp trên 8 bài, 1.269 đoạn mỗi phiên bản. Chưa đo độ liên quan mới, chưa chấm nhãn test, chưa nghe bằng trình duyệt. Giữ cách tìm mô hình này cho cả hai bản.
