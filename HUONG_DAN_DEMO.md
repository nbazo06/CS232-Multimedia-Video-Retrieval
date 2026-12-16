# Hướng dẫn demo tìm kiếm và phát video — bước 7

Ngày thực hiện: **06/12/2026**, phiên bản `APP-v01-001`. Đã triển khai ứng dụng Streamlit cho **v01**, dùng hai chỉ mục ở bước 6. ASR, OCR, corpus và thứ hạng của hai phương pháp được giữ nguyên.

**Cập nhật 07/12/2026:** ứng dụng hiện dùng hai chỉ mục pilot4 cho v01–v04, tổng 230 đoạn; chỉ mục v01 cũ vẫn được giữ. Xem [HUONG_DAN_BUOC_8.md](HUONG_DAN_BUOC_8.md) để gán nhãn 20 câu development. Bảng mốc và hồ sơ APP-v01-001 bên dưới ghi lượt pilot v01 trước khi mở rộng; thêm dữ liệu có thể đổi thứ hạng TF-IDF.

Ứng dụng đã qua kiểm tra tự động và kiểm tra máy chủ/video thực. **Chưa xác nhận giao diện và việc phát trực tiếp trong trình duyệt** vì công cụ điều khiển trình duyệt báo không kết nối được. Lượt xem/nghe của nhóm ở mục 3 dưới đây vẫn cần thực hiện.

## 1. Mở ứng dụng

Máy chủ hiện đã được chạy cục bộ. Mở [http://127.0.0.1:8501](http://127.0.0.1:8501) trên máy này. Nếu trang đang hoạt động, không cần chạy lệnh lần nữa.

Khi cần khởi động lại, mở PowerShell tại thư mục gốc `Do An`:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m streamlit run src/app.py --server.port 8501
```

Giữ terminal đó trong lúc demo; nhấn `Ctrl+C` để dừng một phiên do bạn chạy trong terminal. Nếu cổng 8501 đang có ứng dụng, mở lại liên kết trước; có thể chọn `--server.port 8502` và mở `http://127.0.0.1:8502` cho một phiên riêng.

Ứng dụng chỉ lắng nghe `127.0.0.1`, không xuất bản lên Internet. Cần giữ nguyên `.venv`, video/ảnh trong dự án và cache mô hình E5 tại `D:/CodexModels/CS232-lecture-search/e5-small`. Nếu môi trường chưa có, làm theo [HUONG_DAN_MOI_TRUONG.md](HUONG_DAN_MOI_TRUONG.md).

## 2. Cách dùng

1. Nhập từ khóa hoặc câu hỏi vào ô **Bạn muốn tìm nội dung gì?**
2. Chọn **TF-IDF** hoặc **Multilingual E5**; chọn tìm trong **Lời nói**, **Chữ trên slide** hoặc **Kết hợp lời nói và slide**.
3. Nhấn **Tìm kiếm**. Khi đổi phương pháp/nguồn, nhấn nút này để chạy truy vấn mới.
4. Xem tối đa 5 kết quả bên trái. Kết quả đầu được chọn sẵn, chưa tự phát. Bấm **Phát đoạn…** để chọn đoạn; nếu trình duyệt chưa tự phát, bấm nút ▶ của video.
5. Đọc các tab **Lời giảng**, **Chữ trên slide**, **Ảnh slide** bên phải để đối chiếu nguồn. Điểm từng nguồn nằm trong mục **Điểm xếp hạng**.

Mỗi đoạn tìm kiếm dài tối đa 30 giây. Trình phát bắt đầu tại `max(0, start - 2)` để có ngữ cảnh trước đoạn. Ví dụ kết quả bắt đầu giây 900 thì phát từ giây 898, tức **14:58**. Đây là mốc đầu cửa sổ tìm kiếm, chưa định vị chính xác tới từng câu giảng. Video có thể tiếp tục phát sau cuối đoạn.

Điểm xếp hạng không phải xác suất đúng và không so trực tiếp giữa hai phương pháp. E5 có thể trả kết quả cho truy vấn không liên quan; ASR hiện còn nhiều lỗi từ. Ứng dụng không tự sửa chữ ASR/OCR hoặc dùng PDF thay cho chữ trên video.

Hiện cả **v01–v04** đã có corpus và nằm trong chỉ mục chung. Dòng mô tả dưới ô tìm kiếm hiển thị **4 bài giảng, 230 đoạn**; tải lại trang hoặc gửi truy vấn mới nếu còn xem kết quả cũ.

## 3. Lượt kiểm tra trình duyệt cần nhóm thực hiện

Chọn chế độ **Kết hợp lời nói và slide**. Các mốc dưới đây là kết quả của cấu hình hiện tại, dùng để kiểm tra luồng tìm/phát; không phải bộ đáp án đánh giá độ liên quan.

| Truy vấn | Phương pháp | Đoạn đầu tiên | Trình phát bắt đầu |
| --- | --- | --- | --- |
| `multimedia` | TF-IDF | 02:00–02:30 | 01:58 |
| `Capture devices` | TF-IDF | 06:20–06:50 | 06:18 |
| `Data Acquisition Layer` | TF-IDF | 07:40–08:10 | 07:38 |
| `MPEG-DASH` | TF-IDF | 14:00–14:30 | 13:58 |
| `HTML5 JavaScript` | TF-IDF | 12:20–12:50 | 12:18 |
| `Spotify` | Multilingual E5 | 15:00–15:30 | 14:58 |

Với ít nhất 5 kết quả, kiểm tra:

- [ ] Đúng bài v01, hình/tiếng phát được và vị trí gần mốc dự kiến.
- [ ] Chữ ASR/OCR và ảnh đại diện khớp đoạn đã chọn; lỗi chữ nhận dạng được ghi riêng với lỗi phát video.
- [ ] Chọn kết quả khác rồi quay lại kết quả đầu; video nhảy về đúng mốc.
- [ ] Nhấn lại cùng nút **Phát đoạn…** sau khi đã phát một lúc; xác nhận video bắt đầu lại từ mốc đó.
- [ ] Đổi giữa hai phương pháp và ba nguồn, nhấn **Tìm kiếm**, kiểm tra nhãn kết quả cập nhật.

Các ô trên **chưa được đánh dấu** thay cho người xem. Sau khi nhóm xem/nghe xác nhận, ghi phản hồi vào nhật ký và cập nhật checkbox phát trực tiếp ở [TIEN_DO_DO_AN.md](TIEN_DO_DO_AN.md). Chưa có ảnh chụp giao diện hoặc kết quả nghe do công cụ trình duyệt cung cấp trong lượt này.

## 4. Thành phần và cách lưu/cache

| Thành phần | Vai trò |
| --- | --- |
| [src/app.py](src/app.py) | Form tìm kiếm, kết quả, bằng chứng và trình phát |
| [src/demo_backend.py](src/demo_backend.py) | Đọc metadata, kiểm tra nguồn/mốc phát và gọi retriever |
| [config/app_pilot.json](config/app_pilot.json) | Hai đường dẫn chỉ mục, top 5 và ngữ cảnh trước 2 giây |
| [.streamlit/config.toml](.streamlit/config.toml) | Giao diện sáng, máy chủ cục bộ và tắt thống kê sử dụng |
| [tests/test_demo.py](tests/test_demo.py) | Kiểm tra adapter và luồng Streamlit với mô hình thật |
| [src/check_demo_server.py](src/check_demo_server.py) | Kiểm tra giao thức máy chủ, media HTTP và giải mã video |

Chỉ mục TF-IDF và mô hình/chỉ mục E5 được nạp khi thực hiện truy vấn đầu của từng phương pháp, sau đó giữ bằng `st.cache_resource`. Tài nguyên có khóa để các phiên không cùng sửa trạng thái tìm kiếm. Cache dùng dấu thay đổi file của chỉ mục, corpus/nguồn, mã retriever và mô hình; khi cần nạp lại, các retriever vẫn kiểm tra hash đầy đủ. Không mã hóa lại corpus mỗi lần tìm. Video cũng được cache có giới hạn để tránh đọc lại file ở mỗi lần chọn đoạn.

Tiêu đề và đường dẫn video lấy từ `metadata.csv`, kiểm tra khớp với kết quả. Mốc sai, thiếu video, thiếu chỉ mục hoặc nguồn đổi phiên bản có thông báo; ảnh mất có thông báo thay ảnh. Không truy cập file ngoài dự án qua đường dẫn kết quả. Với E5, câu vượt 512 token bị từ chối và yêu cầu viết ngắn hơn.

Cách dùng API được đối chiếu với [st.video](https://docs.streamlit.io/develop/api-reference/media/st.video), [st.cache_resource](https://docs.streamlit.io/develop/api-reference/caching-and-state/st.cache_resource) và [AppTest](https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest); chữ ký thực tế cũng được kiểm tra trong Streamlit **1.68.0** đang cài.

## 5. Bằng chứng đã kiểm tra

- **35 kiểm thử qua**: 26 kiểm thử pipeline/retrieval cũ, 6 adapter demo, 3 luồng AppTest. Có tìm thật TF-IDF/E5 × ba chế độ, cache nạp một lần mỗi phương pháp, chọn/phát lại kết quả, năm kết quả đối chiếu baseline và các trường hợp lỗi. AppTest mô phỏng frontend, không thay thế trình duyệt.
- Máy chủ thật trả health 200; sáu lượt tìm qua WebSocket sinh đúng cấu hình video và mốc phát. ASR/OCR khớp kết quả đã lưu của từng phương pháp.
- Media HTTP hỗ trợ Range với mã 206; hash toàn bộ video tải từ máy chủ khớp video gốc trong phép kiểm tra đầu tiên. Ảnh FFmpeg giải mã ở sáu mốc phát khớp ảnh giải mã từ video gốc ở cùng thời điểm.
- Kiểm tra hash 161 mục tham chiếu/bản sao của TF-IDF và E5: nguồn ASR/OCR, corpus, mã retrieval, chỉ mục và dự đoán cũ giữ nguyên. Đây là số mục kiểm tra, không phải số file độc lập hay số mẫu đúng.
- Công cụ browser báo `The browser access host is unavailable`; nhánh truy cập cửa sổ Chrome cũng không lấy được trạng thái. Chưa xác nhận bố cục thực, autoplay, tua/phát lại trong trình duyệt hoặc nghe tiếng.

Xem [test_checks.json](results/demo/APP-v01-001/test_checks.json), [unittest_final.log](results/demo/APP-v01-001/unittest_final.log), [server_checks_complete.json](results/demo/APP-v01-001/server_checks_complete.json), [baseline_checks.json](results/demo/APP-v01-001/baseline_checks.json) và [trial_notes.json](results/demo/APP-v01-001/trial_notes.json). Giữ cả log lỗi fixture kiểm thử và các báo cáo probe trước khi sửa công cụ; báo cáo máy chủ hiện dùng là `server_checks_complete.json`.

Chạy lại kiểm thử:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
```

Khi máy chủ đang chạy, kiểm tra lại media bằng một tên kết quả **mới**, ví dụ:

```powershell
.\.venv\Scripts\python.exe -X utf8 src/check_demo_server.py --url http://127.0.0.1:8501 --output results/demo/APP-v01-002/server_checks.json
```

`002` là ví dụ chưa chạy. Công cụ này kiểm tra server và giải mã video, không điều khiển trình duyệt. Nếu đổi corpus/chỉ mục, cần cập nhật cặp baseline của phép kiểm tra; không dùng công cụ này để chấm độ liên quan.

Hồ sơ [APP-v01-001](results/experiments/APP-v01-001/experiment.json) lưu cấu hình, mã, nguồn/chỉ mục và bằng chứng. Khi thay đổi dữ liệu hoặc phương pháp tìm kiếm, tạo phiên bản mới theo [NHAT_KY_CAI_TIEN.md](NHAT_KY_CAI_TIEN.md); không sửa bản sao trong `results/experiments/`.
