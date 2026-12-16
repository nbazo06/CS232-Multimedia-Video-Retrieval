# Hồ sơ thực nghiệm đã lưu

Nhật ký giải thích vấn đề, thay đổi và quyết định nằm ở [NHAT_KY_CAI_TIEN.md](../../NHAT_KY_CAI_TIEN.md).

| ID | Nội dung |
| --- | --- |
| [ASR-v01-000](ASR-v01-000/experiment.json) | Whisper small baseline, 5 bản chép tham chiếu và phản hồi người dùng |
| [OCR-v01-001](OCR-v01-001/experiment.json) | So sánh nguyên khung/crop trên 10 ảnh |
| [OCR-v01-002](OCR-v01-002/experiment.json) | Paddle, Tesseract toàn ảnh và kết hợp theo dòng; giữ bản trước/sau |
| [SEG-v01-001](SEG-v01-001/experiment.json) | Hiệu chỉnh mốc Spotify/outro và corpus sau hiệu chỉnh |
| [TFIDF-v01-001](TFIDF-v01-001/experiment.json) | Baseline TF-IDF: 50 đoạn, 12 truy vấn × 3 chế độ, chỉ mục/cấu hình/kết quả và kiểm tra |
| [E5-v01-001](E5-v01-001/experiment.json) | Baseline E5 trên cùng corpus/truy vấn/chính sách TF-IDF; vector, đối chiếu hai phương pháp, lỗi xếp hạng và kiểm tra |
| [APP-v01-001](APP-v01-001/experiment.json) | Demo Streamlit v01, hai phương pháp/ba nguồn, bằng chứng và phát video; kiểm tra tự động/server đã qua, phát trực tiếp trong trình duyệt chưa kiểm chứng |
| [RET-v01-001](RET-v01-001/experiment.json) | Chẩn đoán `multimedia`/`multi media`, phản hồi demo và từ vựng ASR/OCR; giữ nguyên baseline, chưa có đánh giá relevance định lượng |
| [PILOT4-001](PILOT4-001/experiment.json) | Mở rộng bốn video, hai chỉ mục chung 230 đoạn; 20 gợi ý chưa có nhãn và công cụ kiểm tra chéo. Giữ lỗi bộ nhớ/nhánh UI không chọn, chưa có đánh giá relevance |
| [QDEV-pilot4-001](QDEV-pilot4-001/experiment.json) | Chốt 20 câu/20 khoảng đáp án do nhóm gán và xác nhận kiểm tra chéo; giữ seed/bản trước xuất, cảnh báo khoảng dài, kiểm tra cấu trúc qua; chưa chạy đánh giá relevance |

Các hồ sơ đầu tiên được lập lại từ bằng chứng còn tồn tại; ngày/giờ `captured_at_utc` là lúc lưu bản sao, không tự xác định giờ chạy lịch sử. Các bản sao không được sửa hoặc ghi đè để cập nhật kết quả mới.

Mỗi hồ sơ có `experiment.json`, `metrics.json`, `manifest.json` và các file chụp tại `files/`. Manifest phân biệt bản sao với file chỉ được tham chiếu bằng hash. Giữ video/audio/ảnh nguồn tại vị trí đã ghi hoặc sao lưu riêng; hash không thay thế bản sao dữ liệu.

Lưu lần thử mới bằng `src/record_experiment.py --spec ...`, sau khi tạo hồ sơ JSON với kết quả thực tế ở `config/experiments/`. Chưa có kết quả ASR cải tiến; `ASR-v01-001` mới là kế hoạch trong nhật ký.
