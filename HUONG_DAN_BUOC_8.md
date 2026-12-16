# Bước 8 — mở rộng bốn video và chuẩn bị truy vấn development

Ngày bắt đầu: **07/12/2026**. Mục tiêu: cả hai phương pháp tìm trên cùng bốn video, sau đó nhóm có **20 câu hỏi với khoảng đáp án được kiểm tra chéo**. Phần chạy pipeline có thể tự động hóa; người dùng cần xem/nghe video gốc để chốt đáp án.

**Cập nhật 12/12/2026 — bạn đã hoàn tất phần gán nhãn.** Đã xuất trực tiếp từ `annotation_working.json` sang `data/pilots/queries_dev.csv` và `data/pilots/queries_dev_reviews.json`; bạn không cần tải lại rồi chép thủ công. Kiểm tra bộ đã xuất: **20 câu, 20 khoảng đáp án, đủ xác nhận A/B, ready_for_evaluation=true**. Bản được chốt là [QDEV-pilot4-001](results/experiments/QDEV-pilot4-001/experiment.json); [tóm tắt bàn giao](results/query_annotation/QDEV-pilot4-001/README.md) ghi rõ giới hạn. Các mục bên dưới mô tả quy trình đã thực hiện và cách làm khi cần cập nhật nhãn. Không chạy lại pipeline hoặc script xuất phiên bản đã lưu; nếu sửa nhãn, lưu phiên bản mới. Tiếp theo là bước 9: đánh giá, chưa có số đo độ chính xác ở bước 8.

## 1. Những dữ liệu và công cụ được chuẩn bị

- Pipeline cho `v02`, `v03`, `v04` dùng Whisper small hiện có, Paddle + Tesseract vie+eng, gom trạng thái ảnh 1 Hz và ghép cửa sổ 30 giây/dịch 20 giây như pilot. Bản v01 được giữ nguyên.
- Video mới có vùng slide ở giữa và dải người tham gia phía dưới. Cấu hình riêng `config/ocr_v02.json`–`ocr_v04.json` giữ phần slide, loại viền và dải người tham gia khi so sánh/nhận dạng. Không lấy chữ PDF hoặc dùng alignment để sinh chữ OCR.
- Hai chỉ mục mở rộng được đặt ở `index/tfidf/TFIDF-pilot4-001/` và `index/embeddings/E5-pilot4-001/`. Chỉ dùng khi cả hai đã tạo thành công, cùng ID corpus/thứ tự đoạn và cùng chính sách xếp hạng. Chỉ mục v01 cũ vẫn còn để đối chiếu.
- [queries_dev.csv](data/pilots/queries_dev.csv) hiện chứa đúng 7 cột và 20 câu được nhóm gán thời gian/nguồn đáp án, giữ nguyên cách viết từ gợi ý trợ lý. Bản ban đầu chưa có nhãn được giữ riêng ở `queries_dev.seed.csv`; [manifest](data/pilots/queries_dev_draft_manifest.json) ghi nguồn gợi ý, phân công và họ nội dung.
- [Trang gán nhãn cục bộ](http://127.0.0.1:8502) cho xem video gốc, sửa câu hỏi, ghi nhiều khoảng đáp án và người kiểm tra. Trang không hiển thị dự đoán hoặc thứ hạng TF-IDF/E5.

Xem trạng thái thực tế trong [TIEN_DO_DO_AN.md](TIEN_DO_DO_AN.md) và báo cáo `results/pilot_expansion/PILOT4-001/`. Một đường dẫn được đề cập trong hướng dẫn không tự chứng minh công việc đã chạy xong. Kiểm tra cấu trúc không thay thế nghe ASR hoặc đo CER/WER của OCR.

## 2. Phân công hai thành viên

| Phạm vi | Số câu | Người viết/chỉnh dự kiến |
| --- | ---: | --- |
| v01 | 8 | A: 4, B: 4 |
| v02 | 4 | A: 2, B: 2 |
| v03 | 4 | A: 2, B: 2 |
| v04 | 4 | A: 2, B: 2 |
| Tổng | 20 | Mỗi người 10 câu; người còn lại kiểm tra chéo |

Hạt giống có 10 câu `keyword`, 10 câu `paraphrase`. A và B là ký hiệu phân công, không phải xác nhận ai đã viết nội dung hiện có. Thay bằng tên thực khi ghi người viết/người duyệt nếu muốn.

Mỗi người cần xem video rồi **tự viết lại hoặc chỉnh câu gợi ý** theo nội dung thực tế. Có thể thay câu nếu bài không trả lời rõ. Không giữ câu hỏi chỉ vì một phương pháp tìm được; không đổi chữ ASR/OCR để khớp câu đánh giá. Các họ câu hỏi tương tự được lưu trong manifest để sau này không tách những câu cùng ý sang development và test khác nhau.

## 3. Cách gán nhãn trên trang

Máy chủ gán nhãn được chạy riêng tại [http://127.0.0.1:8502](http://127.0.0.1:8502). Nếu cần tự khởi động, chạy tại thư mục gốc `Do An`:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m streamlit run src/label_app.py --server.port 8502
```

1. Chọn câu `dev01`–`dev20`; xem người được giao và video dự kiến.
2. Chọn video gốc để xem. Có thể nhập giây tại **Xem từ giây** để tự điều hướng; đây không phải trường đáp án và không có mốc được hệ thống gợi từ retrieval.
3. Viết/chỉnh câu hỏi; chọn `keyword` nếu hỏi trực tiếp bằng thuật ngữ, `paraphrase` nếu diễn đạt lại. Kiểu này độc lập với nguồn bằng chứng.
4. Điền **video**, **bắt đầu**, **kết thúc** cho mỗi khoảng thực sự trả lời câu hỏi. Dùng đồng hồ của video gốc; giây 0 là giá trị hợp lệ, ô trống không tương đương 0. Kết thúc phải lớn hơn bắt đầu và nằm trong video.
5. Chọn `speech` nếu lời nói chứa bằng chứng, `slide` nếu chữ/ảnh slide chứa bằng chứng, `both` nếu cả hai. Đây là nhãn do xem/nghe, không chọn theo phương pháp đang muốn chứng minh tốt hơn.
6. Nếu còn đáp án khác, bấm **Lưu và thêm một khoảng đáp án**. Cùng câu hỏi có thể có nhiều dòng, kể cả ở video khác. Đánh dấu **Bỏ khoảng này khi lưu** nếu cần bỏ một dòng nhập nhầm; vẫn giữ ít nhất một dòng cho câu hỏi chưa hoàn tất.
7. Ghi tên người viết/chỉnh và xác nhận đã xem video, xác minh đáp án. Người còn lại xem/nghe lại, nhập tên khác người viết và xác nhận kiểm tra chéo.
8. Bấm **Lưu câu này**. Có thể lưu khi còn thiếu, nhưng câu đó chưa được coi là đã chốt. Khi sửa nội dung của một câu từng được duyệt, xác nhận kiểm tra chéo tự bị bỏ để xem lại.

Không làm tròn đáp án về cửa sổ 30 giây, không chép timestamp từ kết quả tìm kiếm làm nhãn. Chọn khoảng đủ trả lời câu hỏi; tránh khoanh cả bài khi đáp án chỉ là một phần ngắn. Ghi mọi khoảng liên quan đã tìm thấy thay vì chỉ một đoạn tiện khớp với top 1.

## 4. Lưu tiến độ và xuất bộ đã chốt

**Lưu câu này** ghi `data/pilots/annotation_working.json`. Trước mỗi lần thay bản đang làm, nội dung cũ được giữ dưới `results/query_annotation/revisions/`. Không ghi đè hạt giống và không sửa snapshot thực nghiệm. Nếu hai phiên cùng sửa, phiên có dữ liệu cũ sẽ được yêu cầu nạp lại trước khi lưu; hai người nên bàn giao bản đang làm hoặc dùng tuần tự để kiểm tra chéo.

Nút **Tải bản đang làm (JSON)** để sao lưu thêm. Ba xác nhận trong biểu mẫu là lời xác nhận do nhóm nhập, không phải hệ thống tự biết ai đã xem video hoặc đảm bảo đáp án đúng.

Nút **Xuất CSV đã chốt** và **Xuất nhật ký duyệt (JSON)** chỉ bật khi có đủ 20 query_id, mọi khoảng thời gian/nguồn hợp lệ, bao phủ bốn video, người viết/người kiểm tra khác nhau và đủ ba xác nhận. Tải cả hai file rồi đưa vào `data/pilots/`:

- `queries_dev.csv`: đúng 7 cột `query_id,query,video_id,start_seconds,end_seconds,query_type,evidence_source`.
- `queries_dev_reviews.json`: người viết/kiểm tra và các xác nhận, tách khỏi đầu ra mô hình.

Giữ bản hạt giống và bản đang làm. Khi đưa file người dùng đã chốt vào dự án, cần ghi nhận phiên bản nhãn bằng hồ sơ mới; không thay dữ liệu trong `results/experiments/PILOT4-001/`. Nếu chỉ tải một CSV có mốc mà thiếu xác nhận kiểm tra chéo, bộ dữ liệu vẫn chưa sẵn sàng.

Kiểm tra sau khi đã chép hai file vào đúng chỗ:

```powershell
.\.venv\Scripts\python.exe -X utf8 src/query_annotations.py --csv data/pilots/queries_dev.csv --reviews data/pilots/queries_dev_reviews.json
```

Chỉ khi `ready_for_evaluation=true` mới dùng để bước 9 đánh giá. Kiểm tra này xác nhận cấu trúc và sự hiện diện của lời xác nhận, **không tự chấm đúng nội dung đáp án**. Với bản còn làm dở, thêm `--allow-draft` để xem các mục thiếu mà không coi là bộ đã chốt.

## 5. Kiểm tra mẫu dữ liệu mới

Mỗi video có trang nghe 5 mốc ở `results/asr/vXX_review.html`, trang ảnh/chữ `results/ocr/vXX/review.html` và trang 10 đoạn ghép `results/segments/vXX/review.html` sau khi các bước tương ứng hoàn thành.

Nghe các mốc ASR, ghi riêng lỗi chữ và lỗi thời gian. Xem ít nhất đầu/giữa/cuối của OCR và các chỗ đổi slide; các bản ghi có slide được bổ sung dần theo hiệu ứng hoặc quay lại slide cũ. Cùng trang PDF có thể tạo nhiều trạng thái hình ảnh. Ví dụ v02 có slide Regularization xuất hiện ngắn ở cuối video; OCR giữ nội dung thực sự thấy được, không loại chỉ vì khác phần người xem dự kiến.

Không gọi “47 trạng thái kiểm tra cấu trúc qua” là “OCR đúng toàn bộ”. Bản Whisper small được dùng nhất quán để mở rộng pilot, còn kế hoạch cải thiện ASR đã ghi trước đây vẫn chưa chạy. Nếu chọn ASR/OCR mới sau này, phải tạo lại corpus và cả hai chỉ mục.

## 6. Chạy lại và giới hạn

`src/expand_pilot.py` chạy các lệnh hiện có theo từng stage và giữ log riêng. Các stage đã ghi nhận sẽ từ chối chạy lại đè log. Không dùng `--force` để thay lịch sử; tạo phiên bản hoặc bảo quản baseline trước.

```powershell
.\.venv\Scripts\python.exe -X utf8 src/expand_pilot.py --stage asr
.\.venv\Scripts\python.exe -X utf8 src/expand_pilot.py --stage frames
.\.venv\Scripts\python.exe -X utf8 src/expand_pilot.py --stage states
.\.venv\Scripts\python.exe -X utf8 src/expand_pilot.py --stage ocr
```

Đây là các lệnh giai đoạn đầu, không phải yêu cầu chạy lại những đầu ra đã có. Bộ ghép đoạn và chỉ mục đọc từ đúng phiên bản nguồn; E5 từ chối đoạn vượt 512 token thay vì cắt ngầm. Mọi số thời gian và kết quả thực tế nằm trong hồ sơ, không suy ra chất lượng từ số dòng/từ hoặc kiểm tra schema.

Bước 8 chỉ hoàn thành toàn bộ khi **nhóm đã viết/chỉnh và kiểm tra chéo đủ 20 câu có đáp án**, cùng với pipeline và hai chỉ mục cho bốn bài. Bản gợi ý 20 câu chưa có nhãn không đáp ứng điều kiện này. Tất cả câu pilot thuộc development, chưa phải tập test cuối.
