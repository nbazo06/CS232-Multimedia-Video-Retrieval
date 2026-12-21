# CS232 · Tiến độ đồ án tìm kiếm trong video bài giảng

Cập nhật ngày 21/12/2026 · Nhóm 2 người · Thư mục chính trên máy Poc là `D:\CS232\Do An`.

**Tiếp theo là bước 6.** Hoàn thiện báo cáo 8 bài, slide và video demo. Mục 4.3 và phần phân tích lỗi 6.1–6.2 đã được cập nhật.

| Mốc | Tiến độ đã xác nhận | Kết quả cần có |
|---|---|---|
| 1–3. Dữ liệu, nhãn và đánh giá | Hoàn thành 4 lượt chính thức | [Báo cáo 48 câu](results/evaluation/RET-pilot8-TEST-001/BAO_CAO_DANH_GIA.md) |
| 4. Đo WER | Hoàn thành 40/40 clip | [Small · WER 24,83%, CER 19,86%](BAO_CAO_DO_AN_NHAP.md) |
| 5. Kiểm tra demo | Đã xem 5/5 lượt | 3/5 đạt nội dung, 4/5 khớp mốc dự kiến |
| 5. Phân tích lỗi | Đã đối chiếu 7/7 câu | Giả thuyết trong mục 6.2, chưa xác nhận nguyên nhân |
| 6. Hoàn thiện sản phẩm | [Báo cáo nháp](BAO_CAO_DO_AN_NHAP.md) còn dùng số liệu 4 bài | Báo cáo, slide, video và hướng dẫn chạy |

## 4. Nghe chép và đo WER

- [x] Cả hai thành viên cùng nghe chép 30 đoạn v03–v08, xuất một file `nghe_chep_caHaiNguoi.csv` và lưu bản gốc.
- [x] Sao lưu trước khi nhập. Đã đối chiếu đủ 30 mã, giữ nguyên 10 tham chiếu cũ và toàn bộ chữ ASR.
- [x] Tính [WER và CER](results/asr/wer_v01_v08.json) cho Small trên 40 đoạn, cập nhật mục 4.3 trong [báo cáo](BAO_CAO_DO_AN_NHAP.md). Hồ sơ [ASR-pilot8-WER-001](results/experiments/ASR-pilot8-WER-001/experiment.json).

WER của 30 đoạn nghe chép mới là 29,86%. Mười đoạn v01–v02 được sửa từ đầu ra Small có WER 13,36%. Chưa đo Medium trên cùng bộ mẫu.

## 5. Kiểm tra demo và phân tích lỗi

- [x] Đã ghi nhận 5 lượt trong [phiếu gốc](results/demo/kiem_tra_buoc_5.csv). Nhóm chấm phát lại đạt 5/5. Lượt 1 cần ngữ cảnh sớm hơn. Lượt 5 ghi 24:38, khác mốc RRF 61:38. Khi quay demo, kiểm tra tên phương pháp ở dòng kết quả sau khi bấm Tìm kiếm.
- [x] Đã đối chiếu 7 câu với ASR, OCR và kết quả xếp hạng. Khi lọc đúng bài trên Medium, ít nhất một phương pháp tìm trúng Top 5 ở 5/7 câu. Hai câu còn trượt là test19 và test35.
- [x] Đã cập nhật [báo cáo](BAO_CAO_DO_AN_NHAP.md), [nhật ký](NHAT_KY_CAI_TIEN.md) và [APP-pilot8-002](results/experiments/APP-pilot8-002/experiment.json). Giữ nguyên nhãn và điểm đánh giá.

## 6. Hoàn thiện hồ sơ nộp

- [ ] **A** cập nhật [báo cáo nháp](BAO_CAO_DO_AN_NHAP.md) với tên nhóm, dữ liệu 8 bài, quy trình ASR/OCR, cách ghép đoạn, RRF, lọc bài và WER.
- [ ] **B** thay bảng kết quả cũ bằng số liệu chính thức. So sánh 3 phương pháp, 3 nguồn, 2 phiên bản ASR và 2 phạm vi. Trình bày giới hạn của tập test và đối chiếu với mục 6.2.
- [ ] **Cả nhóm** chuẩn bị slide và quay demo Medium với một câu từ khóa, một câu diễn đạt lại và một lần lọc bài.
- [ ] Kiểm tra [README](README.md) trên máy người còn lại. Mở lại báo cáo, slide và video, thử phát âm thanh trước khi nộp.

## 1–3. Các mốc đã hoàn thành

- [x] Chuẩn bị 8 cặp video/PDF. Small và Medium đều có 1.269 đoạn cùng chỉ mục TF-IDF và E5.
- [x] Tách 20 câu phát triển v01–v04 và 48 câu kiểm thử v05–v08. Hai thành viên cùng duyệt 58 khoảng đáp án trong một buổi.
- [x] Chạy 4 lượt chính thức, kiểm tra 36 cấu hình và lưu hồ sơ `RET-pilot8-TEST-001`.

**Số liệu đối chiếu khi viết báo cáo** · Medium + RRF kết hợp lời nói và slide đạt Top 5 cho 38/48 câu khi tìm cả 8 bài và 43/48 khi người học đã chọn đúng bài. Trên toàn kho, kết quả đầu tiên đúng cho 22/48 câu. Top 5 không đo độ chính xác của mốc phát.

Bộ câu do Claude soạn từng được thử ở dạng nháp. Có 18 khoảng đáp án dài hơn 5 phút. Khoảng tin cậy 95% của chênh lệch Top 5 giữa RRF và từng phương pháp còn lại trên Medium toàn kho với cả hai nguồn đều chứa 0. Tránh kết luận RRF luôn tốt nhất.

**Khi cập nhật tiến độ**, đánh dấu việc đã có bằng chứng, sửa bảng đầu trang và ngày cập nhật. Giữ nguyên kết quả chính thức, không chỉnh tham số theo tập test. Xem [tiến độ cũ](TIEN_DO_DO_AN.md) để tra cứu giai đoạn 4 bài và [nhật ký cải tiến](NHAT_KY_CAI_TIEN.md) để tra cứu từng thử nghiệm.
