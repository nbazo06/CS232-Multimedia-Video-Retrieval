# Ghi nhận cải tiến của đồ án

Người dùng yêu cầu lưu lại quá trình cải tiến, bao gồm cả thử nghiệm không được chọn. Áp dụng khi thay đổi ASR, OCR, cách ghép đoạn hoặc phương pháp tìm kiếm.

- Đọc `NHAT_KY_CAI_TIEN.md` và `TIEN_DO_DO_AN.md` trước khi tiếp tục các phần này.
- Trước khi ghi đè đầu ra đang dùng, giữ bản baseline; tạo kết quả thử nghiệm ở tên file/thư mục riêng. Không sửa trực tiếp snapshot trong `results/experiments/`.
- Mỗi lần thử cần có ID, vấn đề, cấu hình/mô hình, phạm vi dữ liệu và nhãn tham chiếu, kết quả trước/sau, thời gian nếu đã đo, quyết định và giới hạn. Phân biệt rõ `chưa chạy` với kết quả đã đo.
- Lưu cấu hình và bằng chứng bằng `src/record_experiment.py --spec <file JSON>`; công cụ từ chối ghi đè ID cũ. Ghi đường dẫn hồ sơ vào nhật ký và cập nhật tiến độ.
- Không gọi số cụm OCR đúng trên mẫu nhỏ là độ chính xác toàn bộ; không coi kiểm tra cấu trúc là độ chính xác ASR/OCR. So sánh công bằng trên cùng phạm vi và quy tắc đánh giá.
- Giữ bản chép tham chiếu, phản hồi người dùng và đầu ra mô hình riêng. Không dùng câu trả lời tham chiếu làm nội dung gợi ý cho ASR hoặc sửa dữ liệu chỉ để khớp câu truy vấn đánh giá.
- Khi chấp nhận ASR/OCR mới, tạo lại corpus và các chỉ mục phụ thuộc; TF-IDF và E5 dùng chung phiên bản dữ liệu. Giữ được liên kết tới nguồn và cấu hình cũ.
