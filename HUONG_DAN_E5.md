# Hướng dẫn tìm kiếm bằng Multilingual E5 — bước 6.2

Hoàn thành cho pilot `v01` ngày **06/12/2026**, phiên bản `E5-v01-001`. E5 và TF-IDF dùng cùng 50 đoạn, nguồn ASR/OCR, truy vấn thử và chính sách xếp hạng. ASR vẫn là bản Whisper small còn lỗi từ; bước này chưa cải thiện ASR.

## 1. Mở kết quả đã chạy

Mở [trang đối chiếu E5 và TF-IDF](results/embeddings/E5-v01-001/review.html). Trang có 12 truy vấn cố định, kết quả E5 cho ba chế độ, bảng so sánh kết quả đầu tiên của hai phương pháp, chữ ASR/OCR, ảnh và nút phát đoạn video. Đây là trang xem kết quả đã lưu; ô nhập truy vấn trên ứng dụng sẽ làm ở bước 7.

Khi xem, kiểm tra nội dung đoạn và thời điểm phát, không chỉ nhìn điểm số. Logic nút phát đã được kiểm tra bằng trình phát giả lập; chưa phát thử trực tiếp trong trình duyệt ở lượt thực hiện này.

| File | Nội dung |
| --- | --- |
| [src/semantic_retriever.py](src/semantic_retriever.py) | Lập/nạp chỉ mục và tìm kiếm E5 |
| [src/e5_backend.py](src/e5_backend.py) | Mã hóa query/passage, kiểm tra mô hình và token |
| [config/e5_pilot.json](config/e5_pilot.json) | Cấu hình E5 được cố định |
| [metadata chỉ mục](index/embeddings/E5-v01-001/metadata.json) | Corpus, mô hình, hash, số đoạn và thời gian build |
| [comparison.json](results/embeddings/E5-v01-001/comparison.json) | Top 5 của hai phương pháp trên cùng truy vấn/chế độ |
| [summary.json](results/embeddings/E5-v01-001/summary.json) | Số lượt và thời gian truy vấn đã đo |
| [hồ sơ E5-v01-001](results/experiments/E5-v01-001/experiment.json) | Cấu hình, phạm vi, kết quả, quyết định và bản sao bằng chứng |

## 2. Chạy truy vấn mới

Chạy PowerShell tại thư mục gốc `Do An`:

```powershell
.\.venv\Scripts\python.exe src/semantic_retriever.py search --query "Spotify" --mode both --top-k 5
.\.venv\Scripts\python.exe src/semantic_retriever.py search --query "Thiết bị nào thu nhận dữ liệu từ thế giới thực?" --mode slide --top-k 5
.\.venv\Scripts\python.exe src/semantic_retriever.py search --query "Lưu trữ dữ liệu đa phương tiện" --mode speech --top-k 5
```

`speech` chỉ xếp hạng bằng lời ASR; `slide` chỉ dùng chữ OCR; `both` kết hợp hai điểm. Kết quả JSON có ID, thời gian, điểm từng nguồn, chữ, ảnh và đường dẫn video. Với `Spotify`, kết quả đầu tiên của bản hiện tại là **900–930 giây** ở cả ba chế độ. Thêm `--raw` nếu muốn xem thứ hạng trước khi lọc trùng/chồng lấn.

Trong Python, khi chạy từ thư mục gốc:

```python
import sys
sys.path.insert(0, "src")

from semantic_retriever import SemanticRetriever

retriever = SemanticRetriever("index/embeddings/E5-v01-001")
results = retriever.search("Spotify", mode="both", top_k=5)
for item in results:
    print(item["video_id"], item["start"], item["end"], item["score"])
```

Nạp đối tượng một lần rồi tìm nhiều câu. Mỗi truy vấn chỉ mã hóa câu hỏi; vector corpus đã lưu được nạp lại, không chạy lại ASR, OCR hay mã hóa lại các đoạn. TF-IDF cung cấp cùng chữ ký `search(query, mode="both", top_k=5, *, deduplicate=None)` và cùng các trường kết quả chính; kiểm tra giao diện chung ở [shared_api_checks.json](results/embeddings/E5-v01-001/shared_api_checks.json).

## 3. Cấu hình và cách tính

Mô hình pretrained `intfloat/multilingual-e5-small`, revision `614241f622f53c4eeff9890bdc4f31cfecc418b3`; không fine-tune. Trọng số và tokenizer đã kiểm tra SHA-256, lưu tại `D:/CodexModels/CS232-lecture-search/e5-small`. Chạy cục bộ bằng CPU 4 luồng, float32, eager attention, batch 8.

Văn bản được chuẩn hóa Unicode NFC và khoảng trắng, giữ dấu và kiểu chữ. Truy vấn thêm `query: `, văn bản ASR/OCR thêm `passage: `, kể cả tiếng Việt. Lấy trung bình token theo attention mask rồi chuẩn hóa L2 thành vector 384 chiều. Cách đặt prefix, pooling và giới hạn 512 token theo [model card của tác giả E5](https://huggingface.co/intfloat/multilingual-e5-small).

Giới hạn 512 tính cả prefix và special token. Chương trình **báo lỗi khi vượt giới hạn**, không âm thầm cắt mất văn bản. Corpus hiện tại có tối đa 130 token ASR, 322 token OCR, nên không đoạn nào bị cắt. Nếu các bài sau vượt giới hạn, cần thiết kế phiên bản chia đoạn chung mới và lập lại cả hai chỉ mục.

ASR và OCR có hai ma trận riêng, mỗi ma trận `(50, 384)`. Mỗi hàng giữ cùng `segment_id` với TF-IDF. Nguồn thiếu được giữ vector 0; đoạn thiếu cả hai nguồn bị loại như TF-IDF. Điểm là cosine; ở chế độ kết hợp:

```text
score = 0.5 * score_speech + 0.5 * score_slide
```

Không chia lại trọng số khi thiếu nguồn. Bộ lọc trùng dùng chung [retrieval_pilot.json](config/retrieval_pilot.json) và `src/retrieval_common.py`: loại cửa sổ chồng lấn theo giao thời gian/độ dài đoạn ngắn hơn ≥ 0.3; gộp cùng lần xuất hiện slide khi dùng `slide`, hoặc khi OCR đóng góp lớn hơn trong `both`. Không gộp lần quay lại slide có ID trạng thái khác. Chưa chỉnh tham số theo kết quả thử.

## 4. Kết quả đã đo và giới hạn

Chạy đúng [12 truy vấn smoke đã cố định từ bước 6.1](data/pilots/queries_smoke.json): 6 từ khóa, 6 diễn đạt lại, tổng 36 lượt cho ba chế độ. Các câu chưa có nhãn đáp án; không thay thế 20 câu development do nhóm gán nhãn ở bước 8.

| Quan sát | TF-IDF | E5 |
| --- | --- | --- |
| `Spotify`, kết hợp | Đầu tiên 900–930 giây | Đầu tiên 900–930 giây |
| Câu diễn đạt lại về nền tảng nghe nhạc, kết hợp | 940–970 giây | 900–930 giây |
| `HTML5 JavaScript`, kết hợp | 740–770 giây | 740–770 giây |
| Câu hỏi đưa nội dung qua mạng, kết hợp | 40–70 giây, slide Nội dung | 380–410 giây, phần thiết bị; vẫn chưa trúng phần truyền tải |
| `MPEG-DASH`, chỉ slide | 780–810 giây | 520–550 giây, xếp lên phần khác chủ đề |

Đây là quan sát từ thứ hạng và bằng chứng hiện có, chưa được nhóm chấm đáp án độc lập. **Chưa thể kết luận E5 tốt hơn TF-IDF trên toàn bộ dữ liệu.** E5 có 36/36 lượt không rỗng, TF-IDF có 33/36; số này không phải tỷ lệ đúng. Ngay chuỗi vô nghĩa `zzqvxyzzqvunseenlexeme` vẫn trả kết quả E5 với điểm kết hợp khoảng 0.802; xem [diagnostic_probes.json](results/embeddings/E5-v01-001/diagnostic_probes.json).

Cosine không phải xác suất đúng; 0.8 không có nghĩa đúng 80%, cũng không so ngang với 0.8 của TF-IDF. [FAQ của tác giả E5](https://huggingface.co/intfloat/multilingual-e5-small#faq) giải thích điểm cosine thường cao do cách huấn luyện. Hiện chưa có bộ nhãn để chọn ngưỡng từ chối truy vấn; không đặt ngưỡng bằng một vài ví dụ vừa xem.

Thời gian một lượt CPU đã đo: tạo chỉ mục **16.355 giây**, gồm nạp/kiểm tra mô hình 11.298 giây, mã hóa ASR 1.456 giây và OCR 3.430 giây. Lượt đánh giá nạp mô hình/chỉ mục khoảng 7.081 giây; sau làm nóng, 36 lượt truy vấn có p50 **16.700 ms**, p95 **21.180 ms**. Các phạm vi nạp/import khác nhau và chỉ đo một lượt; chưa là benchmark tốc độ nhiều lần hoặc phép so sánh thời gian nạp công bằng với TF-IDF.

Đã kiểm chứng kỹ thuật:

- 26 kiểm thử qua: 8 ghép đoạn, 8 TF-IDF, 8 cơ chế E5 và 2 helper mã hóa. Kiểm thử cơ chế dùng encoder giả lập; kiểm tra mô hình thật được lưu riêng.
- Đối chiếu 1.800 điểm chưa lọc với cosine tính độc lập bằng sklearn float64; chuẩn L2, ID đoạn, dữ liệu nguồn và kết quả nạp lại đều qua.
- So sánh 3 vector thật (ASR, OCR dài và truy vấn) với SentenceTransformer trên cùng mô hình/prefix: sai lệch tuyệt đối lớn nhất 0.0 trong phép kiểm tra này.
- Nạp/tìm không mã hóa lại passage; truy vấn rỗng trả rỗng, truy vấn quá dài bị từ chối. Cả 36 lượt TF-IDF giữ nguyên kết quả baseline.
- 905 liên kết cục bộ của trang tồn tại; cú pháp JavaScript và 5 trường hợp phát/nhảy/dừng giả lập qua. Chưa kiểm tra giải mã/phát video thật trong trình duyệt.

Bằng chứng: [validation.json](results/embeddings/E5-v01-001/validation.json), [test_checks.json](results/embeddings/E5-v01-001/test_checks.json), [page_checks.json](results/embeddings/E5-v01-001/page_checks.json). Những phép kiểm tra này xác nhận triển khai, không đo độ chính xác ASR/OCR hoặc Success@5/MRR của retrieval.

## 5. Lưu phiên bản và làm tiếp

Chỉ mục gồm `speech_vectors.npy`, `slide_vectors.npy`, `segments.json`, `token_audit.json`, `config.json`, `metadata.json`. Metadata ghi hash corpus/nguồn, mã triển khai, mô hình, tokenizer và từng artifact. Khi thay mã xử lý, môi trường, corpus hoặc mô hình, chương trình yêu cầu tạo phiên bản chỉ mục mới. Nếu chuyển cache mô hình sang ổ khác, truyền `--model-dir` tới thư mục có cùng các file/hash.

Không ghi đè thư mục `001` hoặc bản sao trong `results/experiments/`. Ví dụ lệnh cho một lượt tiếp theo:

```powershell
.\.venv\Scripts\python.exe src/semantic_retriever.py build --video-ids v01 --index-dir index/embeddings/E5-v01-002
.\.venv\Scripts\python.exe src/review_semantic.py --index-dir index/embeddings/E5-v01-002 --output-dir results/embeddings/E5-v01-002
```

`002` là ví dụ, chưa được tạo. Công cụ đối chiếu kiểm tra lại cùng corpus, thứ tự đoạn và chính sách với TF-IDF; khi thay corpus phải truyền thêm `--tfidf-index-dir` và `--tfidf-results` tới chỉ mục/kết quả TF-IDF tương ứng. Khi tìm trên phiên bản mới, truyền `--index-dir`; mặc định CLI vẫn là `001`.

Giữ cache trọng số ở D hoặc sao lưu riêng: hồ sơ lưu hash mô hình, không sao chép trọng số lớn. Mọi lần thử tiếp theo phải có ID mới, lưu bằng `src/record_experiment.py --spec ...`, ghi vào [NHAT_KY_CAI_TIEN.md](NHAT_KY_CAI_TIEN.md) và cập nhật [TIEN_DO_DO_AN.md](TIEN_DO_DO_AN.md). Bước tiếp theo là **7: giao diện nhập truy vấn, chọn phương pháp và phát video**. Kế hoạch cải thiện ASR vẫn chưa chạy; nếu chấp nhận ASR/OCR mới, phải tạo lại corpus và cả hai chỉ mục.
