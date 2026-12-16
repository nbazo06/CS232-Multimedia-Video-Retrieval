# Bước 2: môi trường chạy pilot

Chạy các lệnh PowerShell dưới đây từ thư mục gốc `Do An`.

## Dùng môi trường đã cài

Không cần kích hoạt môi trường; gọi thẳng Python trong `.venv`:

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe src/check_environment.py
```

Lệnh kiểm tra chạy lần lượt bốn thành phần trong các tiến trình riêng. Mỗi lần chạy sẽ cập nhật kết quả tại `results/environment_check/`.

| Thành phần | Nội dung kiểm tra | Đầu ra |
| --- | --- | --- |
| Nền | Python, thư viện, FFmpeg, ffprobe, phụ thuộc và cấu hình máy | `base.json` |
| ASR | Whisper small CPU int8 trên đoạn 60–75 giây của v01; cộng lại offset cho timestamp câu và từ | `asr.json`, `asr_sample.wav` |
| OCR | Nhận dạng chữ trực tiếp từ frame v01 tại giây 240 | `ocr.json`, `slide_sample.png`, `ocr_raw/` |
| E5 | Mã hóa ba câu tiếng Việt thành vector 384 chiều và kiểm tra xếp hạng mẫu | `embedding.json` |
| Tổng hợp | Trạng thái của cả bốn thành phần | `summary.json` |

Kiểm tra riêng một thành phần khi cần:

```powershell
.\.venv\Scripts\python.exe src/check_environment.py --component asr
.\.venv\Scripts\python.exe src/check_environment.py --component ocr
.\.venv\Scripts\python.exe src/check_environment.py --component embedding
```

Đây là phép thử môi trường trên mẫu nhỏ. Chất lượng ASR/OCR toàn bài và độ chính xác tìm kiếm cần được đánh giá ở các bước tiếp theo.

Quan sát mẫu `v01`: ASR còn nhầm “multimedia” thành “beauty media”; OCR đọc được nhiều nhãn tiếng Anh nhưng thiếu dấu/ký tự trong tiêu đề tiếng Việt. Giữ nguyên đầu ra gốc để phân tích lỗi. Điểm confidence OCR cao không tự bảo đảm chữ đúng; cần đối chiếu ảnh ở bước 4.

## Cấu hình đang sử dụng

- Python 3.11 trong `.venv`, cài độc lập với Python toàn cục.
- CPU, 4 luồng; PyTorch CPU và PaddlePaddle CPU. GPU chưa được kiểm tra cho pipeline.
- ASR: `Systran/faster-whisper-small`, int8, ngôn ngữ `vi`, có VAD và timestamp từ.
- OCR: `PP-OCRv5_mobile_det` và `latin_PP-OCRv5_mobile_rec`, dùng cho chữ tiếng Việt/tiếng Anh.
- Cập nhật giai đoạn 4: thêm `tesserocr==2.13.0` (Tesseract 5.5.4) và bộ `vie+eng` để cải thiện dấu tiếng Việt theo từng vùng chữ. Pipeline mặc định của v01 dùng Paddle + Tesseract, có baseline và trang so sánh riêng; xem `HUONG_DAN_OCR.md`.
- Embedding: `intfloat/multilingual-e5-small`, chuẩn hóa vector; dùng tiền tố `query:` và `passage:`.
- File cấu hình: `config/environment.local.json`.
- Mô hình và cache ở `D:/CodexModels/CS232-lecture-search` để giảm dung lượng dùng trên ổ C.

Trên máy khác, sửa `model_cache_root` thành thư mục có đủ dung lượng trước khi tải mô hình. Thư mục mô hình nằm ngoài dự án nên sao chép mã nguồn không tự mang theo trọng số.

Whisper và E5 được cố định revision và kiểm tra SHA-256 trong `src/download_models.py`. Thông tin tải lưu ở `results/environment_check/model_downloads.json`. PaddleOCR tải các mô hình chính thức vào thư mục con `paddlex/official_models/` của cache.

## Cài lại trên Windows

Python 3.11 64-bit và FFmpeg/ffprobe phải sẵn có trên PATH. `requirements-pilot.in` liệt kê phụ thuộc trực tiếp; `requirements-pilot.txt` lưu toàn bộ phiên bản đã cài sau khi kiểm tra thành công.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements-pilot.txt
.\.venv\Scripts\python.exe src/download_models.py
.\.venv\Scripts\python.exe src/download_tesseract_models.py
.\.venv\Scripts\python.exe src/check_environment.py
```

Nếu dựng môi trường từ danh sách phụ thuộc trực tiếp thay vì bản khóa phiên bản:

```powershell
.\.venv\Scripts\python.exe -m pip install --no-cache-dir torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements-pilot.in
```

Không cài thêm `opencv-python` vào môi trường này: `opencv-contrib-python` đã cung cấp `cv2` và phù hợp phụ thuộc của PaddleOCR.

## Lưu ý khi viết mã bước sau

Trên máy hiện tại, import Paddle trước Torch gây lỗi Windows `shm.dll` (WinError 127). Trong tiến trình OCR, nạp Torch trước:

```python
import torch
import paddle
from paddleocr import PaddleOCR
```

`src/check_environment.py` đã áp dụng thứ tự này. Hiện tượng tương ứng được ghi nhận trong [issue chính thức PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR/issues/14979). Giữ ASR, OCR và E5 trong các tiến trình riêng như chương trình kiểm tra khi mở rộng xử lý.

Ở bước 3, bắt đầu bằng mẫu hai phút của `v01`, kiểm tra thuật ngữ và timestamp, sau đó mới chạy ASR toàn video. Hai thành viên dùng chung môi trường và dữ liệu tiền xử lý cho cả TF-IDF và E5.
