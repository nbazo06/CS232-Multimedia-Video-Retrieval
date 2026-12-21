# Kết quả tìm kiếm trên 48 câu đã duyệt chung

Ngày 21/12/2026 · RET-pilot8-TEST-001 · 24 câu từ khóa và 24 câu diễn đạt lại, mỗi video v05–v08 có 12 câu. Mỗi phiên bản có 1.269 đoạn từ 8 bài.

Top 1 và Top 5 đếm số câu có ít nhất một đoạn đúng trong 1 hoặc 5 kết quả đầu. Đoạn đúng phải cùng video và giao ít nhất 50% độ dài của khoảng ngắn hơn. MRR@10 là trung bình nghịch đảo thứ hạng đúng đầu tiên, tính 0 nếu trượt cả 10. Độ trễ là trung vị theo câu, mỗi câu đo 3 lần sau khi làm nóng mô hình.

Hai bảng chính dùng cả lời nói và chữ slide với trọng số bằng nhau. RRF kết hợp hai bảng xếp hạng TF-IDF và E5 với k = 60. Mỗi cấu hình chỉ chạy một lượt chính thức.

## Tìm trên 8 bài

| ASR | Phương pháp | Top 1 /48 | Top 5 /48 | MRR@10 | Top 5 từ khóa /24 | Top 5 diễn đạt lại /24 | Top 5 đáp án ngắn | Trung vị (ms) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [Small](../EVAL-pilot8-small-test-all/BAO_CAO_DANH_GIA.md) | TF-IDF | 14 | 30 | 0.4280 | 20 | 10 | 20/30 | 17.2 |
| [Small](../EVAL-pilot8-small-test-all/BAO_CAO_DANH_GIA.md) | E5 | 19 | 31 | 0.5004 | 22 | 9 | 17/30 | 32.9 |
| [Small](../EVAL-pilot8-small-test-all/BAO_CAO_DANH_GIA.md) | RRF | 19 | 34 | 0.5291 | 24 | 10 | 21/30 | 48.8 |
| [Medium](../EVAL-pilot8-medium-test-all/BAO_CAO_DANH_GIA.md) | TF-IDF | 18 | 34 | 0.4999 | 22 | 12 | 22/30 | 15.6 |
| [Medium](../EVAL-pilot8-medium-test-all/BAO_CAO_DANH_GIA.md) | E5 | 19 | 33 | 0.5155 | 22 | 11 | 18/30 | 29.4 |
| [Medium](../EVAL-pilot8-medium-test-all/BAO_CAO_DANH_GIA.md) | RRF | 22 | 38 | 0.5867 | 24 | 14 | 23/30 | 47.9 |

## Khi người học đã chọn đúng bài chứa đáp án

| ASR | Phương pháp | Top 1 /48 | Top 5 /48 | MRR@10 | Top 5 từ khóa /24 | Top 5 diễn đạt lại /24 | Top 5 đáp án ngắn | Trung vị (ms) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [Small](../EVAL-pilot8-small-test-lecture/BAO_CAO_DANH_GIA.md) | TF-IDF | 21 | 39 | 0.5895 | 21 | 18 | 25/30 | 12.7 |
| [Small](../EVAL-pilot8-small-test-lecture/BAO_CAO_DANH_GIA.md) | E5 | 24 | 38 | 0.6410 | 22 | 16 | 23/30 | 21.7 |
| [Small](../EVAL-pilot8-small-test-lecture/BAO_CAO_DANH_GIA.md) | RRF | 25 | 42 | 0.6669 | 24 | 18 | 25/30 | 31.7 |
| [Medium](../EVAL-pilot8-medium-test-lecture/BAO_CAO_DANH_GIA.md) | TF-IDF | 23 | 42 | 0.6315 | 23 | 19 | 26/30 | 11.7 |
| [Medium](../EVAL-pilot8-medium-test-lecture/BAO_CAO_DANH_GIA.md) | E5 | 22 | 40 | 0.6188 | 23 | 17 | 24/30 | 21.8 |
| [Medium](../EVAL-pilot8-medium-test-lecture/BAO_CAO_DANH_GIA.md) | RRF | 28 | 43 | 0.7115 | 23 | 20 | 26/30 | 33.3 |

Đáp án ngắn gồm những câu mà khoảng đáp án dài nhất không quá 5 phút. Mỗi liên kết trong cột ASR mở báo cáo chi tiết của lượt chạy.

## Tác động của nguồn tìm kiếm trên 8 bài

| ASR | Phương pháp | Chỉ lời nói | Chỉ slide | Cả hai | Khoảng tin cậy 95% của Top 5 khi dùng cả hai |
|---|---|---:|---:|---:|---|
| Small | TF-IDF | 24/48 | 18/48 | 30/48 | 0.48-0.75 |
| Small | E5 | 28/48 | 22/48 | 31/48 | 0.52-0.77 |
| Small | RRF | 27/48 | 21/48 | 34/48 | 0.58-0.83 |
| Medium | TF-IDF | 31/48 | 18/48 | 34/48 | 0.58-0.83 |
| Medium | E5 | 28/48 | 22/48 | 33/48 | 0.54-0.81 |
| Medium | RRF | 32/48 | 21/48 | 38/48 | 0.67-0.90 |

## Những câu cả ba phương pháp đều trượt Top 5 trên cả hai phiên bản ASR

Phạm vi tìm trên cả 8 bài, dùng lời nói và slide. Đây là danh sách để nhóm đối chiếu video trước khi gán nguyên nhân lỗi.

| Câu | Bài | Truy vấn |
|---|---|---|
| test08 | v05 | Vì sao thuật toán này không tìm được các cụm có hình dạng cong? |
| test19 | v06 | Tại sao phải đưa các thuộc tính về cùng thang đo trước khi tính khoảng cách? |
| test22 | v06 | Phương pháp học không cần huấn luyện trước có điểm mạnh và điểm yếu gì? |
| test24 | v06 | Hai yếu tố quan trọng nhất khi dự đoán dựa trên các mẫu tương tự là gì? |
| test35 | v07 | Vì sao tiêu chí chọn thuộc tính lại ưu tiên thuộc tính có nhiều giá trị khác nhau? |
| test43 | v08 | Làm sao tách hai lớp khi dữ liệu không thể chia bằng một đường thẳng? |
| test48 | v08 | Khi phân loại điểm mới, mô hình chỉ cần dùng những điểm dữ liệu nào? |

## Cách đọc kết quả

Đề xuất dùng Medium + RRF kết hợp hai nguồn khi demo tìm toàn kho. Top 5 đạt 38/48, gồm 24/24 câu từ khóa và 14/24 câu diễn đạt lại. Với cùng cấu hình, chỉ dùng lời nói đạt 32/48 và chỉ dùng slide đạt 21/48. Biết đúng bài giúp tăng lên 43/48, gồm 23 câu từ khóa và 20 câu diễn đạt lại. Khoảng tin cậy 95% cho chênh lệch Top 5 giữa RRF và TF-IDF trên Medium toàn kho là −2 đến +21 điểm phần trăm, giữa RRF và E5 là 0 đến +21 điểm. Cả hai đều chứa 0 nên chưa thể kết luận RRF vượt trội ngoài mẫu này.

Nhóm cùng duyệt 48 câu do Claude soạn. Bản nháp đã được thử trước đây, nên bộ này không hoàn toàn độc lập. Có 18 khoảng đáp án dài trên 5 phút trong 58 khoảng. Khoảng rộng có thể làm tăng tỷ lệ tìm trúng. Top 5 không đo độ chính xác của từng từ ASR hay việc phát trúng ngay câu nói.

Bốn báo cáo chi tiết có bảng so sánh cặp theo 10.000 mẫu bootstrap và chỉ số phát đúng thời điểm trên các câu có kết quả đúng trong Top 10.
