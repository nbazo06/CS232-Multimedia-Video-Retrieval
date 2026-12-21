# Việc còn lại của đồ án (bàn giao, 18/12/2026)

**Cập nhật 21/12/2026.** Nhóm đã hoàn thành bước 1–2 bằng một buổi duyệt chung. CSV và nhật ký đã được lưu trong kho chính. Bỏ qua phần đổi file và gộp nhãn bên dưới để tránh ghi đè. Bước 3 đã chạy xong cho cả hai bản. Xem [báo cáo 48 câu](results/evaluation/RET-pilot8-TEST-001/BAO_CAO_DANH_GIA.md) và tiếp tục bước 6. Không chạy lại các lệnh đánh giá. Trong báo cáo, ghi rõ câu do Claude soạn và hai thành viên cùng duyệt, không có vòng kiểm tra chéo độc lập.

File này dành cho bạn nhận phần việc còn lại. Nhánh `claude/pilot8-rrf-handoff` có toàn bộ phần Claude đã làm sau bản `v1.0-pilot` của Poc. Đọc phần 1 để biết hiện trạng, làm phần 2 một lần để máy chạy được, rồi làm phần 3 theo thứ tự.

## 1. Hiện trạng

| Phần | Trạng thái | Xem ở đâu |
|---|---|---|
| Mở rộng từ 4 lên 8 bài giảng (thêm v05–v08: K-means, láng giềng, cây quyết định, SVM) | xong | `data/pilots/metadata.csv`, `src/expand_corpus.py` |
| ASR Whisper medium chạy trên GPU cho 8 bài; large-v3 cho v05–v08, chỉ dùng để soạn nhãn | xong | `NHAT_KY_CAI_TIEN.md` (ASR-v01-003..005) |
| Hai bộ chỉ mục 8 bài: bản small (thư mục repo) và bản medium (thư mục anh em `CS232-asr-medium`) | xong | phần 2 |
| Tập test: 48 câu, 4 bài (v05–v08) | **hai thành viên đã cùng duyệt** | `data/pilots/queries_test.csv`, `data/pilots/queries_test_reviews.json` |
| Xếp hạng lai TF-IDF + E5 (RRF, k = 60 chốt trước) và lọc theo bài trong demo | xong, mới đo trên dev | `src/hybrid_retriever.py`, `RET-pilot8-RRF-001` trong nhật ký |
| Đánh giá trên dev (20 câu) | xong | `results/evaluation/EVAL-pilot8-*-dev*` |
| Đánh giá trên test | **hoàn thành 4 lượt**, xem [báo cáo 48 câu](results/evaluation/RET-pilot8-TEST-001/BAO_CAO_DANH_GIA.md) | phần 3, bước 3 |
| Đo WER cho v03–v08 | **đã đo Small trên 40 đoạn, WER 24,83%** | phần 3, bước 4 |
| Kiểm tra demo trên trình duyệt (bước 7) | **đã xem 5 lượt**, xem mục 6.1 của báo cáo | phần 3, bước 5 |
| Báo cáo | bản nháp mới có số liệu 4 bài | `BAO_CAO_DO_AN_NHAP.md` |
| Slide và video demo | chưa làm | |

Kết quả chính đến giờ (Success@5 / MRR@10):

- **ASR medium tốt hơn small rõ rệt**:
  - Trên 10 đoạn đã nghe chép, WER là 21,0% với small, 15,8% với medium và 13,7% với large-v3.
  - TF-IDF chế độ lời nói tăng Success@5 thêm 0,13 (khoảng tin cậy 95% từ +0,03 đến +0,24, 68 câu).
- **Dev, bản medium, chế độ kết hợp:**

  | Phạm vi tìm | TF-IDF | E5 | RRF |
  |---|---|---|---|
  | Mọi bài | 0,95 / 0,80 | 0,85 / 0,83 | 0,95 / 0,82 |
  | Chỉ bài chứa đáp án | 1,00 / 0,90 | 0,95 / 0,91 | 1,00 / 0,94 |

  RRF chưa hơn rõ, vì dev chỉ có 20 câu và đã gần mức trần.
- **Test nháp thấp hơn nhiều** (kết hợp khoảng 0,6). Lý do: kho lớn gấp 5,5 lần, và slide của v05–v08 bằng tiếng Anh trong khi câu hỏi bằng tiếng Việt.

## 2. Cài máy (làm một lần)

1. **Lấy code:**
   `git clone https://github.com/nbazo06/CS232-Multimedia-Video-Retrieval.git`
   rồi `git checkout claude/pilot8-rrf-handoff`
   (hoặc nhánh `main` nếu Pull Request đã được merge).
2. **Môi trường Python:** làm theo `HUONG_DAN_MOI_TRUONG.md`, cài `requirements-pilot.txt`.
   - Chỉ mục kiểm tra phiên bản thư viện, nên phải đúng các bản trong file đó.
   - Tạo `config/environment.local.json` từ `config/environment.example.json`, sửa `model_cache_root` thành thư mục mô hình trên máy bạn.
   - Chạy `python src/download_models.py` để tải E5 đúng revision. Whisper chỉ cần nếu muốn chạy lại ASR.
3. **Dữ liệu 8 bài:** không nằm trong git, mà là file đính kèm của release [`v2.0-pilot8-data`](https://github.com/nbazo06/CS232-Multimedia-Video-Retrieval/releases/tag/v2.0-pilot8-data) (307 MB). Gồm bản ASR small/medium/large-v3, OCR, kho đoạn, chỉ mục, ảnh slide, phần cho bản medium và 30 đoạn nghe chép.
   - Chạy `python src/download_data.py`: script tải về, kiểm tra SHA-256 rồi giải nén vào đúng chỗ.
   - Nếu máy đang có dữ liệu 4 bài của bản `v1.0-pilot`: các file khác bản mới (kho đoạn v01–v04) được tự chuyển vào `backup_before_pilot8/` trước khi ghi đè.
   - Không sửa các file trong `processed/`, `index/` và `variants/`. Chỉ mục kiểm tra mã băm của chúng.
4. **Video:** GitHub không nhận file trên 100 MB nên video không có trong repo hay release này.
   - v01–v04: đã có nếu máy từng tải bản release `v1.0-pilot` của Poc.
   - v05–v08: chạy `python src/download_videos.py`. Cần `yt-dlp` (`pip install yt-dlp`) và `ffmpeg` trên PATH, hoặc chỉ đường bằng `--yt-dlp` và `--ffmpeg-dir`. Script tải từ YouTube và kiểm tra thời lượng khớp `metadata.csv`.
   - Video chỉ cần cho demo và trang duyệt; đánh giá thì không cần.
5. **Tạo bản medium:** `python src/setup_medium_root.py`.
   - Lệnh tạo thư mục anh em `../CS232-asr-medium`: chép repo, đè phần medium lên, liên kết cứng video.
   - Sau đó lệnh nạp thử hai chỉ mục medium, có kiểm tra mã băm.
6. **Kiểm tra:** `python -m unittest tests.test_hybrid_retriever tests.test_demo_hybrid` (khoảng 2 phút).
   - Test thứ nhất nạp chỉ mục có kiểm tra mã băm.
   - Test thứ hai cần video v01.
   - Bảy test trong `tests/test_demo.py` và `tests/test_pilot4_app.py` đã lỗi từ trước, vì dựa vào chỉ mục 1 bài và 4 bài cũ. Không phải lỗi của bạn.

## 3. Việc còn lại, theo thứ tự

### Bước 1. Duyệt 48 câu test (2 người)

Quy tắc trong `src/query_annotations.py`: mỗi câu phải có **người duyệt chính và người kiểm tra chéo khác nhau**.

- Bảo đang giữ gói `Goi_duyet_nhan_CS232.zip`, gồm trang duyệt, trang nghe chép và hướng dẫn `HUONG_DAN.md`.
- Muốn tạo lại trang duyệt từ repo (sau bước cài máy):
  `python src/build_test_review.py --bundle <thư_mục_mới>`
- Chia việc như trong `HUONG_DAN.md`: một người duyệt chính v05–v06, người kia v07–v08, rồi đổi file để kiểm tra chéo.
- Ba câu cần nghe kỹ: test06, test40, test45.

### Bước 2. Gộp nhãn

`python src/merge_test_reviews.py <4 file .csv/.json của vòng 2>`

- Chạy thêm `--dry-run` trước để xem, chưa ghi gì.
- Script báo xung đột nếu hai bản đã kiểm tra chéo khác nhau, và sao lưu bản cũ.
- Script chỉ báo "Sẵn sàng chạy test: True" khi đủ điều kiện.
- Kết quả ghi vào `data/pilots/queries_test.csv` và `data/pilots/queries_test_reviews.json`.

### Bước 3. Đã hoàn thành ngày 21/12/2026, lưu lệnh để đối chiếu

Chạy từ thư mục repo, tức bản small:

```powershell
python src/evaluate_hybrid.py --scope all --eval-id EVAL-pilot8-small-test-all --queries data/pilots/queries_test.csv --reviews data/pilots/queries_test_reviews.json
python src/evaluate_hybrid.py --scope lecture --eval-id EVAL-pilot8-small-test-lecture --queries data/pilots/queries_test.csv --reviews data/pilots/queries_test_reviews.json
python src/evaluate_hybrid.py --scope all --eval-id EVAL-pilot8-medium-test-all --root ../CS232-asr-medium --queries data/pilots/queries_test.csv --reviews data/pilots/queries_test_reviews.json
python src/evaluate_hybrid.py --scope lecture --eval-id EVAL-pilot8-medium-test-lecture --root ../CS232-asr-medium --queries data/pilots/queries_test.csv --reviews data/pilots/queries_test_reviews.json
```

- Không thêm `--allow-unreviewed`. Script từ chối chạy nếu nhãn chưa duyệt đủ, đó là điều mong muốn.
- **Mọi thứ đã chốt trước:** quy tắc chấm `config/eval_pilot.json`, k của RRF, trọng số 0,5/0,5.
- Không chỉnh gì theo kết quả test rồi chạy lại. Nếu buộc phải chạy lại, dùng eval-id mới và ghi lý do vào `NHAT_KY_CAI_TIEN.md`.
- Mỗi thư mục kết quả có `BAO_CAO_DANH_GIA.md`, gồm bảng số, so sánh cặp có khoảng tin cậy và danh sách câu trượt. Riêng `pilot_errors.csv` có cột `loai_loi_nguoi_xac_nhan` để người điền loại lỗi phục vụ phần phân tích lỗi.
- Ghi hồ sơ: viết một file JSON theo mẫu `config/experiments/RET-pilot8-RRF-001.json`, chạy `python src/record_experiment.py --spec <file>`, rồi thêm một mục vào `NHAT_KY_CAI_TIEN.md`. Đây là quy định trong `AGENTS.md`.

### Bước 4. Đã hoàn thành, không nhập lại CSV

Nhóm thực tế dùng một file chung cho 30 đoạn. Các lệnh dưới đây minh họa trường hợp xuất hai file riêng.

1. Nhận `nghe_chep_*.csv` từ trang nghe chép. Hai bạn phải gõ mà không xem chữ máy, không xem phụ đề.
2. `python src/build_listening_review.py --import nghe_chep_A.csv nghe_chep_B.csv`
   - Lệnh ghi vào `results/asr/vXX_review.csv` và không ghi đè dòng đã duyệt.
3. `python src/asr_wer.py --output results/asr/wer_v01_v08.json`
   - Không cần `--reviews`: mặc định đọc mọi file `results/asr/vXX_review.csv`.
   - Lệnh tính WER của bản small trên 40 đoạn, 8 bài.
   - Không bắt buộc: muốn so medium và large-v3 trên cùng 40 đoạn thì dùng `src/asr_experiment.py` với các file `config/asr_experiment_ASR-v01-00*.json`. Cách này cần mô hình Whisper, các đoạn âm thanh trong gói duyệt, và nên chạy bằng GPU.
4. Lưu ý trong báo cáo: bản chép của v01/v02 làm bằng cách sửa lại output của small, nên hơi thiên vị small. Bản chép của v03–v08 là nghe độc lập.

### Bước 5. Kiểm tra demo (bước 7)

```powershell
cd ..\CS232-asr-medium
python -m streamlit run src/app.py
```

- Thử cả ba phương pháp. Thử ô "Bài giảng" với "Tất cả" và với một bài cụ thể.
- Với khoảng 5 câu, mở kết quả và nghe xem có phát đúng mốc không (trước đầu đoạn 2 giây).
- Ghi nhận xét vào `NHAT_KY_CAI_TIEN.md`.
- Demo nên dùng bản medium, vì ASR tốt hơn.

### Bước 6. Báo cáo, slide, video

- **Báo cáo** `BAO_CAO_DO_AN_NHAP.md`:
  - điền tên nhóm ở dòng đầu;
  - thay mục 4.2 và 5.2 (đang là số 4 bài) bằng số 8 bài trên test, có ba phương pháp, hai phạm vi tìm, small so với medium;
  - thêm WER 8 bài vào mục 4.3;
  - thêm RRF và lọc theo bài vào mục 3.4 và 3.5;
  - phân tích lỗi: dựa vào `pilot_errors.csv` và phát hiện slide tiếng Anh / câu hỏi tiếng Việt.
- **Giới hạn cần nói rõ:**
  - tập test nhỏ (48 câu, 4 bài);
  - câu hỏi do Claude soạn rồi nhóm duyệt lại;
  - phạm vi "chỉ bài chứa đáp án" giả định người học chọn đúng bài;
  - thời gian truy vấn đo trên laptop.
- **Slide và video demo:** quay demo bản medium với vài câu thật, gồm một câu từ khóa, một câu diễn đạt lại, và một lần dùng bộ lọc theo bài.

## 4. Đừng làm hỏng

- **Không sửa** `src/tfidf_retriever.py`, `src/semantic_retriever.py`, `src/e5_backend.py`, `src/retrieval_common.py`, `src/segment_data.py`. Chỉ mục ghi mã băm của các file này; sửa một dòng là phải lập lại toàn bộ chỉ mục. Phần mới (RRF, lọc theo bài) nằm ở file riêng nên không ảnh hưởng.
- **Không mở file CSV/JSON trong `data/pilots/` bằng Excel rồi lưu.** Excel đổi mã hóa và ký tự xuống dòng, làm sai mã băm. Muốn sửa thì dùng VS Code.
- **Không chỉnh tham số dựa trên kết quả test.**
- Kết quả mới luôn ghi vào eval-id mới. Script từ chối ghi đè thư mục cũ.
