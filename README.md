# Tìm kiếm nội dung trong video bài giảng

Đồ án CS232 – Tính toán đa phương tiện. Người học nhập câu hỏi, chọn nguồn tìm kiếm và bấm vào kết quả để phát video gần đoạn giảng liên quan. Demo Streamlit hiển thị tối đa 5 đoạn kèm lời giảng, chữ trên slide và ảnh đại diện.

**Bản thử nghiệm hiện có 4 bài giảng, 230 đoạn có thể tìm kiếm và 20 câu đã gán nhãn.** Nhóm đã chốt bộ development ở bước 8. Bước 9 sẽ đo Success@5, MRR@10, thời gian truy vấn và độ chính xác của mốc phát. Xem [tiến độ](TIEN_DO_DO_AN.md) và [nhật ký cải tiến](NHAT_KY_CAI_TIEN.md).

## Chạy trên máy mới

**[Tải CS232-pilot4-data.zip (1,25 GB)](https://github.com/nbazo06/CS232-Multimedia-Video-Retrieval/releases/download/v1.0-pilot/CS232-pilot4-data.zip)** từ [GitHub Releases](https://github.com/nbazo06/CS232-Multimedia-Video-Retrieval/releases/tag/v1.0-pilot). Hai gói “Source code” do GitHub tạo chỉ chứa mã nguồn và các tệp Git theo dõi.

Giải nén vào thư mục gốc của bản clone mới, cùng cấp với README này. Gói đã có 4 video, 4 PDF, toàn bộ `processed/` và hai chỉ mục pilot4. Nếu đã có dữ liệu riêng, hãy giải nén vào thư mục khác trước để tránh ghi đè. Có thể kiểm tra gói tải về bằng PowerShell nếu trình duyệt lưu vào Downloads.

```powershell
$archive = Join-Path $env:USERPROFILE 'Downloads\CS232-pilot4-data.zip'
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne 'a4e3f70765f370879dc66c98c2111d884d114cc947d8cbc21646172b62d5cf22') {
    throw 'File ZIP không khớp. Hãy tải lại trước khi giải nén.'
}
Expand-Archive -LiteralPath $archive -DestinationPath .
```

Sau khi giải nén, cài môi trường và tải mô hình ở mục 1. Bỏ qua mục 2. Nếu mô hình E5 ở đúng `D:/CodexModels/CS232-lecture-search/e5-small`, có thể sang thẳng mục 4. Nếu đường dẫn khác, tạo riêng chỉ mục E5 theo mục 3.

### 1. Chuẩn bị dữ liệu và môi trường

Mở PowerShell tại thư mục chứa README này. Dự án đã chạy trên Windows với Python 3.11, CPU và FFmpeg. Đảm bảo `ffmpeg` và `ffprobe` có trong PATH.

- Kiểm tra bốn video gốc `v01.mp4` đến `v04.mp4` trong `data/pilots/videos/`.
- Kiểm tra bốn PDF trong `data/pilots/pdfs/`. Dùng đúng tên trong [metadata.csv](data/pilots/metadata.csv), kể cả tên dài của PDF v01. Bước ghép đoạn kiểm tra cả đường dẫn PDF.
- Dùng cùng bản video với nhóm để các mốc đã gán nhãn còn khớp. [Thông tin nguồn](data/pilots/additional_sources.json) ghi nguồn tham khảo của v02–v04.

```powershell
py -3.11 -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install --upgrade pip
& $python -m pip install -r requirements-pilot.txt
& $python -m pip check
ffmpeg -version
ffprobe -version
if (!(Test-Path config/environment.local.json)) {
    Copy-Item config/environment.example.json config/environment.local.json
}
```

Mở `config/environment.local.json` và đặt `model_cache_root` thành đường dẫn tuyệt đối có quyền ghi và đủ dung lượng. Có thể dùng dấu `/` như trong [cấu hình mẫu](config/environment.example.json). Khi mở PowerShell mới, gán lại biến `$python` như trên.

```powershell
& $python -X utf8 src/download_models.py
& $python -X utf8 src/download_tesseract_models.py
& $python -X utf8 src/check_environment.py
```

Lần đầu cần mạng để tải mô hình. Kiểm tra môi trường dùng mẫu từ v01. Nếu có lỗi, xem [hướng dẫn môi trường](HUONG_DAN_MOI_TRUONG.md) trước khi xử lý cả bốn video.

### 2. Chuẩn bị các đoạn video

**Cách nhanh khi bàn giao** là nhận nguyên thư mục `processed/` của cùng phiên bản từ nhóm, giữ nguyên cấu trúc rồi sang mục 3. Các đoạn đã ghép có lưu mã kiểm tra tệp nguồn. Nếu có lỗi lệch phiên bản, kiểm tra bản dữ liệu và cách Git chuyển đổi xuống dòng trong `metadata.csv` trước khi tạo lại các đoạn.

**Để tạo từ video gốc**, chạy tuần tự trong bản dự án chưa có đầu ra. Cách này tốn thời gian hơn. Chạy từng tác vụ giúp giảm nguy cơ thiếu RAM.

Riêng v01 có [hiệu chỉnh mốc cuối slide Spotify](config/ocr_timeline_v01.json) gắn với mã SHA-256 của bản OCR cũ. Khi tạo lại OCR trong bản sao mới, hãy tạm đổi tên tệp này trước vòng lặp để chạy với mốc tự động. Giữ nguyên tệp khi nhận bộ `processed/` đã chốt. Mốc tự động có thể khác bản đã hiệu chỉnh ở cuối bài. Xem [quy tắc hiệu chỉnh](HUONG_DAN_GHEP_DOAN.md) trước khi so sánh kết quả. Không cập nhật mã SHA-256 khi chưa đối chiếu lại slide.

```powershell
Rename-Item -LiteralPath config/ocr_timeline_v01.json -NewName ocr_timeline_v01.json.baseline
```

```powershell
foreach ($videoId in 'v01','v02','v03','v04') {
    foreach ($stage in 'transcribe','extract_frames','detect_slides','run_ocr','build_segments') {
        & $python -X utf8 "src/$stage.py" --video-id $videoId
        if ($LASTEXITCODE -ne 0) { throw "Lỗi ở $stage của $videoId" }
    }
}
```

Nếu đã tạm đổi tên cấu hình v01, sau khi ghép đoạn hãy khôi phục tên gốc trước khi commit. Bộ đoạn vừa tạo vẫn dùng mốc tự động. Nếu chạy lại bước ghép trên OCR mới, cần xử lý hiệu chỉnh v01 như trên.

```powershell
Rename-Item -LiteralPath config/ocr_timeline_v01.json.baseline -NewName ocr_timeline_v01.json
```

### 3. Lập hai chỉ mục trên máy hiện tại

**Nếu đã giải nén gói pilot và đường dẫn mô hình E5 khác máy gốc**, giữ chỉ mục TF-IDF và chạy riêng lệnh sau. Sau đó đổi giá trị `indexes.e5` trong `config/app_pilot.json` thành `index/embeddings/E5-pilot4-local` trên máy của bạn rồi sang mục 4.

```powershell
& $python -X utf8 src/semantic_retriever.py build --video-ids v01 v02 v03 v04 --index-dir index/embeddings/E5-pilot4-local
```

Chạy khi chưa có hai thư mục chỉ mục bên dưới. E5 lưu đường dẫn mô hình trên máy tạo chỉ mục. Khi chuyển máy, nên tạo lại chỉ mục từ cùng bộ đoạn. Nếu đã có bản cũ cần giữ, chọn tên phiên bản mới và cập nhật cả hai đường dẫn trong [app_pilot.json](config/app_pilot.json).

```powershell
& $python -X utf8 src/tfidf_retriever.py build --video-ids v01 v02 v03 v04 --index-dir index/tfidf/TFIDF-pilot4-001
& $python -X utf8 src/semantic_retriever.py build --video-ids v01 v02 v03 v04 --index-dir index/embeddings/E5-pilot4-001
```

### 4. Mở demo

```powershell
.\.venv\Scripts\python.exe -X utf8 -m streamlit run src/app.py --server.port 8501
```

Mở [trang tìm kiếm](http://127.0.0.1:8501), kiểm tra dòng thông tin có 4 bài và 230 đoạn, thử `Spotify` với nguồn kết hợp rồi bấm **Phát đoạn**. Trình phát bắt đầu sớm hơn đầu đoạn 2 giây để có ngữ cảnh. Mốc phát hiện tại có độ chi tiết theo cửa sổ tìm kiếm.

Khi cần gán nhãn, mở PowerShell thứ hai tại thư mục dự án và chạy lệnh sau để mở [trang gán nhãn](http://127.0.0.1:8502).

```powershell
.\.venv\Scripts\python.exe -X utf8 -m streamlit run src/label_app.py --server.port 8502
```

Giữ cửa sổ PowerShell tương ứng mở khi dùng từng trang. Nhấn `Ctrl+C` để dừng. Nếu gặp `ERR_CONNECTION_REFUSED`, kiểm tra tiến trình ở đúng cổng. Xem thêm [hướng dẫn demo](HUONG_DAN_DEMO.md) và [hướng dẫn gán nhãn](HUONG_DAN_BUOC_8.md).

## Hệ thống hoạt động thế nào?

```mermaid
flowchart TD
    V[Video bài giảng] --> A[Âm thanh → Whisper Small]
    V --> B[Khung hình → phát hiện đổi slide → PaddleOCR và Tesseract]
    A --> C[Ghép lời nói và chữ slide theo thời gian]
    B --> C
    C --> T[Chỉ mục TF-IDF]
    C --> E[Chỉ mục Multilingual E5]
    T --> R[Tính cosine theo phương pháp đã chọn]
    E --> R
    Q[Câu truy vấn] --> R
    R --> F[Chọn nguồn hoặc kết hợp điểm → xếp hạng và lọc trùng]
    F --> P[Hiển thị tối đa 5 đoạn và phát video]
```

Hệ thống lấy một khung hình mỗi giây để phát hiện thay đổi slide. OCR đọc chữ từ hình video, còn PDF phục vụ đối chiếu. Mỗi đoạn dài tối đa 30 giây, dịch 20 giây nên hai đoạn liên tiếp chồng nhau 10 giây.

| Thành viên | Phần việc | Tài liệu |
| --- | --- | --- |
| A | Trích lời giảng, tìm theo từ vựng và tích hợp demo | [ASR](HUONG_DAN_ASR.md), [TF-IDF](HUONG_DAN_TFIDF.md) |
| B | Xử lý ảnh, đọc chữ slide và tìm theo ngữ nghĩa | [OCR](HUONG_DAN_OCR.md), [Multilingual E5](HUONG_DAN_E5.md) |
| Cả hai | Đồng bộ nguồn, kiểm tra nhãn và đánh giá | [Ghép đoạn](HUONG_DAN_GHEP_DOAN.md), [bàn giao nhãn](results/query_annotation/QDEV-pilot4-001/README.md) |

Mỗi phương pháp hỗ trợ tìm theo lời nói, chữ slide hoặc cả hai. Ở chế độ kết hợp, mỗi nguồn đóng góp 50% điểm cosine theo [cấu hình xếp hạng](config/retrieval_pilot.json). Một số ví dụ CLI trong tài liệu từng bước dùng chỉ mục v01 ban đầu. Demo hiện dùng hai chỉ mục bốn bài ở mục 3.

## Kiểm tra dữ liệu và làm việc chung

Có thể kiểm tra [20 câu development](data/pilots/queries_dev.csv) và [nhật ký duyệt](data/pilots/queries_dev_reviews.json) ngay khi có Python 3.11, kể cả khi chưa nhận video.

```powershell
py -3.11 -X utf8 src/query_annotations.py --csv data/pilots/queries_dev.csv --reviews data/pilots/queries_dev_reviews.json
```

Kết quả dự kiến là `ready_for_evaluation=true`. Lệnh kiểm tra cấu trúc và xác nhận của nhóm. Có 5 khoảng đáp án dài hơn 5 phút cần chú ý khi đánh giá thời điểm phát. Bộ này dùng để phát triển hệ thống. Nhóm chưa đo kết quả trên tập test độc lập.

| Đường dẫn | Nội dung và cách chia sẻ |
| --- | --- |
| `src/`, `tests/` | Mã nguồn và kiểm thử. Một số kiểm thử tích hợp cần dữ liệu, mô hình và chỉ mục v01 cũ. |
| `config/`, `.streamlit/` | Cấu hình chung. Giữ cấu hình máy và thông tin bí mật ở máy cá nhân. |
| `data/pilots/` | Metadata, mốc slide và nhãn chốt đi cùng Git. Bản gán nhãn đang làm lưu riêng trên từng máy. |
| `processed/`, `index/` | Đầu ra xử lý và chỉ mục. Tạo lại hoặc nhận riêng từ nhóm. |
| `results/` | Git giữ phiếu kiểm tra ASR, danh mục thực nghiệm và tóm tắt nhãn. Các liên kết tới báo cáo, clip và bản sao thực nghiệm chỉ mở được khi có dữ liệu tương ứng trên máy. |

Trước khi thay ASR, OCR, cách ghép đoạn hoặc tìm kiếm, đọc [quy ước dự án](AGENTS.md). Giữ bản gốc, lưu thử nghiệm với ID mới và cập nhật nhật ký. Khi đổi dữ liệu đầu vào, tạo lại bộ đoạn và cả hai chỉ mục để so sánh trên cùng phiên bản.
