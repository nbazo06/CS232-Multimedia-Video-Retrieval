# Tìm kiếm nội dung trong video bài giảng bằng lời giảng và chữ trên slide

**Đồ án môn CS232 – Tính toán đa phương tiện**
Nhóm: [điền họ tên và MSSV]

> Bản nháp. Các ô ghi **[CHỜ KẾT QUẢ]** được điền sau khi chạy `src/evaluate.py --eval-id EVAL-pilot4-001` (và bản đánh giá trên tập test). Số liệu khác lấy từ hồ sơ thực nghiệm trong repo.

---

## 1. Giới thiệu

### 1.1. Bài toán

Sinh viên thường cần tìm lại một đoạn giảng cụ thể trong video dài 15–25 phút, ví dụ "MPEG-DASH là gì" hay "vì sao cần làm sạch dữ liệu". Tua thủ công tốn thời gian, còn tiêu đề video quá chung để tìm.

Đồ án xây dựng hệ thống: **nhập câu hỏi → trả về tối đa 5 đoạn video liên quan → hiện lời giảng, chữ slide, ảnh slide làm bằng chứng → bấm để phát video đúng mốc**.

Đầu vào là dữ liệu đa phương tiện: âm thanh (lời giảng), hình ảnh (slide trong khung hình) và thời gian. Hệ thống chuyển cả hai kênh về văn bản có mốc thời gian rồi tìm kiếm trên văn bản đó.

### 1.2. Câu hỏi nghiên cứu

1. Tìm theo từ vựng (TF-IDF) và theo ngữ nghĩa (Multilingual E5) khác nhau thế nào trên video bài giảng tiếng Việt?
2. Lời giảng, chữ slide hay kết hợp cả hai cho kết quả tốt hơn?
3. Lỗi nhận dạng giọng nói và chữ ảnh hưởng đến tìm kiếm ra sao?

### 1.3. Đóng góp

- Pipeline đầy đủ từ video thô đến demo tìm kiếm và phát video, chạy trên CPU.
- Cách kết hợp PaddleOCR với Tesseract theo từng dòng chữ để giữ dấu tiếng Việt.
- So sánh 2 phương pháp × 3 nguồn trên cùng dữ liệu, cùng cách chia đoạn và cùng quy tắc xếp hạng.
- Bộ câu hỏi có nhãn thời gian do nhóm xác nhận chéo, và quy trình đánh giá được chốt trước khi chạy.

## 2. Cơ sở lý thuyết

### 2.1. Nhận dạng giọng nói (ASR) với Whisper

Whisper là mô hình encoder–decoder Transformer, huấn luyện trên khoảng 680.000 giờ âm thanh đa ngôn ngữ. Âm thanh 16 kHz được chuyển thành log-Mel spectrogram 80 kênh, cắt theo cửa sổ 30 giây. Decoder sinh văn bản kèm mốc thời gian. Đồ án dùng bản *small* (244 triệu tham số) qua Faster-Whisper (CTranslate2, lượng tử hóa int8) để chạy trên CPU, có:

- **VAD** (phát hiện tiếng nói) để bỏ khoảng lặng, giảm câu "ảo" khi không có tiếng.
- **Word timestamps** để biết mốc của từng từ, phục vụ ghép đúng lời nói vào cửa sổ 30 giây.
- **Beam search** kích thước 5.

Chất lượng đo bằng WER (Word Error Rate): WER = (S + D + I) / N, với S, D, I là số từ bị thay, xóa, chèn khi so với bản chép tay có N từ. Với tiếng Việt, đồ án tính trên âm tiết (đơn vị cách nhau bởi khoảng trắng).

### 2.2. Nhận dạng chữ (OCR)

OCR hiện đại gồm hai bước: **phát hiện vùng chữ** (trả về đa giác bao từng dòng) và **nhận dạng chữ** trong từng vùng. PaddleOCR (PP-OCRv5) dùng mạng phát hiện kiểu DB và mạng nhận dạng có bộ từ điển ký tự cố định. Tesseract 5 dùng LSTM nhận dạng theo dòng, có mô hình riêng cho tiếng Việt (`vie`).

### 2.3. Phát hiện chuyển slide

Lấy mẫu 1 khung hình/giây, so sánh các khung liên tiếp; các khung giống nhau đủ lâu được gom thành một *trạng thái slide*. Mỗi trạng thái có khoảng thời gian và một ảnh đại diện rõ nhất. Chỉ chạy OCR trên ảnh đại diện nên nhanh hơn nhiều so với chạy trên mọi khung.

### 2.4. TF-IDF và độ tương đồng cosine

Mỗi đoạn văn bản d được biểu diễn bằng vector có trọng số

  tfidf(t, d) = tf(t, d) × idf(t), với idf(t) = ln((1 + N) / (1 + df(t))) + 1

N là số đoạn, df(t) là số đoạn chứa từ t. Từ xuất hiện ở ít đoạn có trọng số cao. Vector được chuẩn hóa L2, và độ liên quan giữa truy vấn q và đoạn d là

  cos(q, d) = (q · d) / (‖q‖ ‖d‖)

TF-IDF chỉ khớp đúng từ: nếu câu hỏi dùng "multimedia" mà ASR ghi "beauty media" thì điểm bằng 0.

### 2.5. Embedding ngữ nghĩa Multilingual E5

E5 (EmbEddings from bidirEctional Encoder rEpresentations) là mô hình Transformer huấn luyện bằng học tương phản trên các cặp (câu hỏi, đoạn văn) lớn, đa ngôn ngữ. Bản *multilingual-e5-small* cho vector 384 chiều. Quy ước của mô hình: thêm tiền tố `query: ` cho câu hỏi và `passage: ` cho đoạn văn, lấy trung bình các vector token (mean pooling) rồi chuẩn hóa L2. Hai câu cùng nghĩa nhưng khác từ vẫn có vector gần nhau, nên E5 phù hợp với câu hỏi diễn đạt lại.

### 2.6. Chỉ số đánh giá

- **Success@k:** tỉ lệ câu hỏi có ít nhất một kết quả đúng trong k kết quả đầu.
- **MRR@10:** trung bình 1/hạng của kết quả đúng đầu tiên trong 10 kết quả đầu (0 nếu không có).
- **Độ đúng mốc phát:** điểm bắt đầu phát có rơi vào khoảng đáp án hay không.
- **Thời gian truy vấn:** đo sau khi đã nạp mô hình và chỉ mục.

## 3. Thiết kế hệ thống

```
Video ──► Âm thanh 16 kHz ──► Whisper small ──► lời giảng + mốc từng từ ─┐
  │                                                                        ├─► Ghép theo cửa sổ 30 s / dịch 20 s ─► 230 đoạn
  └──► 1 khung/giây ──► gom trạng thái slide ──► Paddle + Tesseract ──► chữ slide ─┘
                                                                                     │
                     ┌────────────── Chỉ mục TF-IDF (lời nói | slide) ◄──────────────┤
                     └────────────── Chỉ mục E5 (lời nói | slide)     ◄──────────────┘
Câu hỏi ──► cosine trên nguồn đã chọn ──► kết hợp 0,5/0,5 ──► lọc trùng ──► top 5 ──► Streamlit + phát video
```

### 3.1. Trích lời giảng

Âm thanh được tách bằng FFmpeg (mono, 16 kHz, PCM 16 bit) và nhận dạng toàn bài. Kết quả lưu dạng JSON với mốc câu và mốc từng từ, kèm bản TXT và SRT để đối chiếu. Video v01 (1.009 giây) cho 385 câu, 3.024 từ, suy luận 438,7 giây trên CPU 4 luồng (nhanh hơn thời gian thực khoảng 2,3 lần).

### 3.2. Trích chữ slide

- Lấy 1.010 khung 1920×1080 cho v01, gom thành 22 trạng thái (17 slide, 5 cảnh ngoài bài giảng).
- Thử OCR trên nguyên khung và trên vùng cắt: chọn **nguyên khung** để giữ tiêu đề và nhãn sát mép.
- PaddleOCR nhận tiếng Anh tốt nhưng mất dấu tiếng Việt. Kiểm tra cho thấy từ điển `latin_PP-OCRv5_mobile_rec` thiếu toàn bộ 90 ký tự trong dải U+1EA0–U+1EF9 (ạ, ả, ấ…).
- Giải pháp: giữ vùng chữ do Paddle phát hiện, cho Tesseract `vie+eng` đọc lại từng vùng, chọn kết quả Tesseract khi độ tin cậy ≥ 0,5, có ít nhất 4 chữ cái và có ký tự đặc trưng tiếng Việt.

| Phương án (10 ảnh thử) | Cụm Việt đúng | Cụm Anh đúng |
|---|---:|---:|
| PaddleOCR | 1/10 | 10/10 |
| Tesseract toàn ảnh | 8/10 | 8/10 |
| **Paddle + Tesseract theo dòng** | **8/10** | **10/10** |

### 3.3. Ghép đoạn tìm kiếm

Mỗi video được chia thành cửa sổ 30 giây, dịch 20 giây (hai cửa sổ liền nhau chồng 10 giây để nội dung nằm ở biên không bị cắt đôi). Một từ ASR thuộc cửa sổ nếu mốc của nó giao với cửa sổ; chữ của mọi trạng thái slide giao với cửa sổ được gộp lại, bỏ dòng lặp. Mỗi đoạn giữ liên kết ngược về câu ASR, dòng OCR và ảnh nguồn.

Kết quả: 231 cửa sổ, 230 đoạn có chữ (v01: 50, v02: 68, v03: 50, v04: 62). Một đoạn outro không có chữ được bỏ khỏi chỉ mục.

### 3.4. Hai phương pháp tìm kiếm

| | TF-IDF | Multilingual E5 |
|---|---|---|
| Biểu diễn | Vector thưa, unigram + bigram, giữ dấu | Vector dày 384 chiều |
| Lời nói / slide | Hai vectorizer riêng, ma trận (230, 6.478) / (230, 3.178) | Hai ma trận (230, 384) |
| Truy vấn | Chỉ `transform`, không học lại | Mã hóa với tiền tố `query:` |
| Giới hạn | Phải trùng từ | Tối đa 512 token; đoạn dài nhất 145 token lời nói, 486 token slide, không phải cắt |

**Kết hợp nguồn:** điểm = 0,5 × cos(lời nói) + 0,5 × cos(slide). Đoạn thiếu một nguồn chỉ nhận điểm từ nguồn còn lại.

**Lọc trùng:** sau khi sắp theo điểm, bỏ đoạn giao ≥ 30% với đoạn đã chọn trong cùng video, và gộp các đoạn mà điểm chủ yếu đến từ cùng một trạng thái slide. Nhờ vậy một slide không chiếm hết top 5.

### 3.5. Demo

Ứng dụng Streamlit: ô nhập câu hỏi, chọn phương pháp và nguồn, hiện tối đa 5 kết quả với ảnh, mốc thời gian, trích đoạn. Bấm "Phát đoạn" để phát video từ 2 giây trước đầu đoạn. Có các tab xem đầy đủ lời giảng, chữ slide, ảnh slide và điểm số.

## 4. Dữ liệu

### 4.1. Video

| Mã | Bài giảng | Thời lượng |
|---|---|---:|
| v01 | Tổng quan về Multimedia và ứng dụng (môn CS232) | 16:49 |
| v02 | Tự học Machine Learning 1.1 – Các khái niệm cơ bản (Thân Quang Khoát) | 22:33 |
| v03 | Tự học Machine Learning 2.1 – Tiền xử lý dữ liệu | 16:22 |
| v04 | Tự học Machine Learning 3.1 – Hồi quy tuyến tính | 20:26 |

Lời giảng tiếng Việt; slide v01 tiếng Việt và Anh, v02–v04 chủ yếu tiếng Anh. Nhóm đối chiếu thủ công 131 trang PDF với video: 38 khoảng trang xuất hiện trong video, 93 trang không xuất hiện.

**[CHỜ KẾT QUẢ – nếu mở rộng]** Bổ sung v05–v10 (K-means, KNN, Random forest, SVM, Đánh giá mô hình, Mạng nơ-ron) từ cùng khóa học.

### 4.2. Bộ câu hỏi development

20 câu, mỗi câu có khoảng thời gian đáp án trong video gốc:

- 10 câu từ khóa (ví dụ "MPEG-DASH") và 10 câu diễn đạt lại (ví dụ "Nội dung đa phương tiện được truyền qua mạng tới người dùng bằng cách nào?").
- Phân bố 8/4/4/4 câu cho v01/v02/v03/v04.
- Nguồn bằng chứng: 17 câu có cả lời nói và slide, 3 câu chỉ có trên slide.
- Mỗi thành viên xác nhận 10 câu và kiểm tra chéo 10 câu của người kia.
- 5 câu có khoảng đáp án dài hơn 5 phút (câu hỏi tổng quan), được phân tích riêng.

### 4.3. Chất lượng nhận dạng

| Nguồn | Cách đo | Kết quả |
|---|---|---|
| ASR Whisper Small | 40 đoạn × 20 giây, 5 đoạn mỗi video | **WER 24,83%**, CER 19,86% |
| OCR | Cụm từ đúng trên 10 ảnh v01 | Việt 8/10, Anh 10/10 |

Nhóm đối chiếu văn bản ASR trích theo mốc từ kết quả nhận dạng toàn bài với bản chép tham chiếu. Sau khi chuẩn hóa Unicode, chuyển về chữ thường và bỏ dấu câu, nhóm giữ dấu tiếng Việt và tách đơn vị theo khoảng trắng. Trong 2.014 đơn vị tham chiếu, nhóm ghi nhận 255 lỗi thay thế, 123 lỗi xóa và 122 lỗi chèn. WER gộp bằng 500/2.014, tương đương 24,83%.

| Phạm vi | Số đoạn | Lỗi / đơn vị tham chiếu | WER | CER |
|---|---:|---:|---:|---:|
| v01 | 5 | 36/301 | 11,96% | 9,15% |
| v02 | 5 | 46/313 | 14,70% | 9,85% |
| v03 | 5 | 79/319 | 24,76% | 21,44% |
| v04 | 5 | 57/282 | 20,21% | 16,91% |
| v05 | 5 | 67/182 | 36,81% | 31,38% |
| v06 | 5 | 67/201 | 33,33% | 27,08% |
| v07 | 5 | 65/177 | 36,72% | 28,87% |
| v08 | 5 | 83/239 | 34,73% | 27,33% |
| v01–v02 | 10 | 82/614 | 13,36% | 9,51% |
| v03–v08 | 30 | 418/1400 | 29,86% | 24,59% |

Mười đoạn v01–v02 được tạo tham chiếu bằng cách sửa bản nhận dạng của Small, có thể thiên về mô hình này. Với 30 đoạn còn lại, hai thành viên cùng nghe chép trên trang ẩn văn bản ASR. Vì cách tạo tham chiếu và nội dung bài khác nhau, chênh lệch giữa hai nhóm không cho biết mô hình đã cải thiện hay suy giảm. Chỉ số phản ánh 40 đoạn mẫu. Chưa đo Medium trên cùng 40 đoạn.

Lỗi ASR điển hình là thuật ngữ tiếng Anh: "multimedia" thành "beauty media", "Machine Learning" thành "Machine Link"; và nhầm phụ âm đầu: "dữ liệu" thành "giữ liệu", "môn học" thành "môn hồng".

## 5. Thực nghiệm và kết quả

### 5.1. Quy trình đánh giá

Quy tắc chấm được chốt trong `config/eval_pilot.json` trước khi chạy. Một kết quả đúng khi cùng video với đáp án và phần giao chiếm ít nhất 50% khoảng ngắn hơn. Mỗi câu lấy 10 kết quả (có lọc trùng), tính Success@1, Success@5, MRR@10, độ đúng mốc phát và khoảng tin cậy 95% bằng bootstrap trên câu hỏi.

### 5.2. Kết quả trên bộ development (EVAL-pilot4-001, 16/12/2026)

Chạy trên đúng dữ liệu và hai chỉ mục pilot4 của nhóm (230 đoạn, 4 video), 20 câu đã xác nhận chéo. Khoảng tin cậy 95% bootstrap trong ngoặc.

| Phương pháp | Nguồn | Success@1 | Success@5 | MRR@10 | Phát đúng mốc* |
|---|---|---:|---:|---:|---:|
| TF-IDF | Lời nói | 0,60 | 0,80 (0,60–0,95) | 0,68 (0,50–0,86) | 76% |
| TF-IDF | Slide | 0,60 | 0,80 (0,60–0,95) | 0,70 (0,52–0,86) | 100% |
| TF-IDF | Kết hợp | 0,70 | **0,95** (0,85–1,00) | 0,83 (0,71–0,95) | 80% |
| E5 | Lời nói | 0,50 | 0,85 (0,70–1,00) | 0,62 (0,45–0,80) | 89% |
| E5 | Slide | 0,65 | 0,80 (0,60–0,95) | 0,72 (0,54–0,89) | 100% |
| E5 | Kết hợp | **0,80** | 0,85 (0,70–1,00) | **0,84** (0,68–0,96) | 100% |

\* Tỉ lệ câu có kết quả đúng đầu tiên mà điểm phát rơi vào [đầu đáp án − 5 giây, cuối đáp án).

Theo loại câu (Success@5 / MRR@10):

| Phương pháp | Nguồn | Câu từ khóa (10) | Câu diễn đạt lại (10) |
|---|---|---:|---:|
| TF-IDF | Lời nói | 0,60 / 0,48 | 1,00 / 0,88 |
| TF-IDF | Slide | 1,00 / 0,95 | 0,60 / 0,44 |
| TF-IDF | Kết hợp | 1,00 / 1,00 | 0,90 / 0,67 |
| E5 | Lời nói | 0,70 / 0,51 | 1,00 / 0,74 |
| E5 | Slide | 0,90 / 0,85 | 0,70 / 0,59 |
| E5 | Kết hợp | 1,00 / 0,95 | 0,70 / 0,73 |

So sánh cặp trên cùng câu (chênh lệch reciprocal rank E5 − TF-IDF): lời nói −0,06 (−0,20 đến 0,07), slide +0,02 (−0,12 đến 0,14), kết hợp +0,01 (−0,10 đến 0,12). Cả ba khoảng đều chứa 0.

**Nhận xét:**

1. **Kết hợp hai nguồn tốt nhất ở cả hai phương pháp.** TF-IDF kết hợp tìm được đáp án trong top 5 cho 19/20 câu; E5 kết hợp đưa đáp án lên hạng 1 nhiều nhất (16/20 câu).
2. **Chưa thấy khác biệt có ý nghĩa giữa TF-IDF và E5** trên 20 câu: chênh lệch MRR nhỏ và khoảng tin cậy đều chứa 0. Cần tập test lớn hơn để kết luận.
3. **Câu từ khóa dựa vào slide, câu diễn đạt lại dựa vào lời nói.** Từ khóa như "MPEG-DASH", "Sampling" in trên slide nhưng ASR hay nghe sai thuật ngữ tiếng Anh, nên nguồn lời nói kém (TF-IDF Success@5 0,60). Câu diễn đạt lại bằng tiếng Việt khớp với lời giảng tiếng Việt hơn là slide chủ yếu tiếng Anh (Success@5 1,00 với lời nói, 0,60–0,70 với slide).
4. **E5 kết hợp yếu ở câu diễn đạt lại** (0,70 so với 1,00 khi chỉ dùng lời nói): điểm slide tiếng Anh kéo đoạn sai lên. Trọng số 0,5/0,5 chưa được tinh chỉnh.
5. **5 câu có đáp án dài hơn 5 phút** làm điểm khác đi ít; bỏ chúng thì E5 kết hợp đạt Success@5 0,93, MRR@10 0,91 trên 15 câu.
6. **Quy tắc chấm không làm đổi kết luận:** chấm theo "giao bất kỳ" hay "đoạn nằm ≥ 80% trong đáp án", thứ tự các cấu hình gần như giữ nguyên.

### 5.3. Thời gian

| Công đoạn | Thời gian |
|---|---:|
| ASR toàn bài v01 (CPU) | 438,7 s |
| Trích khung v01 | 99,1 s |
| OCR Paddle + Tesseract v01 | 199,4 s |
| Nạp hai chỉ mục và mô hình E5 | 7,6 s |
| Một truy vấn TF-IDF (trung vị / p95) | 4,7 / 7,7 ms |
| Một truy vấn E5 (trung vị / p95) | 14,4 / 16,8 ms |

Thời gian truy vấn đo khi máy đang chạy song song pipeline xử lý video khác, nên là giới hạn trên. E5 chậm hơn TF-IDF khoảng 3 lần vì phải mã hóa câu hỏi bằng Transformer, nhưng cả hai đều dưới 20 ms.

## 6. Phân tích lỗi

### 6.1. Kiểm tra trực tiếp demo Medium trên 8 bài

Hai thành viên dùng cả lời nói và chữ slide, chọn kết quả đầu tiên. Mốc dưới đây tính theo phút và giây, đã trừ 2 giây ngữ cảnh. Năm câu được chọn trước để thử giao diện.

| Lượt | Phương pháp và phạm vi | Câu hỏi | Dự kiến | Nhóm ghi | Nội dung | Ghi chú của nhóm |
|---|---|---|---|---|---|---|
| 1 | TF-IDF · Tất cả bài giảng | Ảnh hưởng của outlier tới K-means | v05 44:38 | v05 44:38 | Chưa đạt | sai đoạn, đúng phải là từ 41:38 |
| 2 | Lai TF-IDF + E5 (RRF) · Tất cả bài giảng | Điểm ở gần nên có ảnh hưởng lớn hơn điểm ở xa khi dự đoán như thế nào? | v06 64:38 | v06 64:38 | Đạt | chưa rõ |
| 3 | Multilingual E5 · Tất cả bài giảng | Information gain | v07 45:58 | v07 45:58 | Đạt | chưa rõ |
| 4 | Multilingual E5 · v08 | Khoảng cách giữa hai mặt biên được tính như thế nào? | v08 20:58 | v08 20:58 | Đạt | chưa rõ |
| 5 | Lai TF-IDF + E5 (RRF) · v05 | Vì sao thuật toán này không tìm được các cụm có hình dạng cong? | v05 61:38 | v05 24:38 | Chưa đạt | sai bài, đúng phải từ 61:00 |

Nhóm đánh dấu nội dung đạt 3/5, mốc phát đạt 5/5 và phát lại đạt 5/5. Khi đối chiếu độc lập với cấu hình dự kiến, 4/5 mốc ghi trên phiếu khớp. Mẫu này phục vụ kiểm tra thao tác, không dùng để ước lượng độ chính xác trên toàn bộ truy vấn.

- **Lượt 1** phát đúng 44:38 nhưng nhóm muốn nghe từ 41:38. Cả hai mốc đều nằm trong khoảng đáp án 41:34–45:20. Slide ở đoạn 41:40 giới thiệu ảnh hưởng của ngoại lệ, còn đoạn 44:40 minh họa bằng ví dụ. Cách chấm theo giao thời gian chấp nhận cả hai dù người học muốn nghe phần giải thích trước.
- **Lượt 5** vẫn ghi v05 nhưng lệch 37 phút so với dự kiến. Khi lọc v05, kiểm tra lại bằng Streamlit AppTest cho thấy RRF chọn 61:38 (cụm cong), còn E5 chọn 24:38 (sự hội tụ). Mốc trên phiếu trùng kết quả E5. Chưa xác định được phương pháp thực tế lúc nhóm bấm phát. AppTest kiểm tra lựa chọn của ứng dụng, không đo đồng hồ video trên trình duyệt.

### 6.2. Bảy câu cùng trượt Top 5 khi tìm toàn kho

Cả bảy đều là câu diễn đạt lại. Với hai nguồn kết hợp, cả ba phương pháp đều trượt Top 5 trên cả Small và Medium khi tìm toàn kho. Các mốc nhóm ghi đều giao với ít nhất một khoảng đáp án. Nhóm ghi “chưa rõ” ở cả bảy nguyên nhân. Bảng sau đối chiếu văn bản ASR, OCR và thứ hạng đã lưu của Medium. Cột cuối giả định người dùng chọn đúng bài. Các nhận định là giả thuyết phân tích, chưa có xác nhận về nguyên nhân.

| Câu | Bài và mốc nhóm ghi (phút:giây) | Dấu hiệu trong đoạn liên quan | Đối chiếu thứ hạng |
|---|---|---|---|
| test08 | v05 · 62:00–62:30 | “Thuật toán này” thiếu tên K-means. Slide có “curved clusters”. | RRF từ hạng 10 lên 1 khi lọc v05. |
| test19 | v06 · 55:00–55:30 | Câu hỏi dùng “cùng thang đo”. ASR có “chuẩn hóa”, OCR có “attribute normalization”. | Lọc v06 vẫn chỉ đạt hạng 6 với E5, 7 với RRF và 9 với TF-IDF. |
| test22 | v06 · 66:20–68:50 | Slide nói về ưu nhược điểm KNN. Câu hỏi mô tả cách học mà không nêu KNN. | Cả ba xếp v03 đầu tiên. Lọc v06 đưa TF-IDF lên hạng 4. |
| test24 | v06 · 22:40–23:30 | Câu hỏi dùng “hai yếu tố”, ASR có “hai thành phần chính”, slide có “Two main ingredients”. | Cả ba xếp v03 đầu tiên. Lọc v06 đưa E5 lên hạng 1. |
| test35 | v07 · 73:20–74:10 | ASR có “càng nhiều giá trị” và “nhiều nhánh”. Câu này dựa vào lời giảng. | Cả ba đã chọn đúng video nhưng sai đoạn. Lọc v07 vẫn trượt Top 10. |
| test43 | v08 · 02:20–03:10 | Slide ghi SVM, ASR có “tuyên tính”. Truy vấn mô tả bài toán bằng hình ảnh đường thẳng. | Lọc v08 đưa RRF lên hạng 3, TF-IDF và E5 lên hạng 5. |
| test48 | v08 · 67:00–68:10 | Câu hỏi không nêu SVM. Lời giảng nói về hệ số alpha khác 0, slide ghi “optimal classifier”. | Lọc v08 đưa TF-IDF lên hạng 4 và RRF lên hạng 5. |

Khi lọc đúng bài, ít nhất một phương pháp tìm trúng Top 5 cho 5/7 câu trên Medium. Hai trường hợp còn lại là test19 và test35. Khi demo, nên minh họa cả lợi ích của bộ lọc và trường hợp chọn đúng video nhưng chưa tìm đúng đoạn.

### 6.3. Đối chiếu lịch sử trên bộ development 4 bài

Có 19 lượt (câu × cấu hình) trượt top 5. Gợi ý tự động trong `pilot_errors.csv`; nhóm cần xác nhận loại lỗi cuối cùng.

| Nhóm lỗi | Ví dụ | Giải thích |
|---|---|---|
| **ASR sai thuật ngữ** | dev13 "Sampling", dev17 "Linear regression", TF-IDF lời nói: không có kết quả | Từ có trên slide nhưng không có trong chữ ASR. Đây cũng là lý do truy vấn "multimedia" thất bại ở bản demo ("beauty media") |
| **Khác từ vựng** | dev11, dev19, TF-IDF slide | Câu diễn đạt lại tiếng Việt không trùng từ nào với slide tiếng Anh; TF-IDF không thể tìm |
| **E5 yếu với từ viết tắt hiếm** | dev04 "MPEG-DASH", E5 slide: đáp án đứng hạng 24 | Từ viết tắt hiếm không có nghĩa rõ trong không gian embedding; TF-IDF slide tìm đúng ngay |
| **Lọc trùng + biên đoạn** | dev12 E5 slide (đáp án hạng 2 trước lọc), dev07 E5 kết hợp (hạng 5) | Đoạn 1120–1150 chỉ giao 11 giây với đáp án 1139–1350 nên không tính đúng, nhưng lại làm đoạn kế bên (đúng) bị lọc vì chồng nhau |
| **Đáp án rộng, câu tổng quan** | dev11, dev19 (đáp án 312–522 giây) | Câu hỏi chung, nhiều phần của bài đều liên quan; xếp hạng dễ chọn sang bài khác cùng chủ đề ML |

**Ví dụ thành công:** dev05 "Những thiết bị nào giúp thu nhận dữ liệu từ thế giới thực?" (diễn đạt lại) được cả 6 cấu hình tìm đúng; dev08 về nền tảng nghe nhạc trực tuyến cũng được cả 6 cấu hình tìm đúng (5/6 ở hạng 1) dù câu hỏi không nhắc tên "Spotify".

## 7. Hạn chế và hướng phát triển

- **Dữ liệu nhỏ:** 4 video, 20 câu development, chưa có tập test độc lập. Hướng: mở rộng 8–10 video, viết thêm câu hỏi mới cho tập test.
- **ASR sai thuật ngữ:** thử gợi ý thuật ngữ lấy từ chữ slide (`initial_prompt`), mô hình lớn hơn hoặc mô hình chuyên tiếng Việt (PhoWhisper).
- **Mốc phát thô:** đang phát từ đầu cửa sổ 30 giây; có thể tinh chỉnh tới câu ASR có điểm cao nhất trong đoạn.
- **Trọng số kết hợp cố định 0,5/0,5:** có thể chọn trên tập development.
- **TF-IDF chưa tách từ tiếng Việt:** bigram giúp một phần; có thể thử bộ tách từ.

## 8. Kết luận

Hệ thống tìm được đoạn giảng đúng trong top 5 cho 85–95% câu hỏi development khi kết hợp lời nói và chữ slide, với thời gian truy vấn dưới 20 ms. Hai kênh bổ sung cho nhau: slide giữ đúng thuật ngữ mà ASR hay nghe sai, còn lời giảng chứa phần giải thích bằng tiếng Việt mà câu hỏi diễn đạt lại cần tới. Trên 20 câu development, TF-IDF và E5 chưa khác nhau có ý nghĩa thống kê; E5 nhỉnh hơn ở việc đưa đáp án lên hạng 1, TF-IDF chắc hơn với từ khóa hiếm. **[CHỜ KẾT QUẢ TẬP TEST]** để chốt kết luận cuối.

## Tài liệu tham khảo

1. A. Radford et al. *Robust Speech Recognition via Large-Scale Weak Supervision* (Whisper), 2022.
2. L. Wang et al. *Multilingual E5 Text Embeddings: A Technical Report*, 2024.
3. C. Cui et al. *PaddleOCR 3.0 Technical Report*, 2025.
4. R. Smith. *An Overview of the Tesseract OCR Engine*, ICDAR 2007.
5. C. D. Manning, P. Raghavan, H. Schütze. *Introduction to Information Retrieval*, Cambridge University Press, 2008 (chương 6: TF-IDF; chương 8: đánh giá).
6. Thân Quang Khoát. Khóa học *Tự học Machine Learning*, https://users.soict.hust.edu.vn/khoattq/ml-dm-course/
