# Bước 3: audio và ASR trên v01

Lịch sử trước/sau và quy trình bảo quản thử nghiệm: [NHAT_KY_CAI_TIEN.md](NHAT_KY_CAI_TIEN.md). Baseline đã được giữ riêng tại `results/experiments/ASR-v01-000/`; ASR cải tiến chưa chạy. Các lần thử tiếp theo phải lưu ứng viên riêng, đối chiếu trên cùng audio và giữ cả cấu hình lẫn kết quả không được chọn.

Chạy lệnh tại thư mục gốc `Do An`, bằng Python của `.venv` đã cài ở bước 2.

## Kết quả đã chạy ngày 03/12/2026

| Phạm vi | Kết quả | Thời gian suy luận |
| --- | --- | ---: |
| Hai phút đầu | 17 đoạn, 316 mục từ theo Whisper | 38.905 giây |
| Toàn bộ v01, 1009.255 giây | 385 đoạn, 3024 mục từ theo Whisper | 438.681 giây |
| Mẫu cắt giây 60–75 | 3 đoạn, 56 mục từ; timestamp vẫn ở giây 60–74.02 của video gốc | 8.808 giây |

Đã kiểm tra toàn bộ timestamp câu/từ, WAV, SRT khớp JSON, 5 clip 20 giây và xuất CSV từ trang nghe. Xem `results/asr/v01_output_checks.json` và `v01_validation.json`. Đây là số liệu của một lượt chạy CPU, chưa phải benchmark nhiều lần.

Phần xử lý tự động và nghe đối chiếu đã hoàn tất cho pilot. Ngày 03/12/2026, người kiểm tra A đã điền đủ 5/5 clip, tất cả có `has_errors` cùng bản chép trong `verified_text`. Người dùng xác nhận thời điểm phát khá đúng và lỗi nằm ở chữ ASR; đã cập nhật `timestamp_ok=yes`, giữ nguyên `has_errors` và ghi chú nguồn xác nhận. Chưa đo độ lệch thời gian chính xác hay WER; bản chép tham chiếu chỉ có ở 5 clip.

Báo cáo hiện có `listening_review_status=complete`, `timestamp_review_status=passed`. Bản CSV trước khi làm rõ cột timestamp được giữ tại `tmp/backups/v01_review_user_20261203.csv`. Transcript gốc không bị sửa. 8 nhóm nghi vấn tự động ban đầu trong `v01_suspected_errors.csv` vẫn được giữ để đối chiếu; các bản chép do người nghe điền nằm trong `v01_review.csv`.

Sau bước 5, người dùng đã xem trang 10 đoạn ghép và tiếp tục xác nhận ASR còn khá nhiều lỗi ở từ, còn OCR khá ổn. Phản hồi nằm ở `results/segments/v01/user_review.json`. Trang ghép dùng lại ASR gốc, vì vậy đây là vấn đề nhận dạng đã có từ bước 3; kiểm tra cấu trúc qua không xác nhận chữ đã đúng.

Ưu tiên thử cải thiện trên 5 clip đã có tham chiếu: so sánh cùng audio với/không có ngữ cảnh thuật ngữ; nếu chưa đủ, thử mô hình lớn hơn hoặc chuyên tiếng Việt rồi đo chất lượng và thời gian. Chưa chạy các thử nghiệm này, chưa thay transcript/corpus. Giữ bản chép tham chiếu riêng để đánh giá, không chép lại toàn bộ video và không thay hàng loạt từ dựa vào phỏng đoán. Khi có bản tốt hơn, tạo lại ASR toàn bài và corpus chung trước khi lập hai chỉ mục.

## Chương trình đã có

`src/transcribe.py` đọc video từ `data/pilots/metadata.csv`, đo lại thời lượng bằng ffprobe, trích WAV PCM 16-bit, mono, 16 kHz và chạy Whisper small trên CPU int8, 4 luồng. Cấu hình dùng tiếng Việt, VAD, beam size 5 và timestamp từ. Mô hình đọc từ cache đã tải ở bước 2.

Lệnh chạy mẫu hai phút đầu:

```powershell
.\.venv\Scripts\python.exe src/transcribe.py --video-id v01 --duration 120 --output-stem v01_test
```

Lệnh chạy toàn bài:

```powershell
.\.venv\Scripts\python.exe src/transcribe.py --video-id v01
```

Các lệnh này đã được thực hiện trên máy hiện tại. Chương trình không ghi đè JSON đã có; nếu chủ động muốn chạy lại và thay kết quả, thêm `--force`. Thời gian xử lý được ghi trong trường `timing` của từng JSON.

Muốn thử một đoạn giữa bài, ví dụ từ giây 300 trong 30 giây:

```powershell
.\.venv\Scripts\python.exe src/transcribe.py --video-id v01 --offset 300 --duration 30 --output-stem v01_offset_test
```

Timestamp câu và từ trong JSON/TXT/SRT được cộng offset, luôn tính theo video gốc. SRT của mẫu cắt vì vậy dùng để đối chiếu video gốc; nếu gắn SRT đó vào WAV đã cắt thì sẽ lệch offset.

## Đầu ra

| File | Nội dung |
| --- | --- |
| `processed/audio/v01_test.wav` | Audio hai phút đầu |
| `processed/transcripts/v01_test.json` | Kết quả mẫu, cấu hình, thời gian và kiểm tra cấu trúc |
| `processed/audio/v01.wav` | Audio toàn bài |
| `processed/transcripts/v01.json` | Transcript gốc toàn bài, dùng cho bước ghép đoạn |
| `processed/transcripts/v01.txt` | Bản đọc nhanh, có mốc thời gian |
| `processed/transcripts/v01.srt` | Phụ đề để đối chiếu video |

JSON toàn bài là một object, danh sách câu nằm ở `segments`. Ví dụ cấu trúc một câu:

```json
{
  "segment_id": "v01_asr_00000",
  "video_id": "v01",
  "start": 13.81,
  "end": 17.45,
  "text": "Nội dung nhận dạng nguyên bản từ mô hình",
  "words": [
    {"start": 13.81, "end": 14.01, "word": "Nội", "probability": 0.8}
  ]
}
```

Đây chỉ là ví dụ schema. Xem giá trị thực trong JSON; không lấy ví dụ làm nhãn đáp án. `start`/`end` là giây, không phải số trang PDF. `avg_logprob`, `no_speech_prob` và xác suất từ được giữ để hỗ trợ phân tích lỗi. Chưa chuẩn hóa hay sửa từ trong transcript gốc.

## Kiểm tra và nghe đối chiếu

Tạo lại bộ kiểm tra từ transcript đã lưu, không cần chạy ASR lại:

```powershell
.\.venv\Scripts\python.exe src/review_transcript.py --video-id v01
```

Chương trình kiểm tra toàn bộ câu/từ nằm trong timeline, ID không trùng, thứ tự thời gian, định dạng WAV và nguồn video chưa thay đổi. Báo cáo ở `results/asr/v01_validation.json`.

Quy trình nghe đối chiếu (đã thực hiện cho v01, dùng khi cần kiểm tra lại):

1. Mở `results/asr/v01_review.html` bằng trình duyệt. Trang có 5 clip 20 giây, rải từ đầu tới cuối bài.
2. Nghe từng clip, so với chữ ASR. Mở liên kết video gốc để kiểm tra mốc phát; ghi độ lệch nếu có. Có thể nghe thêm ngoài biên clip nếu đang cắt ngang câu.
3. Điền nội dung nghe được, người kiểm tra, trạng thái và ghi chú. Chỉ chọn “Đã nghe” sau khi thực sự nghe.
4. Bấm “Tải CSV kết quả đã điền”, chép file về `results/asr/v01_review.csv` thay file mẫu. Nhập trên trang chưa tự lưu.
5. Chạy lại `src/review_transcript.py` để cập nhật trạng thái kiểm tra trong báo cáo JSON. Chương trình giữ các ô đã điền nếu transcript không thay đổi.

5 mốc nghe là kiểm tra mẫu, không đủ để tính WER cho toàn bài. Nếu muốn tính WER, cần chép tay bản tham chiếu cho phạm vi đánh giá, chốt quy tắc chuẩn hóa rồi mới đo.

Các đoạn trống dài và từ có xác suất dưới 0.5 được liệt kê trong báo cáo để ưu tiên nghe. Chúng chưa tự chứng minh mô hình sai hay mất câu; đầu video có thể là nhạc hoặc im lặng.

## Lỗi cần chú ý

Mẫu thử có dấu hiệu nhầm thuật ngữ, ví dụ “beauty media”, “mini media”, “Môn Hồng”, “giữ liệu”. Danh sách cụ thể kèm thời gian và trạng thái xác nhận được lưu ở `results/asr/v01_suspected_errors.csv` sau khi xử lý toàn bài. Các phương án sửa chỉ là gợi ý theo ngữ cảnh, cần nghe để xác nhận.

Giữ nguyên `v01.json` để có mốc so sánh. Nếu nhóm sửa transcript thủ công, lưu ở file khác, ghi lại cách sửa và dùng cùng phiên bản dữ liệu cho TF-IDF và E5. Chưa dùng truy vấn test để bổ sung thuật ngữ hoặc chỉnh ASR.

Điều kiện chốt bước 3: đã có transcript toàn bài và nhóm hoàn tất nghe kiểm tra ít nhất 5 mốc. `v01` đã đạt mốc công việc này, với lỗi chữ ASR được ghi lại để phân tích; không đồng nghĩa transcript toàn bài đã chính xác. Bước 4–5 hiện đã có kết quả; ưu tiên tiếp theo là thử cải thiện ASR từ phản hồi kiểm tra, sau đó chốt dữ liệu cho bước 6.
