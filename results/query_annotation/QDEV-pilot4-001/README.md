# Bộ nhãn development đã chốt — QDEV-pilot4-001

Ngày chốt: **12/12/2026**. Bước 8 đã đủ điều kiện bàn giao sang bước 9. Đã xuất thẳng từ bản nhóm lưu; không cần bấm tải hoặc chép lại hai file từ trình duyệt.

| Hạng mục | Kết quả |
| --- | --- |
| Câu hỏi / khoảng đáp án | 20 / 20 |
| Kiểu câu | 10 keyword, 10 paraphrase |
| Phân bố v01/v02/v03/v04 | 8 / 4 / 4 / 4 |
| Nguồn bằng chứng | 17 both, 3 slide, 0 speech riêng |
| Người phụ trách | A và B mỗi người xác nhận 10 câu, kiểm tra chéo 10 câu |
| Kiểm tra CSV và xác nhận | ready_for_evaluation=true, không có mục thiếu |
| Kiểm thử công cụ gán nhãn | 8 kiểm thử qua |
| Độ chính xác tìm kiếm | Chưa chạy; thuộc bước 9 |

Dữ liệu dùng cho bước 9: [CSV](../../../data/pilots/queries_dev.csv) và [nhật ký duyệt](../../../data/pilots/queries_dev_reviews.json). Bản chốt riêng trong thư mục này có cùng tên; [hồ sơ bất biến](../../experiments/QDEV-pilot4-001/experiment.json) giữ thêm hash và nguồn cấu hình. Seed, bản đang làm và lịch sử chỉnh sửa được giữ nguyên; `before_export/queries_dev.csv` là CSV trước xuất.

Cả 20 câu giữ nguyên cách viết gợi ý của trợ lý. Nhóm đã nhập mốc, nguồn và đủ ba xác nhận; không mô tả bộ này như 20 câu do người dùng tự viết mới hoặc tập test độc lập. Chưa kiểm chứng riêng sự đầy đủ của mọi đáp án trong cả kho; mỗi câu hiện chỉ có một khoảng.

Năm khoảng dài hơn 300 giây được ghi để lưu ý, không tự coi là sai:

| Câu | Video | Khoảng giây | Độ dài |
| --- | --- | --- | ---: |
| dev02 | v01 | 230–1009 | 779 giây |
| dev10 | v02 | 616–1138 | 522 giây |
| dev11 | v02 | 616–1138 | 522 giây |
| dev17 | v04 | 0–467 | 467 giây |
| dev19 | v04 | 467–779 | 312 giây |

Khoảng rộng có thể hợp lý cho câu hỏi tổng quan nhưng cho phép nhiều cửa sổ tìm kiếm cùng nằm trong đáp án. Bước 9 cần chốt cách đối chiếu trước khi chạy và ghi riêng khả năng định vị chính xác; không mặc định một giao rất nhỏ là đúng nội dung. Giữ các nhãn này nguyên trạng, không cắt theo kết quả TF-IDF/E5. Nếu nhóm muốn sửa, tạo phiên bản nhãn tiếp theo.

Nhãn `both` nghĩa là cả hai nguồn có bằng chứng theo nhóm, `slide` chỉ xác nhận slide; không đồng nhất với chế độ tìm kiếm. Khi báo cáo cả ba chế độ, bước 9 cần nêu rõ phạm vi câu có bằng chứng ở mỗi nguồn. Không có câu speech riêng trong mẫu nhỏ này.

Chưa thực hiện lại ASR/OCR, ghép đoạn, lập chỉ mục hoặc tìm kiếm đánh giá trong lần chốt nhãn. Các kiểm tra hiện tại xác nhận cấu trúc và lời duyệt được ghi nhận, không tự đo độ đúng ngữ nghĩa. Việc nghe/chấm mẫu ASR v02–v04 và xác nhận trình phát ở bước 7 vẫn được theo dõi riêng.
