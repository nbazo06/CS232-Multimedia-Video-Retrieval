# Kết quả đánh giá EVAL-pilot8-small-testdraft

Bộ câu hỏi: `data\pilots\queries_test.csv` (48 câu). Quy tắc đúng: cùng video và phần giao ≥ 50% khoảng ngắn hơn (đoạn hoặc đáp án). Lấy top 10, có lọc trùng như demo.

**Cảnh báo: nhãn chưa được nhóm xác nhận đủ. Kết quả chỉ dùng để thử.**

## Toàn bộ câu hỏi

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 48 | 0.21 | 0.48 (0.33-0.62) | 0.32 (0.21-0.43) | 93% |
| TF-IDF | Slide | 48 | 0.17 | 0.31 (0.19-0.46) | 0.22 (0.13-0.33) | 82% |
| TF-IDF | Kết hợp | 48 | 0.25 | 0.56 (0.42-0.71) | 0.37 (0.26-0.48) | 94% |
| Multilingual E5 | Lời nói | 48 | 0.25 | 0.58 (0.44-0.73) | 0.38 (0.28-0.50) | 94% |
| Multilingual E5 | Slide | 48 | 0.15 | 0.38 (0.25-0.52) | 0.23 (0.13-0.33) | 85% |
| Multilingual E5 | Kết hợp | 48 | 0.35 | 0.56 (0.42-0.71) | 0.45 (0.33-0.57) | 97% |

## Chỉ câu có đáp án ≤ 300 giây

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 48 | 0.21 | 0.48 (0.33-0.62) | 0.32 (0.21-0.43) | 93% |
| TF-IDF | Slide | 48 | 0.17 | 0.31 (0.19-0.46) | 0.22 (0.13-0.33) | 82% |
| TF-IDF | Kết hợp | 48 | 0.25 | 0.56 (0.42-0.71) | 0.37 (0.26-0.48) | 94% |
| Multilingual E5 | Lời nói | 48 | 0.25 | 0.58 (0.44-0.73) | 0.38 (0.28-0.50) | 94% |
| Multilingual E5 | Slide | 48 | 0.15 | 0.38 (0.25-0.52) | 0.23 (0.13-0.33) | 85% |
| Multilingual E5 | Kết hợp | 48 | 0.35 | 0.56 (0.42-0.71) | 0.45 (0.33-0.57) | 97% |

## Câu từ khóa

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 24 | 0.21 | 0.46 (0.25-0.67) | 0.30 (0.16-0.47) | 83% |
| TF-IDF | Slide | 24 | 0.33 | 0.58 (0.38-0.79) | 0.43 (0.26-0.60) | 80% |
| TF-IDF | Kết hợp | 24 | 0.38 | 0.71 (0.50-0.88) | 0.50 (0.34-0.67) | 89% |
| Multilingual E5 | Lời nói | 24 | 0.29 | 0.71 (0.50-0.88) | 0.45 (0.29-0.61) | 89% |
| Multilingual E5 | Slide | 24 | 0.29 | 0.58 (0.38-0.79) | 0.39 (0.23-0.56) | 80% |
| Multilingual E5 | Kết hợp | 24 | 0.50 | 0.79 (0.62-0.96) | 0.63 (0.47-0.79) | 95% |

## Câu diễn đạt lại

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 24 | 0.21 | 0.50 (0.29-0.71) | 0.33 (0.18-0.49) | 100% |
| TF-IDF | Slide | 24 | 0.00 | 0.04 (0.00-0.12) | 0.02 (0.00-0.06) | 100% |
| TF-IDF | Kết hợp | 24 | 0.12 | 0.42 (0.21-0.62) | 0.23 (0.12-0.37) | 100% |
| Multilingual E5 | Lời nói | 24 | 0.21 | 0.46 (0.25-0.67) | 0.32 (0.18-0.48) | 100% |
| Multilingual E5 | Slide | 24 | 0.00 | 0.17 (0.04-0.33) | 0.07 (0.01-0.13) | 100% |
| Multilingual E5 | Kết hợp | 24 | 0.21 | 0.33 (0.17-0.54) | 0.27 (0.13-0.44) | 100% |

## Thời gian truy vấn (đã nạp mô hình và chỉ mục)

| Phương pháp | Nguồn | Trung vị (ms) | p95 (ms) |
|---|---|---:|---:|
| TF-IDF | Lời nói | 8.6 | 12.5 |
| TF-IDF | Slide | 8.1 | 13.2 |
| TF-IDF | Kết hợp | 9.1 | 12.9 |
| Multilingual E5 | Lời nói | 19.9 | 22.5 |
| Multilingual E5 | Slide | 21.6 | 24.6 |
| Multilingual E5 | Kết hợp | 20.8 | 24.2 |

## So sánh cặp E5 − TF-IDF (theo reciprocal rank)

| Nguồn | Chênh lệch trung bình (KTC 95%) | E5 tốt hơn | TF-IDF tốt hơn | Hòa |
|---|---:|---:|---:|---:|
| Lời nói | +0.07 (-0.04-0.18) | 16 | 11 | 21 |
| Slide | +0.00 (-0.09-0.09) | 8 | 8 | 32 |
| Kết hợp | +0.08 (-0.06-0.22) | 20 | 13 | 15 |

## Độ nhạy theo quy tắc chấm

| Phương pháp | Nguồn | Success@5 chính | Giao bất kỳ | Đoạn nằm ≥80% trong đáp án |
|---|---|---:|---:|---:|
| TF-IDF | Lời nói | 0.48 | 0.52 | 0.48 |
| TF-IDF | Slide | 0.31 | 0.40 | 0.27 |
| TF-IDF | Kết hợp | 0.56 | 0.60 | 0.56 |
| Multilingual E5 | Lời nói | 0.58 | 0.60 | 0.48 |
| Multilingual E5 | Slide | 0.38 | 0.40 | 0.29 |
| Multilingual E5 | Kết hợp | 0.56 | 0.58 | 0.54 |

## Câu trượt top 5: 150 lượt

Chi tiết ở `pilot_errors.csv`. Cột `goi_y_tu_dong` chỉ là gợi ý; nhóm cần điền `loai_loi_nguoi_xac_nhan`.

Với 20 câu, khoảng tin cậy rất rộng. Đây là tập development nên không dùng để kết luận chất lượng cuối cùng.
