# Bước 5 — Ghép lời nói và chữ slide thành bộ đoạn chung

Lịch sử hiệu chỉnh mốc cuối slide Spotify và corpus được lưu trong [NHAT_KY_CAI_TIEN.md](NHAT_KY_CAI_TIEN.md), hồ sơ `results/experiments/SEG-v01-001/`. Giữ bản này để đối chiếu khi ASR hoặc quy tắc ghép thay đổi.

Bước 5 đã chạy trên `v01`. Mục tiêu là tạo **một bộ đoạn duy nhất** để thành viên A làm TF-IDF và thành viên B làm E5. Bước này chưa lập chỉ mục hoặc thực hiện tìm kiếm.

## 1. Kết quả hiện tại

| Hạng mục | Kết quả |
| --- | --- |
| Thời lượng video thực tế | 1009.255329 giây, đọc bằng ffprobe; metadata làm tròn 1009.255 |
| Cấu hình | Cửa sổ 30 giây, dịch 20 giây, có chồng lấn 10 giây |
| Bộ đoạn | `processed/segments/v01.json`: 51 đoạn |
| Có cả ASR và OCR | 50 đoạn |
| Chỉ có một nguồn | 0 đoạn trong v01 hiện tại; mã nguồn và kiểm thử vẫn hỗ trợ |
| Không có chữ để tìm kiếm | 1 đoạn: `v01_seg_00050`, khoảng 1000–1009.255329 giây, là phần outro |
| Đầu vào tìm kiếm | 50 tài liệu cho mỗi chế độ `asr`, `ocr`, `both`; tài liệu rỗng được bỏ qua |
| Kiểm tra toàn bộ | Đã đối chiếu 3.024 mục từ ASR và đủ 17 trạng thái slide; loại 5 trạng thái OCR ngoài bài giảng |
| Khử lặp | Loại 87 lần xuất hiện dòng OCR lặp khi ghép, vẫn giữ mọi liên kết nguồn |

Mở `results/segments/v01/review.html` để xem 10 đoạn mẫu, ảnh, lời nói, chữ slide và bằng chứng. Nút **Phát đoạn này** dùng video gốc, nhảy tới đầu đoạn và dừng khi đến cuối đoạn. Báo cáo kiểm tra tại `results/segments/v01/validation.json`; ghi nhận kiểm tra ảnh/nội dung mẫu ở `assembly_review.json`, đầu vào của hàm đọc chung ở `shared_input_checks.json` trong cùng thư mục. Các kiểm tra này xác minh cách ghép dữ liệu, chưa đo độ chính xác nhận dạng hoặc chất lượng tìm kiếm.

Người dùng đã xem trang 10 mẫu và phản hồi ASR còn khá nhiều lỗi nhận dạng từ, còn OCR khá ổn; lưu tại `results/segments/v01/user_review.json`. Không có đánh giá mới về độ lệch timestamp trong phản hồi này. Chất lượng chữ ASR cần cải thiện riêng; mã ghép hiện giữ nguyên chữ nhận từ bước 3. Không cần gõ lại toàn bộ lời giảng hoặc chữ OCR.

## 2. Đầu vào và các file mới

Chương trình đọc:

- `data/pilots/metadata.csv`: tên bài, đường dẫn và thời lượng làm tròn.
- `processed/transcripts/v01.json`: ASR gốc có timestamp câu và từ.
- `processed/ocr/v01.json`: OCR từ ảnh video, có khoảng thời gian và dòng chữ được chấp nhận.
- `processed/frames/v01/manifest.json`: frame, thời điểm và ảnh thực tế.
- `config/segments_pilot.json`: quy tắc ghép chung.
- `config/ocr_timeline_v01.json`: hiệu chỉnh riêng mốc cuối slide Spotify, giải thích ở mục 4.

Mã nguồn:

- `src/build_segments.py`: tạo corpus, kiểm tra đầu vào và lưu nguồn/SHA-256.
- `src/segment_data.py`: hàm đọc corpus và tài liệu dùng chung cho TF-IDF/E5.
- `src/review_segments.py`: kiểm tra độc lập cách ghép bằng cách đọc lại nguồn, tạo trang đối chiếu.
- `tests/test_segments.py`: 8 kiểm thử hành vi về mốc biên, Unicode, khử lặp, nguồn thiếu và hiệu chỉnh thời gian.

Trong lượt này, `pdf_path` của v01 trong metadata được sửa thành đường dẫn đang tồn tại: `data/pilots/pdfs/[1]Multimedia_Lecture-Tổng quan về MM_1.pdf`. File có 35 trang và đúng tiêu đề bài. **Chữ PDF và bản chép tay đối chiếu ASR không được đưa vào corpus.**

## 3. Quy tắc ghép cụ thể

### Cửa sổ thời gian

Các đoạn bắt đầu tại 0, 20, 40, …, 1000 giây. Mỗi đoạn kết thúc sau 30 giây hoặc ở cuối video nếu thời lượng còn lại ngắn hơn. Ví dụ:

| ID | Bắt đầu | Kết thúc |
| --- | ---: | ---: |
| `v01_seg_00000` | 0 | 30 |
| `v01_seg_00001` | 20 | 50 |
| `v01_seg_00002` | 40 | 70 |
| `v01_seg_00049` | 980 | 1009.255329 |
| `v01_seg_00050` | 1000 | 1009.255329 |

Các khoảng dùng quy tắc `[start, end)`. Chữ có thể xuất hiện trong hai đoạn chồng lấn; việc loại kết quả tìm kiếm chồng lấn thuộc bước 6. Khử lặp OCR ở bước 5 chỉ áp dụng **trong từng đoạn**.

### Lời nói ASR

Chọn từ có khoảng thời gian giao với đoạn. Không lấy cả câu dài nếu chỉ vài từ nằm trong đoạn. Từ cắt ngang ranh giới được giữ nguyên; không cắt ký tự của từ.

Có 3 mục từ ASR được Whisper gán thời lượng bằng 0. Chúng được chọn theo điểm `start <= timestamp < end`, tránh mất từ do không có độ dài giao. Các chỉ số từ và ID câu gốc được giữ trong `asr_evidence`.

Nếu một nguồn ASR không có timestamp từ, mã nguồn hỗ trợ lấy nguyên câu giao với đoạn và ghi rõ `selection=segment_fallback`. V01 hiện tại không cần cách dự phòng này.

### Chữ slide OCR

Chỉ chọn trạng thái `content_type=slide` có giao thời gian với đoạn; chỉ dùng dòng có `accepted=true` và nội dung không rỗng.

Chuẩn hóa Unicode NFC và khoảng trắng. Không bỏ dấu, không tự sửa từ và không chuyển toàn bộ chữ hiển thị thành chữ thường. Khóa so sánh khi khử lặp dùng casefold, vì vậy `Nội dung` và `NỘI DUNG` chỉ được chèn một lần; `dữ liệu` và `du lieu` vẫn là hai nội dung khác nhau.

Ví dụ đoạn 40–70 giây giao cả `v01_slide_0004` và `v01_slide_0005`. Hai trạng thái là cùng slide Nội dung nhưng khác bố cục. Sáu dòng chữ chỉ được thêm một lần vào `ocr_text`; `ocr_evidence` và `ocr_lines[].occurrences` vẫn giữ cả hai nguồn.

Một đoạn giao hai slide sẽ chứa chữ từ cả hai slide. Ảnh thu nhỏ chỉ minh họa một thời điểm, vì vậy mở phần **Bằng chứng slide** để xem đủ các ảnh nguồn.

### Ảnh thu nhỏ

Chọn trạng thái slide có thời lượng giao lớn nhất, rồi chọn frame gần giữa khoảng giao. Ảnh luôn nằm trong đoạn tìm kiếm; không lấy ảnh đại diện của trạng thái nếu ảnh đó ở ngoài đoạn. `thumbnail_timestamp`, `thumbnail_frame_id` và `thumbnail_state_id` ghi rõ nguồn.

Nếu đoạn không có slide bài giảng, dùng frame gần giữa đoạn và để `thumbnail_state_id=null`. Đoạn chỉ có một nguồn vẫn được giữ. Đoạn không có cả hai nguồn được lưu để kiểm tra timeline, còn hàm đọc tài liệu sẽ bỏ qua khi tìm kiếm.

## 4. Hiệu chỉnh mốc kết thúc phát hiện khi kiểm tra mẫu

Bộ gom trạng thái ở bước 4 giữ slide Spotify đến giây 1002 vì chờ khung hình ổn định trong đoạn logo chuyển động. Kiểm tra ảnh cho thấy slide còn ở giây 996, giây 997 đã là chuyển cảnh trắng và các giây sau là outro.

Đã lưu khoảng OCR sử dụng được của `v01_slide_0019` thành `[891, 997)` trong `config/ocr_timeline_v01.json`. Đây là hiệu chỉnh trên dữ liệu pilot sau khi xem ảnh 1 Hz; mốc không được xác nhận chính xác đến từng frame video. Xem `results/segments/v01/end_boundary_contact.jpg` để đối chiếu các ảnh 990–1005 giây.

ASR, OCR gốc và trạng thái slide gốc được giữ nguyên. Trong corpus:

- `source_start/source_end` giữ mốc OCR gốc: 891–1002.
- `effective_start/effective_end` ghi mốc sử dụng sau kiểm tra: 891–997.
- `overlap_start/overlap_end` là khoảng giao với mốc sử dụng này.

File hiệu chỉnh có SHA-256 của OCR nguồn và các ID frame làm bằng chứng. Nếu nhận dạng lại làm file OCR thay đổi, chương trình yêu cầu kiểm tra lại hiệu chỉnh thay vì áp dụng sang nguồn mới. Hiệu chỉnh này không thay thế việc cải thiện bộ phát hiện chuyển slide khi mở rộng dữ liệu.

## 5. Schema và cách hai thành viên sử dụng

File corpus là một object, danh sách đoạn nằm trong `segments`:

```python
{
    "schema_version": 1,
    "video_id": "v01",
    "duration_seconds": 1009.255329,
    "config": {...},
    "sources": {...},       # đường dẫn và SHA-256 của đầu vào
    "corpus_id": "...",     # định danh bộ dữ liệu đã ghép
    "segments": [
        {
            "segment_id": "v01_seg_00002",
            "video_id": "v01",
            "start": 40.0,
            "end": 70.0,
            "asr_text": "...",
            "ocr_text": "...",
            "search_text": "...",  # ASR, xuống dòng, OCR
            "thumbnail": "processed/frames/v01/frame_00060.jpg",
            "thumbnail_timestamp": 60.0,
            "thumbnail_frame_id": "v01_frame_00060",
            "thumbnail_state_id": "v01_slide_0005",
            "source_flags": {"asr": True, "ocr": True},
            "asr_evidence": [...],
            "ocr_evidence": [...],
            "ocr_lines": [...]
        }
    ]
}
```

Khi viết mô-đun tìm kiếm trong `src/`, cả A và B cùng gọi:

```python
from segment_data import load_corpus, load_search_documents

corpus = load_corpus("v01")  # đủ 51 đoạn, ảnh và bằng chứng
documents = load_search_documents(["v01"], mode="both")  # 50 tài liệu không rỗng
ids = [item["segment_id"] for item in documents]
texts = [item["text"] for item in documents]
```

Ba chế độ của hàm đọc là `asr`, `ocr`, `both`. Giao diện sau này có thể hiển thị tên tiếng Việt Lời nói / Slide / Kết hợp. Hàm kiểm tra checksum và từ chối corpus cũ nếu file nguồn đã thay đổi.

A đưa `texts` vào TF-IDF. B thêm prefix `passage: ` theo quy tắc E5 ở bước 6 rồi mã hóa cùng `texts`; truy vấn E5 dùng prefix `query: `. Prefix không được ghi ngược vào corpus. Đối chiếu `corpus_id` khi tích hợp để bảo đảm hai chỉ mục dùng cùng phiên bản dữ liệu. **Hai phương pháp chưa được chạy ở bước này.**

Không sửa riêng chữ ASR/OCR hoặc chia lại đoạn cho từng phương pháp; nếu cần đổi tiền xử lý chung, tạo lại corpus rồi tạo lại cả hai chỉ mục.

## 6. Lệnh chạy lại

Chạy tại thư mục gốc `Do An` bằng PowerShell:

```powershell
# Tạo lần đầu; nếu đã tồn tại sẽ yêu cầu --force
.\.venv\Scripts\python.exe src/build_segments.py --video-id v01

# Chủ động tạo lại corpus sau khi thay đổi quy tắc hoặc nguồn đã được kiểm tra
.\.venv\Scripts\python.exe src/build_segments.py --video-id v01 --force

# Kiểm tra và dựng trang đối chiếu, không chạy lại mô hình ASR/OCR
.\.venv\Scripts\python.exe src/review_segments.py --video-id v01

# Kiểm thử hành vi ghép đoạn
.\.venv\Scripts\python.exe -m unittest discover -s tests -v

# Mở trang xem tại máy hiện tại
Start-Process -FilePath "results/segments/v01/review.html"
```

Chọn **Phát đoạn này**, nghe lời giảng, so với ASR và kiểm tra các ảnh trong **Bằng chứng slide**. Lỗi chữ ASR/OCR còn lại đã biết từ bước 3–4; nếu phát hiện gắn nhầm thời gian hoặc nhầm nguồn, ghi rõ ID đoạn và mốc lỗi để sửa cách ghép. Không cần gõ lại toàn bộ văn bản ở bước này.

Với `v02`–`v04`, cần tạo đủ transcript/OCR/frame trước khi chạy builder tương ứng; chương trình sẽ báo rõ file còn thiếu. Lỗi chữ nhận dạng được đánh giá trong bước tìm kiếm và phân tích lỗi sau này.

## 7. Công việc tiếp theo

Ưu tiên thử cải thiện ASR trên 5 clip đã có bản chép tham chiếu, rồi mới chốt phiên bản dữ liệu cho demo. Nếu đổi ASR, cần tạo lại corpus và trang kiểm tra; phản hồi người dùng được gắn với `corpus_id` cũ, không tự động coi là đã kiểm tra bản mới.

Bước 6.1 hiện đã chạy trên corpus baseline này theo yêu cầu tiếp tục triển khai TF-IDF; xem [HUONG_DAN_TFIDF.md](HUONG_DAN_TFIDF.md). Chưa chạy cải thiện ASR, chưa thay chữ hoặc corpus ở lượt 6.1.

Bước 6: A xây TF-IDF + cosine, B xây Multilingual E5 + cosine. Cả hai dùng hàm đọc chung, cùng ID đoạn, cùng ba chế độ dữ liệu và cùng quy tắc xử lý kết quả chồng lấn. Sau đó mới tích hợp giao diện tìm kiếm và phát video ở bước 7.
