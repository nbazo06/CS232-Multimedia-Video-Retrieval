# Tiến độ đồ án tìm kiếm nội dung trong video bài giảng

Cập nhật ngày 21/12/2026 · Nhóm 2 thành viên · [Hướng dẫn bàn giao](VIEC_CON_LAI.md)

Nhóm tìm kiếm đoạn bài giảng theo lời nói và chữ slide, so sánh TF-IDF, Multilingual E5 và phương pháp lai RRF. Demo hỗ trợ tìm tất cả bài hoặc lọc theo một bài.

## Bàn giao 8 bài ngày 20/12/2026

- [x] Đã tích hợp nhánh `claude/pilot8-rrf-handoff` đến tag `v2.0-pilot8-data` (150cff8) vào main cục bộ. Kho làm việc trên máy này là `D:\CS232\Do An`. Bản dự phòng ở `D:\CS232\Backup-20261220`. Mở thư mục làm việc trên D để sửa mã và dùng Git.
- [x] Đủ 8 MP4 và 8 đường dẫn PDF theo metadata. Đã giữ cả tên cũ của PDF v01. FFprobe xác nhận 8 MP4 có hình và tiếng, thời lượng lệch dưới 0,001 giây so với metadata.
- [x] Đã thiết lập Small và Medium, mỗi bản có 1.269 đoạn và hai chỉ mục. Bản demo Medium nằm tại `D:\CS232\CS232-asr-medium`, dùng chung môi trường Python và liên kết cứng tới video. Đây là bản sao riêng, cần đồng bộ mã khi thay đổi ứng dụng.
- [x] Đã sửa cách tìm mô hình E5 trên máy khác. Có 21 kiểm thử qua trên Small và 5 lượt kiểm tra máy chủ Medium qua cả ba phương pháp, có lọc và không lọc bài. Xem [APP-pilot8-001](results/experiments/APP-pilot8-001/experiment.json).
- [x] Đã xem 5 lượt demo Medium, 4/5 mốc khớp cấu hình dự kiến. Xem [APP-pilot8-002](results/experiments/APP-pilot8-002/experiment.json).
- [x] Ngày 21/12, hai thành viên xác nhận cùng duyệt 48 câu v05–v08 trong một buổi. Đã lưu [CSV](data/pilots/queries_test.csv) và [nhật ký](data/pilots/queries_test_reviews.json) theo chế độ joint_session, giữ nguyên trạng thái chưa duyệt chéo độc lập. Có 58 khoảng đáp án, kiểm tra cấu trúc qua. Xem [QTEST-pilot8-001](results/experiments/QTEST-pilot8-001/experiment.json).
- [x] Nhóm đã nghe chép 30 clip v03–v08. WER Small trên 40 clip là 24,83%. Đã ghi cách tạo tham chiếu ở mục 4.3. Xem [ASR-pilot8-WER-001](results/experiments/ASR-pilot8-WER-001/experiment.json).
- [x] Đã đánh giá chính thức 4 lượt ngày 21/12. Medium + RRF dùng cả hai nguồn đạt Top 5 cho 38/48 câu trên 8 bài và 43/48 khi chọn đúng bài. Xem [báo cáo 48 câu](results/evaluation/RET-pilot8-TEST-001/BAO_CAO_DANH_GIA.md) và [RET-pilot8-TEST-001](results/experiments/RET-pilot8-TEST-001/experiment.json).
- [x] Đã đối chiếu 7 câu, nguyên nhân còn là giả thuyết.
- [ ] Hoàn thiện báo cáo, slide và video theo [tiến độ mới](PROJECT_PROGRESS.md).

Khi cần mở lại demo Medium, chạy trong PowerShell và giữ cửa sổ đó mở.

```powershell
Set-Location -LiteralPath 'D:\CS232\CS232-asr-medium'
& 'D:\CS232\Do An\.venv\Scripts\python.exe' -X utf8 -m streamlit run src/app.py --server.port 8501
```

## Cách sử dụng checklist

- `[x]`: đã hoàn thành và có thông tin hoặc sản phẩm kiểm chứng.
- `[ ]`: chưa hoàn thành hoặc chưa kiểm chứng. Chỉ đổi thành `[x]` sau khi đạt điều kiện của bước đó.
- Làm trọn pipeline trên `v01` trước, sau đó mở rộng sang `v02`, `v03`, `v04`.
- Hai phương pháp dùng cùng video, ASR, OCR, đoạn tìm kiếm và bộ câu hỏi đánh giá.
- Đường dẫn trong tài liệu tính từ thư mục gốc `Do An`. Dùng thư mục `index/` hiện có để lưu chỉ mục.
- Một thư mục đã tồn tại chưa có nghĩa là bước xử lý tương ứng đã hoàn thành.
- Mỗi lần cải tiến phải lưu baseline, cấu hình, kết quả trước/sau, quyết định và bằng chứng trong [NHAT_KY_CAI_TIEN.md](NHAT_KY_CAI_TIEN.md). Dùng ID thực nghiệm mới và giữ bản sao tại `results/experiments/`; không ghi đè hồ sơ cũ.

## Lịch sử pilot 4 bài trước khi mở rộng

| Hạng mục | Trạng thái được kiểm tra |
| --- | --- |
| Dữ liệu pilot | Có 4 cặp PDF–MP4 trong `data/pilots/` |
| Metadata | Đã có đủ 5 cột; thời lượng đo trực tiếp từ MP4 bằng `ffprobe` |
| Đối chiếu slide | Đã có `slide_alignment.csv`: 131 trang PDF, gồm 38 khoảng `in_video` và 93 trang `not_in_video`; đã kiểm tra schema, phủ đủ trang và giới hạn thời gian |
| Công cụ nền | Máy hiện tại có Python 3.11, FFmpeg và ffprobe |
| Môi trường dự án | Bước 2 hoàn thành trên CPU: `.venv`, phụ thuộc hợp lệ, ASR/OCR/E5 đều chạy được trên mẫu |
| Mã nguồn | Đã có pipeline, TF-IDF/E5 và ứng dụng Streamlit bước 7: nhập truy vấn, chọn phương pháp/nguồn, bằng chứng và trình phát |
| Kết quả xử lý | Đã có ASR/OCR/corpus cả v01–v04. Ba bài mới: ASR 294/207/208 đoạn, OCR 20/12/15 trạng thái; v03 có lượt thiếu bộ nhớ được giữ log và đã chạy lại thành công với cùng cấu hình |
| Kiểm tra chất lượng ASR | Đã nghe 5/5 clip, có bản chép đối chiếu; thời điểm phát được người dùng xác nhận khá đúng. Sau khi xem trang 10 đoạn của bước 5, người dùng tiếp tục xác nhận ASR sai khá nhiều từ; cần thử cải thiện nhận dạng trước khi chốt dữ liệu cho demo |
| Kiểm tra chất lượng OCR | Đã bổ sung Tesseract vie+eng theo vùng chữ Paddle để cải thiện dấu; kiểm tra nhỏ đạt 8/10 cụm Việt và 10/10 cụm Anh. Trang đối chiếu đã dùng bản kết hợp, vẫn còn lỗi từ/dấu nhỏ |
| Bộ đoạn tìm kiếm chung | Bốn video có 231 cửa sổ, 230 đoạn có chữ dùng chung cho tìm kiếm: v01 50, v02 68, v03 50, v04 62; một outro rỗng của v01 bị bỏ qua khi lập chỉ mục |
| Chỉ mục và đánh giá | Hai chỉ mục pilot4 cùng 230 đoạn và chính sách xếp hạng; ma trận E5 mỗi nguồn (230,384), TF-IDF ASR/OCR (230,6478)/(230,3178). Đã chốt nhãn development QDEV-pilot4-001; chưa chạy đánh giá độ liên quan bước 9 |
| Demo tìm kiếm/phát video | Demo đã chuyển sang v01–v04; 44 test qua, 6 lượt server/media/giải mã bao phủ cả bốn file video. Phát/xem/nghe trực tiếp trong trình duyệt vẫn chưa được xác nhận thay người dùng |
| Phản hồi demo 07/12 | Người dùng đã thử `multimedia` viết liền: TF-IDF lời nói rỗng, slide/kết hợp đúng, E5 ba nguồn khá đúng theo nhận xét. Đã tái hiện và xác minh từ vựng ASR không có `multimedia`; chưa có nhãn từng kết quả hoặc xác nhận nghe/phát |
| Bộ truy vấn development | Đã xuất 20 câu/20 khoảng đáp án, 10 keyword/10 paraphrase, phân bố 8/4/4/4; A/B mỗi người xác nhận 10 câu và kiểm tra chéo 10 câu. 17 khoảng both, 3 slide. Giữ nguyên cách viết 20 câu gợi ý, nhóm đã xác nhận qua biểu mẫu; không gọi là 20 câu được tự viết mới. Validator ready_for_evaluation=true |
| Lịch sử cải tiến | Nhật ký và 10 hồ sơ có bản sao/SHA-256; bổ sung phiên bản nhãn QDEV-pilot4-001, giữ seed/bản CSV trước xuất và nhãn người dùng. ASR/OCR/corpus/chỉ mục giữ nguyên; kế hoạch cải thiện ASR v01 vẫn chưa chạy |

## Phân công đề xuất

Thay A và B bằng tên hai thành viên khi bắt đầu làm.

| Công việc | Thành viên A | Thành viên B |
| --- | --- | --- |
| Chuẩn bị dữ liệu và kiểm tra PDF–video | Cùng thực hiện | Cùng thực hiện |
| Audio và ASR | Phụ trách | Kiểm tra mẫu |
| Frame, trạng thái slide và OCR | Kiểm tra mẫu | Phụ trách |
| Ghép đoạn theo timeline | Phụ trách | Kiểm tra liên kết slide |
| TF-IDF | Phụ trách | — |
| Embedding E5 | — | Phụ trách |
| Giao diện và trình phát | Phụ trách | Tích hợp phương pháp 2 |
| Chương trình đánh giá | Kiểm tra kết quả | Phụ trách |
| Gán nhãn, phân tích lỗi và báo cáo | Cùng thực hiện | Cùng thực hiện |

## 1. Chốt bài toán và chuẩn bị dữ liệu

- [x] Chốt chức năng: truy vấn → đoạn liên quan → bằng chứng → phát video.
- [x] Chốt hai phương pháp: TF-IDF + cosine và Multilingual E5 + cosine.
- [x] Có `data/pilots/videos/v01.mp4` và PDF v01; đường dẫn hiện tại là `data/pilots/pdfs/[1]Multimedia_Lecture-Tổng quan về MM_1.pdf`, đã cập nhật metadata theo tên file thực tế.
- [x] Có các cặp `v02`, `v03`, `v04` trong cùng hai thư mục.
- [x] Lưu thông tin nguồn của ba bài bổ sung trong `data/pilots/additional_sources.json`.
- [x] Tạo `data/pilots/metadata.csv` với đúng các cột `video_id,title,video_path,pdf_path,duration_seconds`.
- [x] Điền tiêu đề thực tế và đo thời lượng cả bốn MP4 bằng `ffprobe`.
- [x] Kiểm tra tất cả đường dẫn video/PDF trong metadata tồn tại.
- [x] Có các thư mục `src/`, `processed/`, `index/`, `results/`.
- [ ] Xem ít nhất đầu, giữa và cuối mỗi video để kiểm tra tiếng nói, độ rõ chữ và bố cục slide.
- [x] Đối chiếu PDF với slide thực tế trong video; người dùng đã điền `data/pilots/slide_alignment.csv`, ghi trang xuất hiện và không xuất hiện.
- [x] Kiểm tra bảng alignment đủ 131 trang của bốn PDF, đúng 5 cột, trạng thái hợp lệ; `not_in_video` để trống thời gian, các khoảng `in_video` nằm trong thời lượng MP4.
- [x] Ghi ngôn ngữ của nguồn: lời giảng tiếng Việt; slide chứa tiếng Việt và tiếng Anh, thông tin ba bài bổ sung có trong `additional_sources.json`.

Phần chuẩn bị file và đối chiếu slide đã hoàn thành. Mục nghe/xem kiểm tra chất lượng phía trên chưa được xác nhận; có thể làm cùng lượt thử ASR/OCR đầu tiên. Kiểm tra cấu trúc alignment không thay thế việc xem lại độ chính xác từng mốc thời gian. Bản CSV gốc trước khi bỏ cột ngoài schema được giữ trong `tmp/backups/`.

### Dữ liệu đang có

| Mã | Tiêu đề | Thời lượng (giây) |
| --- | --- | ---: |
| v01 | Tổng quan về Multimedia và ứng dụng - Khái niệm, phân loại và ứng dụng | 1009.255 |
| v02 | Tự học Machine Learning - 1.1. Các khái niệm cơ bản | 1352.539 |
| v03 | Tự học Machine Learning - 2.1. Tiền xử lý dữ liệu | 982.320 |
| v04 | Tự học Machine Learning - 3.1. Hồi quy tuyến tính | 1225.665 |

Lấy tên đầy đủ và đường dẫn từ [metadata.csv](data/pilots/metadata.csv). Một phần thông tin trạng thái tải video trong `additional_sources.json` được ghi trước khi có MP4; trạng thái file hiện tại phải kiểm tra trên ổ đĩa.

**Điều kiện qua bước:** file đọc được, biết đúng PDF tương ứng và chọn được vùng slide cần xử lý cho `v01`.

## 2. Chuẩn bị môi trường dự án

- [x] Kiểm tra máy có Python, FFmpeg và ffprobe.
- [x] Tạo môi trường riêng bằng `python -m venv .venv`.
- [x] Cài và kiểm tra import: `faster-whisper`, `scikit-learn`, `sentence-transformers`, `streamlit`, `cv2`, `pillow`. Dùng `opencv-contrib-python` để phù hợp phụ thuộc PaddleOCR.
- [x] Cài và kiểm tra PaddlePaddle CPU cùng PaddleOCR theo tài liệu phiên bản sử dụng.
- [x] Tải và chạy thử mô hình Whisper `small` và `intfloat/multilingual-e5-small`; đã kiểm tra SHA-256 trọng số.
- [x] Chạy OCR thành công trên một ảnh slide.
- [x] Ghi cấu hình máy, thiết bị chạy và thời gian xử lý mẫu; chốt CPU 4 luồng cho bản pilot hiện tại. GPU chưa kiểm tra.
- [x] Lưu toàn bộ phiên bản thư viện đã cài vào `requirements-pilot.txt`; `pip check` không báo phụ thuộc hỏng.

Lệnh khởi tạo, chạy tại thư mục gốc dự án:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install --no-cache-dir torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements-pilot.in
.\.venv\Scripts\python.exe src/download_models.py
.\.venv\Scripts\python.exe src/check_environment.py
```

Tài liệu cài OCR: <https://www.paddleocr.ai/main/en/quick_start.html>.

Cấu hình máy hiện tại ở `config/environment.local.json`. Các mô hình lưu tại `D:/CodexModels/CS232-lecture-search` vì ổ C còn ít dung lượng. Bản môi trường đầu tiên dùng CPU, 4 luồng; GPU chưa được kiểm tra cho pipeline. Kết quả kiểm tra được lưu trong `results/environment_check/`.

Hướng dẫn sử dụng, cài lại và xử lý thứ tự import Torch/Paddle trên Windows: [HUONG_DAN_MOI_TRUONG.md](HUONG_DAN_MOI_TRUONG.md).

Lượt kiểm tra cuối: `results/environment_check/summary.json` có `status: passed`; cả `base`, `asr`, `ocr`, `embedding` đều `passed`. Python 3.11; Torch 2.7.1+cpu, Faster-Whisper 1.2.1, PaddlePaddle 3.2.0, PaddleOCR 3.8.0, Sentence-Transformers 5.1.2. `pip check` không báo phụ thuộc hỏng.

| Thử nghiệm | Kết quả | Thời gian suy luận, chưa gồm nạp mô hình |
| --- | --- | ---: |
| ASR 15 giây lời nói của v01 tại 60–75 giây | Có transcript và timestamp câu/từ trên timeline gốc | 7.903 giây |
| OCR frame v01 tại giây 240 | 40 dòng chữ, có confidence và ảnh đối chiếu | 10.749 giây |
| E5 trên 3 câu tiếng Việt | Vector `(3, 384)`, câu liên quan xếp trước trong ví dụ thử | 0.138 giây |

Các số này là một lượt kiểm tra nhỏ trên máy hiện tại, chưa phải benchmark. Mẫu ASR/OCR còn lỗi thuật ngữ và dấu tiếng Việt; bước 3–4 cần kiểm tra chất lượng nội dung trước khi lập chỉ mục.

**Điều kiện qua bước:** ASR, OCR và E5 đều chạy được trên mẫu nhỏ. Ghi nhận phiên bản; cài môi trường riêng không tự kế thừa các thư viện trong Python toàn cục.

## 3. Audio và ASR trên v01 — A phụ trách

- [x] Trích hai phút audio đầu để kiểm tra cấu hình: `processed/audio/v01_test.wav`, mono 16 kHz PCM 16-bit.
- [x] Viết `src/transcribe.py`; đầu ra UTF-8 có `video_id`, `start`, `end`, `text` và timestamp từ.
- [x] Thử Whisper `small`, `language="vi"`, `vad_filter=True`, `word_timestamps=True`, CPU `int8`: mẫu hai phút có 17 câu/đoạn ASR, 316 từ, suy luận 38.905 giây.
- [x] Trích và nhận dạng toàn bộ `v01`: WAV mono 16 kHz, thời lượng khoảng 1009.255 giây; suy luận 438.681 giây trên CPU.
- [x] Lưu transcript gốc vào `processed/transcripts/v01.json` (385 đoạn, 3024 mục từ theo Whisper); có TXT và SRT để đọc/đối chiếu, chưa tạo bản chuẩn hóa.
- [x] Phát lại 5 vị trí ở đầu, giữa và cuối: người kiểm tra A đã điền bản chép đối chiếu, cả 5 clip `has_errors`; người dùng xác nhận thời điểm phát khá đúng và chỉ sai một số chữ ASR. `timestamp_ok=yes` theo xác nhận này, chưa đo độ lệch chính xác.
- [x] Tạo bảng `results/asr/v01_suspected_errors.csv` với 8 nhóm nghi vấn lỗi thuật ngữ/nhận dạng, có mốc và gợi ý theo ngữ cảnh. Trạng thái `needs_listening`, chưa xác nhận bằng nghe.
- [x] Kiểm tra toàn bộ cấu trúc/timeline câu và từ; kiểm tra SRT khớp JSON và mẫu cắt giây 60–75 đã cộng đúng offset.
- [x] Tạo trang nghe `results/asr/v01_review.html`, 5 clip WAV và `v01_review.csv`; đã kiểm tra chức năng xuất CSV có dấu, dấu ngoặc kép và xuống dòng.

**Trạng thái bước 3: hoàn thành cho pilot.** Đã có transcript toàn bài và nghe đối chiếu 5/5 mốc; lỗi chữ được ghi lại trong `verified_text` của `results/asr/v01_review.csv`. Không đồng nghĩa transcript toàn bài đã chính xác hoặc mọi lỗi đã được sửa. Bản ASR gốc được giữ nguyên. Báo cáo đã cập nhật `listening_review_status=complete` và `timestamp_review_status=passed`; trang HTML đã nạp lại nội dung người kiểm tra điền.

CSV người dùng tải về ban đầu có `timestamp_ok=no` ở cả 5 dòng. Sau khi người dùng làm rõ ngày 03/12/2026 rằng thời điểm phát khá đúng và lỗi nằm ở chữ ASR, đã đổi riêng cột này sang `yes` và bổ sung ghi chú nguồn xác nhận; giữ nguyên bản chép, trạng thái `has_errors` và người kiểm tra. Bản CSV trước thay đổi được lưu ở `tmp/backups/v01_review_user_20261203.csv`.

Các mốc clip (giây): 15–35; 252.314–272.314; 504.628–524.628; 756.941–776.941; 979.255–999.255. Báo cáo `results/asr/v01_validation.json` liệt kê 408 mục từ có xác suất dưới 0.5 và khoảng trống transcript ở đầu/cuối; đây là gợi ý kiểm tra, không phải số từ sai hay xác nhận mất câu. `v01_output_checks.json` ghi kết quả kiểm tra đầu ra. Chưa đo WER; bản chép tham chiếu hiện chỉ có 5 clip, chưa có cho toàn bài.

Trích mẫu hai phút đầu:

```powershell
ffmpeg -i "data/pilots/videos/v01.mp4" -t 120 -vn -ac 1 -ar 16000 "processed/audio/v01_test.wav"
```

Trích toàn bộ audio:

```powershell
ffmpeg -i "data/pilots/videos/v01.mp4" -vn -ac 1 -ar 16000 "processed/audio/v01.wav"
```

**Điều kiện qua bước:** có transcript toàn bài và timestamp dẫn tới lời nói tương ứng. Mọi thời gian phải nằm trên timeline video gốc; nếu dùng đoạn cắt giữa bài, lưu và cộng offset.

## 4. Frame và OCR trên v01 — B phụ trách

- [x] Lấy 10 frame mẫu tại giây 30, 50, 100, 175, 220, 260, 390, 510, 750, 940; có timestamp thực tế và bảng ảnh mẫu.
- [x] Thử OCR cùng 10 ảnh nguyên khung/crop (20 lần); chọn **nguyên khung** để giữ nguyên tiêu đề và nhãn sát mép hình minh họa. Crop không khắc phục lỗi mất dấu tiếng Việt.
- [x] Viết `src/extract_frames.py`, trích 1.010 ảnh 1920 × 1080 ở khoảng 1 frame/giây; lưu PTS, time_base và đường dẫn trong `processed/frames/v01/manifest.json`.
- [x] Viết `src/detect_slides.py`, gom frame liên tiếp thành 22 trạng thái và chọn ảnh đại diện rõ; lưu `processed/frames/v01/slide_states.json`.
- [x] Viết `src/run_ocr.py`, nhận dạng chữ, lưu confidence/polygon, ảnh nguồn và checkpoint từng trạng thái; có cơ chế chạy tiếp đã kiểm tra.
- [x] Lưu `processed/ocr/v01.json`: 22 khoảng có `video_id`, `start`, `end`, `text`, `image_path`; 17 trạng thái slide và 5 `non_lecture` được phân loại sau kiểm tra ảnh.
- [x] Giữ riêng lần xuất hiện theo trình tự, không gộp hai trạng thái cách nhau; thử A → B → A bằng ảnh thực đã qua. Video v01 không có lần quay lại slide cũ được xác nhận qua lượt kiểm tra này.
- [x] Đối chiếu chi tiết ảnh/chữ ở 6 trạng thái và xem 5 cặp trước/sau chuyển slide: 70/72, 144/146, 486/488, 779/781, 890/892 giây.
- [x] Ghi 7 lỗi/giới hạn quan sát được vào `results/ocr/v01/ocr_errors.csv`; có ghi chú về dấu tiếng Việt, chữ nhỏ, hai bố cục cùng nội dung và mốc thời gian xấp xỉ.
- [x] Sau phản hồi về dấu tiếng Việt, thử Tesseract vie+eng và cách kết hợp theo dòng trên cùng 10 ảnh. Bản kết hợp giữ đúng 8/10 cụm Việt (Paddle cũ 1/10), 10/10 cụm Anh (Paddle cũ 10/10); đây là kiểm tra development nhỏ, chưa phải độ chính xác toàn slide.
- [x] Cập nhật OCR mặc định thành `paddle_tesseract_hybrid`, nhận dạng lại từ vùng ảnh cho đủ 22 trạng thái; giữ cả ứng viên gốc và nguồn lựa chọn. 104 dòng dùng Tesseract, 327 dòng giữ Paddle. Bản Paddle ban đầu lưu ở `processed/ocr/v01_paddle.json`.

**Trạng thái bước 4: hoàn thành cho pilot v01.** Kiểm tra cấu trúc/timeline/ảnh/polygon đã qua, bản ghi kiểm tra bằng mắt ở `results/ocr/v01/visual_review.json`. Xem [trang đối chiếu ảnh và OCR](results/ocr/v01/review.html), [so sánh nguyên khung/crop](results/ocr/v01/sample_comparison.html) và [HUONG_DAN_OCR.md](HUONG_DAN_OCR.md). Dùng `src/review_ocr.py --video-id v01` qua Python `.venv` để dựng lại trang xem mà không cần nhận dạng lại.

Kết quả OCR hiện có 431 dòng, 320 dòng qua bộ lọc (tính cả phần ngoài bài giảng); confidence không phải độ chính xác. Nguyên nhân mất dấu của baseline là từ điển Latin thiếu 90 ký tự tiếng Việt trong dải U+1EA0–U+1EF9, đã kiểm tra tại `dictionary_audit.json`. Đã bổ sung Tesseract nhận dạng từ ảnh, không sửa dấu bằng tay hoặc lấy chữ PDF. Còn lỗi từ/dấu và nhãn nhỏ, ghi tại `refinement_errors.json`; chưa đo CER/WER. So sánh các engine ở `results/ocr/v01/engine_comparison/review.html`.

22 trạng thái hình ảnh không tương đương 22 trang PDF. Hai trạng thái 33–50 và 50–71 giây chứa cùng trang Nội dung với bố cục/khung giảng viên khác nhau; cần khử chữ lặp khi ghép đoạn. Năm trạng thái ngoài bài giảng cần được bỏ qua khi lập chỉ mục OCR. Mốc chuyển slide là ước lượng từ mẫu 1 Hz và độ ổn định, chưa đạt độ chính xác từng frame.

Thời gian lượt đầu: trích frame 99.131 giây; thử nguyên khung/crop 188.291 giây tổng; OCR toàn bộ trạng thái 176.494 giây suy luận, 188.087 giây tổng. Lượt kiểm tra chạy tiếp đã dùng lại đủ 22 checkpoint, không nạp mô hình và giữ nguyên nội dung OCR/timestamp; xem `first_run_timing.json`, `resume_check.json` và `validation.json` trong `results/ocr/v01/`.

Phần Tesseract bổ sung ghi nhận 22.895 giây suy luận; tổng suy luận hai bước là 199.389 giây. Bộ ngôn ngữ `vie`/`eng` được cố định revision và xác minh mã tải, lưu ở cache D. Phiên bản `tesserocr==2.13.0` đã được thêm vào requirements. Ảnh nguồn, polygon, ID và các khoảng thời gian không thay đổi sau cải thiện chữ.

**Điều kiện qua bước:** mở được ảnh nguồn và xác minh chữ OCR thuộc đúng khoảng thời gian. PDF dùng để đối chiếu; bước OCR chính lấy chữ từ video. Số trang PDF không phải timestamp.

## 5. Tạo bộ đoạn tìm kiếm chung — A và B

- [x] Chốt schema ASR/OCR/đoạn tìm kiếm, nguồn SHA-256 và bằng chứng tới câu/từ, dòng OCR, ảnh và khoảng thời gian.
- [x] Viết `src/build_segments.py`, đọc metadata, transcript, OCR và manifest frame; kiểm tra nguồn video và thời lượng trước khi ghép.
- [x] Dùng cấu hình pilot ở `config/segments_pilot.json`: đoạn 30 giây, bước dịch 20 giây; tạo 51 đoạn, đoạn cuối kết thúc đúng thời lượng video 1009.255329 giây.
- [x] Chọn ASR theo giao timestamp từng từ, xử lý cả 3 từ có độ dài bằng 0; chỉ chọn OCR `content_type=slide`, giữ liên kết bằng chứng gốc.
- [x] Chuẩn hóa Unicode NFC và khoảng trắng, khử lặp dòng OCR theo khóa casefold trong từng đoạn, giữ dấu; 87 lần xuất hiện dòng lặp được bỏ khỏi chữ ghép nhưng vẫn có nguồn.
- [x] Lưu `processed/segments/v01.json` với đầy đủ trường yêu cầu, `search_text`, nguồn/bằng chứng và ảnh thực tế nằm trong đoạn.
- [x] Viết `src/review_segments.py`, kiểm tra độc lập toàn bộ 51 đoạn và tạo trang đối chiếu 10 mẫu; ID duy nhất, thời gian hợp lệ, phủ đủ 3.024 mục từ ASR và 17 trạng thái slide. Người dùng đã xem trang 10 mẫu, xác nhận ASR vẫn sai khá nhiều từ và OCR khá ổn; phản hồi tổng thể được lưu riêng, chưa gán nhãn từng đoạn hay đo lại timestamp.
- [x] Chốt hàm đọc chung `src/segment_data.py` cho cả TF-IDF và E5, hỗ trợ `asr`, `ocr`, `both`, bỏ tài liệu rỗng và kiểm tra nguồn/checksum. Việc chạy thật hai phương pháp thuộc bước 6.
- [x] Khi kiểm tra ảnh mẫu, phát hiện mốc kết thúc OCR slide Spotify bị trễ; lưu hiệu chỉnh sử dụng 891–997 giây trong `config/ocr_timeline_v01.json`, kèm SHA-256 nguồn và ảnh 996/997 giây. Giữ mốc và chữ OCR gốc để truy vết.
- [x] Chạy 8 kiểm thử hành vi: mốc biên, từ không có độ dài, đoạn cuối, thiếu nguồn, Unicode/dấu, khử lặp, ảnh trong đoạn và hiệu chỉnh outro; đều qua.

**Trạng thái bước 5: hoàn thành cho pilot v01.** Corpus có 50 đoạn chứa cả ASR/OCR và 1 đoạn outro rỗng ở 1000–1009.255329 giây. Đoạn rỗng được giữ để đối chiếu timeline nhưng không đưa vào chỉ mục; cả ba chế độ hiện trả 50 tài liệu. Chưa lập chỉ mục, đo độ liên quan hoặc đánh giá lại độ chính xác ASR/OCR.

**Phản hồi người dùng sau khi xem 10 mẫu:** ASR còn khá nhiều lỗi ở các từ, giống phản hồi bước 3; OCR khá ổn. Ghi nhận tại `results/segments/v01/user_review.json`, trạng thái `completed_with_errors`. Bước ghép đoạn đã đạt kiểm tra cấu trúc; chất lượng nhận dạng ASR cần cải thiện riêng. Không yêu cầu chép tay toàn bộ video hoặc sửa OCR trong lượt này.

- [ ] Thử thêm ngữ cảnh thuật ngữ cho ASR trên cùng 5 clip đã có bản chép tham chiếu; so sánh với cấu hình không gợi ý trên cùng audio, chỉ dùng bản chép để đánh giá. **Đã chạy ASR-v01-001: gợi ý từ OCR làm WER tệ hơn (21,0% → 26,1%), không chọn.**
- [x] Thử mô hình lớn hơn (ASR-v01-002): Whisper medium WER 14,5% so với small 21,0% trên cùng 10 clip, chậm hơn 2,8 lần.
- [ ] Khi chọn được bản ASR cải thiện, giữ baseline riêng, nhận dạng lại toàn v01, ghép lại corpus và kiểm tra mẫu; cả TF-IDF/E5 phải dùng chung phiên bản mới.

Mở [trang đối chiếu 10 đoạn](results/segments/v01/review.html), xem [báo cáo kiểm tra](results/segments/v01/validation.json) và [HUONG_DAN_GHEP_DOAN.md](HUONG_DAN_GHEP_DOAN.md) để đọc schema, quy tắc, lệnh chạy lại và giao diện đọc chung.

Hiệu chỉnh cuối bài là kiểm tra development bằng ảnh 1 Hz: slide Spotify còn ở giây 996, giây 997 chuyển cảnh và sau đó là logo. Bộ gom trạng thái gốc chờ khung hình ổn định nên giữ mốc đến 1002; corpus lưu riêng `source_start/source_end` và `effective_start/effective_end`, không thay chữ hoặc timestamp trong OCR gốc. Xem `results/segments/v01/end_boundary_contact.jpg`. Các mốc chuyển slide khác vẫn mang độ xấp xỉ từ bước 4.

**Điều kiện qua bước:** mỗi kết quả có thể truy ngược tới video, lời nói và ảnh slide. Đoạn thiếu một nguồn vẫn giữ được nguồn còn lại.

## 6. Hai phương pháp tìm kiếm

### 6.1. TF-IDF + cosine — A phụ trách

- [x] Viết `src/tfidf_retriever.py`, tạo chỉ mục lời nói và chữ slide riêng từ cùng 50 đoạn qua hàm đọc chung bước 5.
- [x] Truy vấn/dữ liệu cùng chuẩn hóa NFC và khoảng trắng, token regex giữ dấu, chữ thường, unigram + bigram; cấu hình ở `config/tfidf_pilot.json`. Chưa dùng bộ tách từ tiếng Việt chuyên biệt.
- [x] Fit vectorizer riêng cho ASR/OCR một lần, query chỉ `transform`; kiểm tra nạp lại và tìm kiếm không fit lại.
- [x] Hỗ trợ `speech`, `slide`, `both`; kết hợp ASR 0.5 và OCR 0.5, nguồn rỗng/không có từ trùng đóng góp 0, không tự chia lại trọng số.
- [x] Lưu chỉ mục, ma trận, ánh xạ ID, cấu hình, phiên bản và hash ở `index/tfidf/TFIDF-v01-001/`; từ chối ghi đè bản cũ hoặc dùng chỉ mục không còn khớp corpus/mã xử lý.
- [x] Chạy 12 truy vấn smoke (6 từ khóa, 6 diễn đạt lại) × 3 chế độ, lưu tại `results/tfidf/TFIDF-v01-001/`; chưa có nhãn đáp án. 33/36 lượt có phản hồi không rỗng, không phải tỷ lệ đúng.
- [x] Viết `src/retrieval_common.py` lọc đoạn chồng lấn/lặp trạng thái slide, cấu hình ở `config/retrieval_pilot.json`; E5 cần dùng lại cùng quy tắc khi triển khai.
- [x] Kiểm tra 16 test đều qua; tính lại IDF/ma trận độc lập, đối chiếu 1.020 điểm, kiểm tra nạp lại/các trường bằng chứng và CLI.
- [x] Lưu baseline TF-IDF, cấu hình, đầu ra và bằng chứng bằng `src/record_experiment.py`; ghi `TFIDF-v01-001` trong nhật ký cải tiến.

**Trạng thái 6.1: hoàn thành cho pilot v01.** ASR đầu vào vẫn là bản Whisper small còn lỗi; không cải thiện ASR trong bước này. Ma trận ASR `(50,1923)`, OCR `(50,1178)`. Mở [trang kết quả TF-IDF](results/tfidf/TFIDF-v01-001/review.html) và [HUONG_DAN_TFIDF.md](HUONG_DAN_TFIDF.md) để chạy truy vấn mới. Các câu diễn đạt lại có thể xếp slide chung lên trước phần giải thích cụ thể; chưa tính Success@5/MRR hoặc được người dùng chấm độ liên quan.

### 6.2. Embedding E5 + cosine — B phụ trách

- [x] Viết `src/semantic_retriever.py` và `src/e5_backend.py`, dùng `intfloat/multilingual-e5-small` với revision/hash cố định; không fine-tune.
- [x] Dùng `query:` cho truy vấn, `passage:` cho văn bản; attention-mask mean pooling và L2, kiểm tra tối đa 512 token gồm prefix/special token; vượt giới hạn báo lỗi.
- [x] Tạo hai ma trận ASR/OCR `(50,384)` từ cùng bộ đoạn ở bước 5; tối đa 130/322 token, không cắt văn bản.
- [x] Hỗ trợ `speech`, `slide`, `both`; nguồn thiếu bằng 0, kết hợp 0.5/0.5 và dùng cùng bộ lọc trùng như TF-IDF.
- [x] Lưu vector/ID/cấu hình/hash vào `index/embeddings/E5-v01-001/`; kiểm tra nạp/tìm không mã hóa lại corpus.
- [x] Chạy cùng 12 truy vấn × 3 chế độ với TF-IDF; lưu dự đoán, bảng so sánh và trang đối chiếu, chưa chỉnh tham số theo kết quả.

**Trạng thái 6.2: hoàn thành cho pilot v01.** Mở [trang kết quả E5 và so sánh TF-IDF](results/embeddings/E5-v01-001/review.html), chạy truy vấn mới theo [HUONG_DAN_E5.md](HUONG_DAN_E5.md). 26 kiểm thử qua; kiểm tra độc lập 1.800 điểm cosine và 3 vector với SentenceTransformer. E5 có 36/36 lượt không rỗng, **không phải 36 lượt đúng**. Một số câu vẫn xếp sai chủ đề; chưa có Success@5/MRR hoặc nhãn đáp án. Một lượt truy vấn đã làm nóng ghi p50 16.700 ms, p95 21.180 ms, chưa là benchmark lặp. Hồ sơ [E5-v01-001](results/experiments/E5-v01-001/experiment.json) giữ cấu hình, chỉ mục, kết quả và giới hạn.

### 6.3. Giao diện gọi chung

TF-IDF có `TFIDFRetriever`, E5 có `SemanticRetriever`; cùng chữ ký `search(query, mode="both", top_k=5, *, deduplicate=None)`. Đã kiểm tra trực tiếp bằng [shared_api_checks.json](results/embeddings/E5-v01-001/shared_api_checks.json); 36 lượt TF-IDF giữ nguyên kết quả baseline. Ứng dụng bước 7 hiện dùng hai lớp này qua cùng adapter.

- [x] Hai phương pháp cùng cung cấp `search(query, mode="both", top_k=5)`.
- [x] Đầu ra thống nhất: `segment_id`, `video_id`, `start`, `end`, `score`, trích đoạn ASR/OCR và ảnh đại diện.
- [x] Dùng chung quy tắc loại kết quả trùng/chồng lấn để một nội dung không chiếm toàn bộ top 5.

**Điều kiện qua bước:** cả hai phương pháp trả được kết quả cùng định dạng. Điểm số chỉ phục vụ xếp hạng trong từng phương pháp, không coi cùng một giá trị điểm là mức liên quan tương đương.

## 7. Demo tìm kiếm và phát video — A phụ trách, B tích hợp

- [x] Tạo `src/app.py` bằng Streamlit, đọc đường dẫn video/tiêu đề từ metadata, adapter ở `src/demo_backend.py`.
- [x] Có ô truy vấn, chọn TF-IDF/Multilingual E5, chọn lời nói/slide/kết hợp.
- [x] Hiển thị tối đa 5 kết quả với tên bài, thời gian, ảnh; chọn từng đoạn để xem đầy đủ transcript và chữ slide ở các tab bằng chứng.
- [x] Khi chọn kết quả, truyền `start_time=max(0, start - 2)` cho `st.video`; có trạng thái chọn và tạo lại container khi nhấn phát lại. Đã kiểm tra tham số/trạng thái, hành vi frontend thực còn ở mục dưới.
- [x] Kiểm tra tự động ít nhất 5 kết quả: ID/chữ/mốc đúng baseline; máy chủ phục vụ đúng video qua hash toàn file và ảnh giải mã tại mốc phát của 6 lượt khớp video nguồn.
- [x] Cache mô hình/chỉ mục/video; kiểm tra thông báo khi truy vấn rỗng/quá dài, thiếu chỉ mục/metadata/video/ảnh hoặc nguồn không còn khớp.
- [ ] Mở trình duyệt và xem/nghe ít nhất 5 kết quả, xác nhận bố cục, hình/tiếng, tua đúng mốc, chọn đoạn khác và phát lại cùng đoạn. Công cụ browser hiện không kết nối được; chưa đánh dấu thay cho người dùng.

**Trạng thái bước 7:** đã triển khai và qua kiểm tra tự động cho v01; **còn lượt phát/xem/nghe trực tiếp trong trình duyệt**. Mở [demo cục bộ](http://127.0.0.1:8501) và làm theo [HUONG_DAN_DEMO.md](HUONG_DAN_DEMO.md), có bảng 6 câu/mốc để kiểm tra. Máy chủ đã chạy trên loopback; chỉ mục/ASR/OCR không đổi. 35 test qua; [kiểm tra máy chủ cuối](results/demo/APP-v01-001/server_checks_complete.json) có 5 lượt TF-IDF và 1 E5, HTTP Range 206 và giải mã ở 6 mốc khớp nguồn. Những kết quả này không xác nhận autoplay/giải mã trong trình duyệt hay độ liên quan retrieval. Hồ sơ [APP-v01-001](results/experiments/APP-v01-001/experiment.json) đã lưu riêng.

**Phản hồi mới 07/12:** đã xác nhận người dùng thử truy vấn `multimedia` viết liền. TF-IDF lời nói không có kết quả vì ASR ghi sai thành những dạng như `beauty media`; slide/kết hợp được OCR hỗ trợ. Người dùng nhận xét E5 khá đúng với cả ba nguồn. Đã chẩn đoán riêng ở [RET-v01-001](results/experiments/RET-v01-001/experiment.json); chưa thay dữ liệu/thuật toán theo một truy vấn và chưa coi phản hồi này là xác nhận phát/nghe đủ 5 đoạn.

Lệnh chạy tại thư mục gốc khi cần khởi động ứng dụng:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m streamlit run src/app.py --server.port 8501
```

**Điều kiện qua bước:** `v01` chạy xuyên suốt từ nhập truy vấn đến phát video. Bản pilot dùng mốc đầu đoạn; việc định vị chính xác tới câu giảng là bước cải tiến cần đánh giá riêng.

## 8. Mở rộng pilot và tạo 20 truy vấn development — A và B

- [x] Chạy pipeline cho `v02`, `v03`, `v04`; kiểm tra cấu trúc/timeline/nguồn, xem thumbnail các trạng thái và mẫu OCR; tạo trang nghe/đối chiếu 5 mốc ASR và 10 đoạn ghép mỗi bài. Chưa thay việc nghe của người dùng bằng kiểm tra tự động.
- [x] Lập chỉ mục chung cả bốn video: `TFIDF-pilot4-001`, `E5-pilot4-001`, cùng 230 đoạn; E5 tối đa 145 token ASR/486 token OCR, không cắt văn bản.
- [x] Chuyển cấu hình demo sang hai chỉ mục pilot4; giữ `config/app_pilot_v01_baseline.json` và cả hai chỉ mục v01 cũ. 44 test qua; kiểm tra server/media ở cả bốn video qua.
- [x] Mỗi thành viên xác nhận 10 truy vấn theo video gốc; đủ 10 keyword/10 paraphrase. Nhóm giữ nguyên cách viết cả 20 gợi ý ban đầu, không ghi nhận là 20 câu được tự viết mới.
- [x] Chuẩn bị 20 gợi ý phân bố `v01`: 8 câu, các bài còn lại: 4 câu/bài; phân công A/B mỗi người 10. Đây là hạt giống do trợ lý soạn, chưa phải 20 câu do nhóm tự viết/chỉnh.
- [x] Đã nhận 20 khoảng đáp án cho 20 câu từ bản nhóm lưu; đủ xác nhận video gốc và người còn lại kiểm tra chéo. Chưa có kiểm chứng độc lập rằng đã tìm hết mọi đáp án trong kho video.
- [x] Đã nhận nhãn nguồn bằng chứng: 17 both, 3 slide. Đây là tiêu chí độc lập với kiểu diễn đạt truy vấn.
- [x] Xuất `data/pilots/queries_dev.csv` đúng 7 cột `query_id,query,video_id,start_seconds,end_seconds,query_type,evidence_source` và `queries_dev_reviews.json`; thời gian/nguồn đã có. Giữ seed, manifest, bản đang làm và CSV trước xuất riêng.
- [x] Công cụ hỗ trợ nhiều dòng cùng `query_id`, kể cả nhiều video; đã kiểm tra lưu bản đang làm, giữ lịch sử, kiểm tra chéo và chặn xuất bản chốt khi thiếu điều kiện.
- [x] Xác nhận các khoảng đáp án và nguồn của toàn bộ 20 câu được ghi nhận từ nhóm; validator và kiểm tra xuất/đọc lại đều qua, 8 kiểm thử gán nhãn qua.
- [x] Lưu phiên bản nhãn [QDEV-pilot4-001](results/experiments/QDEV-pilot4-001/experiment.json) trước khi đánh giá; ghi riêng 5 khoảng đáp án dài hơn 300 giây để bước 9 phân tích ảnh hưởng của nhãn rộng.
- [ ] Kiểm tra chất lượng bổ sung: nghe/chấm riêng các mẫu ASR v02–v04, tách lỗi chữ/lỗi mốc. Xác nhận nhãn không thay báo cáo WER hoặc lượt nghe mẫu riêng này.

**Trạng thái bước 8: đã hoàn thành phần mở rộng và chốt bộ development, đủ điều kiện chuyển bước 9.** Ngày 12/12/2026 đã xuất trực tiếp từ bản nhóm lưu trên trang gán nhãn, kiểm tra `ready_for_evaluation=true`, lưu phiên bản riêng [QDEV-pilot4-001](results/experiments/QDEV-pilot4-001/experiment.json). [Tóm tắt bàn giao](results/query_annotation/QDEV-pilot4-001/README.md) nêu dữ liệu và giới hạn. Đây là xác nhận cấu trúc và lời duyệt của nhóm, không tự chứng minh mọi đáp án đúng. Năm khoảng dài hơn 300 giây được giữ nguyên để chốt cách chấm công bằng ở bước 9. Nghe/chấm ASR bổ sung và kiểm tra trình phát bước 7 vẫn để riêng. Hồ sơ PILOT4-001 và các baseline cũ không bị sửa.

**Điều kiện qua bước:** 20 câu có đáp án đã được xem lại; toàn bộ là dữ liệu development vì được dùng để chỉnh hệ thống. Nhãn đáp án độc lập với ranh giới đoạn 30 giây.

## 9. Chạy đánh giá pilot và phân tích lỗi

- [x] Viết `src/evaluate.py`, chạy hai phương pháp × ba chế độ nguồn dữ liệu trên cùng bộ câu hỏi (Claude, 16/12/2026). 11 kiểm thử với bộ tìm kiếm giả đều qua.
- [x] Chốt quy tắc kết quả đúng **trước khi chạy**: cùng video, phần giao ≥ 50% khoảng ngắn hơn; lưu ở `config/eval_pilot.json`, giải thích ở [HUONG_DAN_DANH_GIA.md](HUONG_DAN_DANH_GIA.md). Thêm hai quy tắc kiểm tra độ nhạy.
- [x] Chạy `src/evaluate.py --eval-id EVAL-pilot4-001` trên gói release v1.0-pilot; dự đoán, thứ hạng, mốc phát, thời gian ở `results/evaluation/EVAL-pilot4-001/`.
- [x] Code tính Success@1, Success@5, MRR@10 (lấy top 10), khoảng tin cậy bootstrap và so sánh cặp E5 − TF-IDF.
- [x] Code ghi riêng độ đúng mốc phát và độ lệch; nhóm "đáp án ngắn" tách ảnh hưởng của 5 khoảng dài; chỉ tính kết quả đúng đầu tiên nên đoạn trùng không được tính nhiều lần.
- [x] Code đo thời gian truy vấn sau khi nạp (làm nóng 1 câu, 3 lần đo/câu); ghi riêng thời gian nạp chỉ mục và mô hình.
- [x] Bảng sáu cấu hình `pilot_metrics.csv` và `BAO_CAO_DANH_GIA.md`. Kết hợp tốt nhất: TF-IDF Success@5 0,95, E5 MRR@10 0,84; khác biệt E5 − TF-IDF chưa có ý nghĩa thống kê.
- [ ] `pilot_errors.csv` có gợi ý loại lỗi tự động; nhóm điền loại lỗi cuối cùng (ASR, OCR, chia đoạn, xếp hạng, phát video).
- [x] Bản nháp phân tích lỗi và ví dụ thành công/thất bại (19 lượt trượt) trong báo cáo của Claude; nhóm cần xác nhận loại lỗi trong `pilot_errors.csv`.
- [x] Đo WER/CER của ASR gốc trên 10 clip đã nghe (v01, v02): **WER 13,4%, CER 9,5%** (v01 12,0%, v02 14,7%). Lưu ở `results/asr/ASR-baseline-wer.json`, script `src/asr_wer.py`. v03, v04 chưa có bản nghe nên chưa tính.

**Điều kiện hoàn thành pilot:** đủ bốn video, hai phương pháp, ba chế độ, giao diện phát được và có bảng đánh giá cùng phân tích lỗi. Chưa dùng kết quả development để kết luận chất lượng cuối cùng.

## 10. Sau pilot: dữ liệu chính và báo cáo

- [ ] Kiểm kê kho dữ liệu lớn đã nêu; chỉ ghi sẵn sàng khi cặp PDF–video thực sự có và đọc được.
- [x] Đã chọn v05–v08 từ [danh sách nguồn](data/expansion/candidates.json) và tải đủ 4 cặp video và PDF bổ sung.
- [x] Đã mở rộng lên 8 video. Việc xử lý cả kho 48 video sẽ được cân nhắc sau khi đánh giá.
- [ ] Mở rộng bộ truy vấn có đáp án; mục tiêu tham khảo 80–100 câu cho 6–8 video, hoặc 120–150 câu nếu đánh giá cả kho 48 video.
- [ ] Tách development/test theo nhóm nội dung và họ câu hỏi; các câu diễn đạt lại cùng ý nằm cùng tập. Giữ 20 câu pilot ở development.
- [ ] Chọn tham số bằng development, chốt cấu hình trước khi chạy test cuối.
- [ ] Thử cải tiến ranh giới câu và mốc phát nếu pilot còn quá thô; đánh giá riêng tác động của bước định vị thời gian.
- [ ] Báo cáo kết quả hai phương pháp × ba nguồn trên cùng tập test, kèm thời gian xử lý và giới hạn dữ liệu.
- [ ] Viết cơ sở lý thuyết, phương pháp, thiết kế dữ liệu, thực nghiệm và phân tích lỗi.
- [ ] Hoàn thiện hướng dẫn chạy lại, phiên bản thư viện, slide bảo vệ và video demo.

## Mốc làm việc tham khảo cho pilot

| Mốc | Sản phẩm cần có |
| --- | --- |
| 1 | Kiểm tra dữ liệu, tạo môi trường, thống nhất schema |
| 2 | ASR và OCR mẫu, sau đó toàn bộ `v01` |
| 3 | Bộ đoạn chung, TF-IDF và E5 trả kết quả |
| 4 | Một video chạy xuyên suốt trên giao diện |
| 5 | Bổ sung ba video, 20 truy vấn có nhãn được kiểm tra |
| 6 | Bảng sáu cấu hình, phân tích lỗi và lưu môi trường tái lập |

Nhóm đã duyệt chung 48 câu. Trước lượt đánh giá chính thức, lưu ý hai mốc lồng nhau ở test06 và khoảng rộng ở test30. Chạy từ kho Small theo bước 3 của [hướng dẫn](VIEC_CON_LAI.md), dùng cùng cặp nhãn đã chốt cho cả Small và Medium. Đã đo WER. Xem [tiến độ hiện tại](PROJECT_PROGRESS.md).
