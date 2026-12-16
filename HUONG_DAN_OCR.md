# Giai đoạn 4: frame, trạng thái slide và OCR trên v01

Toàn bộ quá trình chọn nguyên khung/crop, thử Tesseract và chọn cách kết hợp đã được ghi tập trung trong [NHAT_KY_CAI_TIEN.md](NHAT_KY_CAI_TIEN.md). Bản sao bằng chứng trước/sau nằm tại `results/experiments/OCR-v01-001/` và `OCR-v01-002/`, có manifest/SHA-256 để bảo quản lịch sử.

Đã thực hiện ngày 03/12/2026 trên môi trường CPU của bước 2. Các đường dẫn dưới đây tính từ thư mục gốc `Do An`.

**Cập nhật sau kiểm tra lỗi tiếng Việt:** bộ nhận dạng mặc định hiện là `paddle_tesseract_hybrid`. Paddle giữ vị trí các dòng và kết quả gốc; Tesseract `vie+eng` nhận dạng lại từng vùng chữ từ ảnh. Chọn ứng viên Tesseract khi confidence ≥ 0.5, có ít nhất 4 chữ cái và có ký tự đặc trưng tiếng Việt; nếu không thì giữ Paddle. Đây là quy tắc kinh nghiệm, không phải bộ phân loại ngôn ngữ hoàn hảo. Cả hai văn bản/confidence và nguồn được chọn đều được lưu.

Đã chạy lại toàn bộ 22 trạng thái. 104 dòng dùng kết quả Tesseract, 327 dòng giữ Paddle; ảnh, hộp chữ và mốc thời gian được giữ nguyên. `processed/ocr/v01.json` và trang `review.html` đã dùng bản kết hợp. Bản Paddle ban đầu còn ở `processed/ocr/v01_paddle.json` và `results/ocr/v01/review_paddle.html`.

Trên 20 phép kiểm tra cụm từ development, lấy từ 10 ảnh video và vẫn giữ dấu khi so khớp:

| Bộ nhận dạng | Cụm tiếng Việt giữ đúng / 10 | Cụm tiếng Anh giữ đúng / 10 |
| --- | ---: | ---: |
| Paddle Latin | 1 | 10 |
| Tesseract vie+eng toàn ảnh | 8 | 8 |
| Paddle + Tesseract theo dòng | 8 | 10 |

Đây là phép thử cụm từ nhỏ để chọn cấu hình, không phải độ chính xác toàn slide, CER/WER hoặc đánh giá tìm kiếm cuối cùng. Xem [trang so sánh các bộ nhận dạng](results/ocr/v01/engine_comparison/review.html), `engine_comparison/benchmark.json` và nhãn `phrase_checks.json`. Vẫn có từ/dấu bị sai; ví dụ “thực tế áo” thay vì “thực tế ảo”, hoặc chữ TIỆN trong tiêu đề bị thiếu dấu. Các lỗi còn lại ghi ở `refinement_errors.json`.

## Kết quả

| Công việc | Kết quả thực tế |
| --- | --- |
| Lấy mẫu video | 1.010 frame, cách nhau khoảng 1 giây, giữ ảnh 1920 × 1080 |
| Timestamp | Từ PTS × time_base của frame đã giải mã, không suy từ tên ảnh |
| So sánh OCR | 10 thời điểm × 2 cách: nguyên khung và crop |
| Gom trạng thái | 22 trạng thái theo thứ tự: 17 trạng thái slide và 5 trạng thái ngoài bài giảng |
| OCR toàn bài | 431 dòng nhận dạng, 320 dòng qua bộ lọc, tính cả phần mở đầu/kết thúc |
| Kiểm tra ảnh/chữ | 6 trạng thái được đối chiếu chi tiết; 5 cặp ảnh trước/sau chuyển slide |
| Quay lại slide cũ | Thử A → B → A bằng ảnh thực; giữ ba lần xuất hiện riêng |
| Chạy tiếp từ checkpoint | Đã thử nạp lại đủ 22 trạng thái, không nạp mô hình hay suy luận lại |

Thời gian lượt chạy Paddle đầu: trích frame 99.131 giây; so sánh 20 lần OCR mất 188.291 giây tổng cộng; OCR toàn bộ trạng thái mất 176.494 giây suy luận và 188.087 giây tổng cộng. Bổ sung Tesseract theo dòng mất 22.895 giây suy luận; tổng thời gian suy luận được ghi nhận cho bản kết hợp là 199.389 giây. Các số này là một lượt chạy trên máy hiện tại. Khi chạy lại bằng checkpoint, trường `elapsed_seconds` của JSON tổng hợp ghi thời gian lần chạy lại; số liệu Paddle lượt đầu được giữ ở `results/ocr/v01/first_run_timing.json`, phần bổ sung ở `refinement_summary.json`.

22 trạng thái không tương đương 22 trang PDF. Trang “Nội dung” có hai trạng thái ở giây 33–50 và 50–71, do thay đổi khoảng trắng/bố cục và hình giảng viên. Khi ghép đoạn ở bước 5, cần khử chữ OCR lặp trong cùng đoạn.

## Xem kết quả

- [Trang đối chiếu ảnh và chữ OCR](results/ocr/v01/review.html): ảnh gốc, timestamp, chữ nhận dạng và hộp chữ/confidence.
- [So sánh 10 ảnh nguyên khung và crop](results/ocr/v01/sample_comparison.html).
- `processed/ocr/v01.json`: đầu ra chính để ghép với ASR ở bước 5.
- `processed/frames/v01/manifest.json`: danh sách frame và PTS gốc.
- `processed/frames/v01/slide_states.json`: khoảng thời gian và ảnh đại diện từng trạng thái.
- `processed/ocr/v01/states/`: checkpoint OCR từng trạng thái.
- `results/ocr/v01/validation.json`: kết quả kiểm tra đầu ra.
- `results/ocr/v01/visual_review.json`: phạm vi và ghi nhận kiểm tra bằng mắt.
- `results/ocr/v01/ocr_errors.csv`: 7 ghi nhận lỗi/giới hạn của lượt Paddle ban đầu; bản nguồn ở `ocr_errors.json`. Bản kết hợp có ghi nhận lỗi còn lại ở `refinement_errors.json`.
- `results/ocr/v01/dictionary_audit.json`: kiểm tra bộ ký tự của mô hình đang dùng.
- `results/ocr/v01/alignment_comparison.json`: đối chiếu khoảng slide với alignment do nhóm điền, chỉ dùng sau xử lý.

## Chạy lại

Không cần chạy lại OCR để xem kết quả. Chỉ dựng lại trang xem và kiểm tra cấu trúc:

```powershell
.\.venv\Scripts\python.exe src/review_ocr.py --video-id v01
```

Thứ tự chạy từ đầu:

```powershell
.\.venv\Scripts\python.exe src/download_tesseract_models.py
.\.venv\Scripts\python.exe src/extract_frames.py --video-id v01
.\.venv\Scripts\python.exe src/detect_slides.py --video-id v01
.\.venv\Scripts\python.exe src/run_ocr.py --video-id v01 --mode sample
.\.venv\Scripts\python.exe src/run_ocr.py --video-id v01 --mode all
.\.venv\Scripts\python.exe src/review_ocr.py --video-id v01
```

Chương trình trích frame/gom slide không tự ghi đè manifest đã có; thêm `--force` khi chủ động muốn thay kết quả. OCR tự nạp checkpoint nếu cấu hình/ảnh/trạng thái khớp. Muốn nhận dạng lại toàn bộ, thêm `--force` vào `run_ocr.py`. Nếu thay trọng số mô hình tại cùng đường dẫn, phải dùng `--force` để tránh dùng lại kết quả cũ.

`run_ocr.py` đọc engine từ `config/ocr_v01.json`; có thể dùng `--engine paddle` để chạy riêng baseline. Bản kết hợp dùng lại baseline để nhận dạng tiếng Việt, lưu checkpoint riêng ở `processed/ocr/v01/hybrid_states/`. `tesserocr==2.13.0` đã có trong requirements; bộ ngôn ngữ chính thức `vie`/`eng` nằm ở cache D, cố định revision và kiểm tra mã Git blob/SHA-256 trong `src/download_tesseract_models.py`. Hai runtime được chạy qua tiến trình riêng khi cần, giúp tránh xung đột DLL trên Windows.

Để áp dụng cho video khác, cần tạo và kiểm tra `config/ocr_<video_id>.json` phù hợp bố cục video đó; không sao chép vùng crop/mặt nạ hoặc ID phần mở đầu của v01 một cách máy móc.

## Cấu hình đã chọn

Cấu hình ở `config/ocr_v01.json`. OCR chính dùng **ảnh nguyên khung** sau thử nghiệm 10 thời điểm. Tổng số dòng nhận dạng trong phép so sánh là 222 với ảnh nguyên khung và 215 với crop; số dòng không phải độ chính xác. Nguyên khung được chọn để giữ các nhãn sát mép hình minh họa, vì crop không giải quyết lỗi dấu tiếng Việt.

Gom slide dùng ảnh xám thu nhỏ, làm mờ nhẹ để giảm ảnh hưởng con trỏ, đo tỷ lệ pixel đổi trên ngưỡng và yêu cầu thay đổi tồn tại ít nhất hai frame mẫu. Chỉ gom các frame liên tiếp. Vùng khung giảng viên góc phải được che **khi đối sánh** ở đoạn đầu; ảnh OCR vẫn giữ nguyên.

Các mốc chuyển là ước lượng từ lấy mẫu 1 Hz và yêu cầu ổn định. Chuyển mờ hoặc cảnh động có thể làm mốc phát hiện chậm hơn một chu kỳ; chưa đo độ chính xác tới từng frame. Năm cặp 70/72, 144/146, 486/488, 779/781 và 890/892 giây đã được xem: mỗi cặp chứa một lần chuyển slide, với mốc phát hiện nằm bên trong khoảng đó.

Mở đầu/kết thúc được đánh dấu `content_type="non_lecture"` sau kiểm tra ảnh. Cảnh giới thiệu giảng viên chuyển động được gom khá thô; ảnh đại diện không mô tả mọi thời điểm trong đoạn đó. Giữ dữ liệu để truy vết nhưng bỏ qua các trạng thái này khi lập chỉ mục chữ slide.

## Schema dùng ở bước 5

`processed/ocr/v01.json` là một object; danh sách trạng thái nằm ở `slides`. Mỗi dòng có:

- `state_id`, `video_id`, `start`, `end`: ID và khoảng trên timeline gốc.
- `image_path`, `representative_timestamp`: ảnh gốc và thời điểm của ảnh đại diện.
- `text`: nối các dòng OCR qua bộ lọc confidence ≥ 0.5 và có ký tự chữ/số.
- `lines`: toàn bộ dòng nhận dạng, confidence, polygon và cờ `accepted`; vẫn giữ cả các dòng bị lọc.
- Bản kết hợp còn có `paddle_text`, `paddle_confidence`, `tesseract_text`, `tesseract_confidence`, `source_engine` trên từng dòng. Confidence của hai engine không được coi là cùng mức độ đúng.
- `content_type`: `slide` hoặc `non_lecture`.

Polygon dùng tọa độ pixel của ảnh nguyên khung. Mẫu crop đã cộng lại offset về hệ tọa độ này. Không dùng số trang PDF làm timestamp; PDF và `slide_alignment.csv` không tham gia nhận dạng hay quyết định ranh giới trạng thái.

## Giới hạn chất lượng cần ghi trong báo cáo

Bản Paddle ban đầu mất nhiều dấu tiếng Việt. Kiểm tra trực tiếp từ điển `latin_PP-OCRv5_mobile_rec` cho thấy thiếu 90 ký tự trong dải U+1EA0–U+1EF9; cũng không có dấu tổ hợp để ghép lại các ký tự đó. Hiện tượng thiếu ký tự đã được ghi nhận trong [issue PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR/issues/16339). Tài liệu liệt kê hỗ trợ tiếng Việt không thay thế việc kiểm tra mô hình đã tải. Thành phần Tesseract tiếng Việt được bổ sung để giảm vấn đề này; không sửa hoặc chèn ký tự vào từ điển Paddle.

Không chèn thêm ký tự vào từ điển của mô hình hiện tại: thứ tự lớp đầu ra phải khớp trọng số đã huấn luyện. Tesseract nhận dạng trực tiếp từ ảnh, không lấy chữ PDF hoặc thêm dấu bằng tay. Bản Paddle và ứng viên Tesseract đều được giữ để kiểm tra và so sánh.

Một số nhãn nhỏ trong sơ đồ/hình minh họa bị sai hoặc bản thân chữ trong hình bị méo. Confidence cao không bảo đảm đúng chữ. Chưa có bản chép tham chiếu đầy đủ để đo CER/WER; kiểm tra cấu trúc thành công không có nghĩa OCR chính xác toàn bộ.

Giai đoạn 4 đã hoàn thành công việc pilot với các giới hạn trên được ghi nhận. Tiếp theo là bước 5: ghép ASR và OCR thành bộ đoạn tìm kiếm chung, lọc phần ngoài bài giảng, khử chữ lặp và giữ liên kết tới bằng chứng gốc.
