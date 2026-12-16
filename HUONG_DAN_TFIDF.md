# Bước 6.1 — TF-IDF + cosine trên v01

Đã hoàn thành bản TF-IDF đầu tiên cho `v01`, ID thực nghiệm **`TFIDF-v01-001`**. Chỉ mục dùng corpus bước 5 đang có; ASR vẫn là Whisper small còn lỗi từ, OCR là bản Paddle + Tesseract. Không có lần cải thiện ASR mới trong bước này.

## 1. File để xem và chạy

- [Trang đối chiếu 12 truy vấn × 3 chế độ](results/tfidf/TFIDF-v01-001/review.html): kết quả, điểm, chữ trùng, ảnh và nút phát video.
- [Kết quả đầy đủ](results/tfidf/TFIDF-v01-001/predictions.json), [tổng hợp](results/tfidf/TFIDF-v01-001/summary.json), [kiểm tra](results/tfidf/TFIDF-v01-001/validation.json).
- `src/tfidf_retriever.py`: tạo/nạp chỉ mục và tìm kiếm.
- `src/retrieval_common.py`: quy tắc xếp hạng, lọc đoạn chồng lấn/lặp slide để E5 dùng lại ở bước 6.2.
- `src/review_tfidf.py`: chạy truy vấn thử, kiểm tra lại công thức bằng tính toán độc lập và tạo trang xem.
- `index/tfidf/TFIDF-v01-001/`: chỉ mục phiên bản đầu tiên.
- [NHAT_KY_CAI_TIEN.md](NHAT_KY_CAI_TIEN.md): quyết định, kết quả và giới hạn; hồ sơ bảo quản ở `results/experiments/TFIDF-v01-001/`.

Trang đối chiếu là kết quả đã chạy sẵn. Để nhập truy vấn mới, dùng CLI hoặc Python bên dưới; giao diện tìm kiếm tổng thể thuộc bước 7.

## 2. Cấu hình đã chốt cho baseline

| Thành phần | Giá trị |
| --- | --- |
| Corpus | `processed/segments/v01.json`, 51 cửa sổ; bỏ tài liệu outro rỗng, lập chỉ mục 50 đoạn |
| Chuẩn hóa chung | Unicode NFC và khoảng trắng, giữ nguyên chữ nhận dạng |
| Token | Regex Unicode `(?u)\b\w+\b`, chuyển chữ thường, giữ dấu, không dùng stopword |
| Ngram | Unigram + bigram `(1,2)` |
| TF-IDF | TF là số lần xuất hiện; IDF có smoothing; chuẩn hóa L2; `min_df=1`, `max_df=1.0` |
| Chỉ mục ASR | Ma trận `(50,1923)` |
| Chỉ mục OCR | Ma trận `(50,1178)` |
| Kết hợp | `0.5 × cosine_ASR + 0.5 × cosine_OCR` |
| Khi một nguồn rỗng/không có từ trùng | Điểm nguồn đó là 0; không tự tăng trọng số nguồn còn lại |

Đơn vị token ở đây là chuỗi chữ/số theo regex. Với tiếng Việt, `dữ` và `liệu` là hai unigram, `dữ liệu` là một bigram; chưa dùng bộ tách từ tiếng Việt chuyên biệt. Truy vấn và tài liệu đi qua cùng chuẩn hóa/tokenizer. Không bỏ dấu nên `du lieu` khác `dữ liệu`.

Từ vựng và IDF được fit riêng một lần trên toàn bộ 50 hàng của mỗi nguồn, giữ cùng thứ tự ID; hàng rỗng là vector 0. Khi tìm kiếm chỉ gọi `transform`, không fit lại theo truy vấn. Cấu hình đầy đủ ở `config/tfidf_pilot.json` và chính sách xếp hạng ở `config/retrieval_pilot.json`. Cách dùng ngram, IDF và L2 theo [tài liệu TfidfVectorizer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html).

Với N tài liệu, bộ kiểm tra độc lập tính:

```text
idf(t) = ln((N + 1) / (df(t) + 1)) + 1
v(t,d) = count(t,d) × idf(t)
v được chuẩn hóa L2; cosine(q,d) là tích vô hướng của hai vector đã chuẩn hóa.
```

Đây là [cosine similarity](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html), không phải xác suất nội dung đúng hay điểm dùng chung để so giá trị tuyệt đối với E5.

## 3. Lọc kết quả trùng

Sau khi sắp theo điểm giảm dần, lần lượt giữ kết quả và lọc:

1. Hai đoạn cùng video có `thời lượng giao / thời lượng đoạn ngắn hơn >= 0.3`.
2. Cùng một lần xuất hiện slide (`state_id`) khi tìm bằng slide; với chế độ kết hợp chỉ gộp theo slide khi phần đóng góp OCR chiếm ưu thế ở cả hai kết quả.

Với cửa sổ 30 giây/dịch 20 giây, hai cửa sổ liền nhau giao khoảng 1/3 nên thường chỉ giữ cửa sổ điểm cao hơn. Nhiều cửa sổ trên cùng slide dài cũng không chiếm hết top 5 khi OCR là bằng chứng chính.

Không gộp hai lần quay lại slide theo chữ giống nhau nếu `state_id` khác. Khi lời nói là nguồn chiếm ưu thế, các phần giải thích khác nhau trên cùng slide vẫn có thể được giữ. Chính sách này mang tính baseline và có thể lọc bớt một số đoạn liên quan; cần đánh giá bằng nhãn đáp án sau này. E5 phải dùng cùng chính sách khi so sánh.

Không trả kết quả điểm 0 để lấp đủ top 5. Do đó có thể nhận ít hơn 5 hoặc danh sách rỗng. Dùng `--raw` để xem xếp hạng trước khi lọc.

## 4. Chạy truy vấn mới

Mở PowerShell tại thư mục gốc `Do An`:

```powershell
.\.venv\Scripts\python.exe src/tfidf_retriever.py search --query "Spotify" --mode both --top-k 5
.\.venv\Scripts\python.exe src/tfidf_retriever.py search --query "multimedia" --mode speech --top-k 5
.\.venv\Scripts\python.exe src/tfidf_retriever.py search --query "multimedia" --mode slide --top-k 5
.\.venv\Scripts\python.exe src/tfidf_retriever.py search --query "Làm thế nào đưa nội dung đa phương tiện qua mạng?" --mode both --top-k 5

# Xem cả các đoạn lặp/chồng lấn để kiểm tra xếp hạng gốc
.\.venv\Scripts\python.exe src/tfidf_retriever.py search --query "Spotify" --mode both --top-k 10 --raw
```

Tên chế độ tìm kiếm là `speech`, `slide`, `both`; hàm đọc dữ liệu bước 5 dùng tên trường `asr`/`ocr`, còn API tìm kiếm dùng tên ở checklist bước 6.

Trong Python khi viết mô-đun khác ở `src/`:

```python
from tfidf_retriever import TFIDFRetriever

retriever = TFIDFRetriever()  # nạp một lần rồi tái sử dụng
results = retriever.search("Spotify", mode="both", top_k=5)
for result in results:
    print(result["segment_id"], result["start"], result["end"], result["score"])
```

Mỗi kết quả có `segment_id`, `video_id`, `start`, `end`, `score`, `score_speech`, `score_slide`, `asr_text`, `ocr_text`, `thumbnail`, tên/đường dẫn video, bằng chứng nguồn, `corpus_id`, `index_id`. `matched_terms` liệt kê các unigram/bigram đóng góp cao để giải thích vì sao có từ trùng. Hai điểm thành phần vẫn được cung cấp để đối chiếu ngay cả khi chỉ tìm một nguồn; chỉ `score` quyết định thứ hạng của chế độ đã chọn.

## 5. Các kết quả quan sát được

Đã cố định [12 truy vấn smoke](data/pilots/queries_smoke.json) trước khi xem kết quả: 6 từ khóa, 6 câu diễn đạt lại. Bộ này do trợ lý soạn, chưa có nhãn đáp án, không thay thế 20 truy vấn development do nhóm gán nhãn ở bước 8.

| Truy vấn | Quan sát từ lần chạy đầu |
| --- | --- |
| `multimedia` | ASR không có từ trùng; OCR/kết hợp trả đầu tiên đoạn 120–150 giây |
| `Capture devices` | ASR không có từ trùng; OCR/kết hợp trả đoạn 380–410 giây |
| `Spotify` | Cả ba chế độ trả đầu tiên đoạn 900–930 giây; bộ lọc giữ 1 kết quả |
| `HTML5 JavaScript` | ASR không có từ trùng; OCR/kết hợp trả đoạn 740–770 giây |
| “Làm thế nào đưa nội dung đa phương tiện qua mạng?” | Kết hợp xếp slide Nội dung 40–70 giây trước phần truyền tải; cho thấy hạn chế của trùng từ chung |
| “Nền tảng nghe nhạc trực tuyến…” | Kết hợp xếp đoạn Spotify 940–970 giây đầu tiên |

Các quan sát này dựa trên văn bản/ảnh và thứ hạng đang có, chưa phải chấm đáp án video độc lập. TF-IDF không hiểu đồng nghĩa như một mô hình ngữ nghĩa; truy vấn chỉ có thuật ngữ bị ASR nhận sai có thể không khớp nguồn lời nói. OCR giúp bổ sung bằng chứng, nhưng chưa bảo đảm mọi truy vấn diễn đạt lại đúng.

Có **33/36 lượt truy vấn–chế độ trả ít nhất một kết quả**. Đây là số phản hồi không rỗng, **không phải tỷ lệ đúng**. Ba lượt rỗng là `multimedia`, `Capture devices`, `HTML5 JavaScript` ở chế độ `speech`. Chưa tính Success@5 hoặc MRR.

Lượt chạy hiện tại ghi: fit khoảng 0.027 giây, tạo chỉ mục khoảng 0.228 giây; nạp khoảng 61.590 ms; trung vị truy vấn sau nạp khoảng 4.306 ms trên 36 lượt. Các số này chưa gồm import Python/thư viện, truy vấn đã được làm nóng bởi kiểm tra trước đó và chưa là benchmark lặp nhiều lần.

## 6. Lưu chỉ mục, kiểm tra và chạy lại

Thư mục chỉ mục chứa `vectorizers.joblib`, `speech_matrix.npz`, `slide_matrix.npz`, `segments.json`, `config.json`, `metadata.json`. Metadata ghi phiên bản thư viện, hash mã xử lý, hash corpus và hash từng artifact. Khi nạp, chương trình từ chối nguồn/corpus hoặc mã xử lý đã thay đổi; cần tạo chỉ mục phiên bản mới. Chỉ nạp file joblib do dự án tạo; [scikit-learn yêu cầu cùng phiên bản môi trường khi nạp mô hình đã lưu](https://scikit-learn.org/stable/model_persistence.html).

Không ghi đè thư mục phiên bản cũ. Khi thay cấu hình hoặc corpus, chọn ID mới, ví dụ:

```powershell
.\.venv\Scripts\python.exe src/tfidf_retriever.py build --video-ids v01 --index-dir index/tfidf/TFIDF-v01-002
.\.venv\Scripts\python.exe src/review_tfidf.py --index-dir index/tfidf/TFIDF-v01-002 --output-dir results/tfidf/TFIDF-v01-002
```

ID `002` ở trên là ví dụ cho lần chạy tiếp theo, chưa được tạo trong bước này. Muốn tìm trên bản đó phải truyền `--index-dir` tương ứng; mặc định CLI/Python hiện là bản `001`.

Đã kiểm tra:

- 16 kiểm thử qua: 8 ghép đoạn và 8 TF-IDF; gồm nguồn thiếu, dấu/Unicode, không fit lại khi tìm, lưu/nạp, phát hiện artifact/corpus thay đổi và lọc trùng.
- Tự tính lại toàn bộ IDF/ma trận bằng Counter + NumPy và đối chiếu 1.020 điểm xếp hạng chưa lọc trên 12 × 3 lượt.
- Nạp lại chỉ mục cho kết quả giống hệt; ID, mốc, ảnh và chữ khớp nguồn; truy vấn rỗng/ngoài từ vựng trả danh sách rỗng.
- 639 liên kết cục bộ trên trang xem tồn tại; JavaScript qua kiểm tra cú pháp và sự kiện phát/nhảy/dừng bằng trình phát giả lập. Chưa phát thử video trực tiếp trong trình duyệt hoặc được người dùng chấm kết quả ở trang mới.

Lệnh kiểm thử:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
Start-Process -FilePath "results/tfidf/TFIDF-v01-001/review.html"
```

Hồ sơ `TFIDF-v01-001` giữ cấu hình, chỉ mục, bộ truy vấn, kết quả và mã xử lý. Nếu sau này cải thiện ASR/OCR, phải tạo lại corpus và cả hai chỉ mục trên cùng phiên bản dữ liệu. Cập nhật 06/12/2026: bước 6.2–6.3 đã hoàn thành với E5 trên cùng ID đoạn, truy vấn smoke và chính sách xếp hạng; xem [HUONG_DAN_E5.md](HUONG_DAN_E5.md) và [trang so sánh](results/embeddings/E5-v01-001/review.html). Bản TF-IDF và hồ sơ baseline cũ được giữ nguyên; bước tiếp theo là ứng dụng ở mục 7.
