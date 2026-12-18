# Kết quả đánh giá EVAL-pilot8-small-dev

Bộ câu hỏi: `data\pilots\queries_dev.csv` (20 câu). Quy tắc đúng: cùng video và phần giao ≥ 50% khoảng ngắn hơn (đoạn hoặc đáp án). Lấy top 10, có lọc trùng như demo.

## Toàn bộ câu hỏi

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 20 | 0.50 | 0.70 (0.50-0.90) | 0.61 (0.43-0.79) | 76% |
| TF-IDF | Slide | 20 | 0.60 | 0.85 (0.70-1.00) | 0.68 (0.50-0.85) | 100% |
| TF-IDF | Kết hợp | 20 | 0.70 | 0.95 (0.85-1.00) | 0.82 (0.70-0.95) | 84% |
| Multilingual E5 | Lời nói | 20 | 0.45 | 0.75 (0.55-0.95) | 0.56 (0.38-0.75) | 87% |
| Multilingual E5 | Slide | 20 | 0.65 | 0.80 (0.60-0.95) | 0.71 (0.53-0.89) | 100% |
| Multilingual E5 | Kết hợp | 20 | 0.80 | 0.85 (0.70-1.00) | 0.84 (0.68-0.96) | 100% |

## Chỉ câu có đáp án ≤ 300 giây

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 15 | 0.47 | 0.73 (0.47-0.93) | 0.61 (0.42-0.81) | 79% |
| TF-IDF | Slide | 15 | 0.60 | 0.93 (0.80-1.00) | 0.71 (0.52-0.89) | 100% |
| TF-IDF | Kết hợp | 15 | 0.73 | 1.00 (1.00-1.00) | 0.87 (0.77-0.97) | 80% |
| Multilingual E5 | Lời nói | 15 | 0.40 | 0.80 (0.60-1.00) | 0.55 (0.35-0.75) | 92% |
| Multilingual E5 | Slide | 15 | 0.67 | 0.87 (0.67-1.00) | 0.75 (0.56-0.93) | 100% |
| Multilingual E5 | Kết hợp | 15 | 0.87 | 0.93 (0.80-1.00) | 0.91 (0.78-1.00) | 100% |

## Câu từ khóa

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 10 | 0.40 | 0.50 (0.20-0.80) | 0.47 (0.20-0.75) | 86% |
| TF-IDF | Slide | 10 | 0.90 | 1.00 (1.00-1.00) | 0.93 (0.78-1.00) | 100% |
| TF-IDF | Kết hợp | 10 | 1.00 | 1.00 (1.00-1.00) | 1.00 (1.00-1.00) | 90% |
| Multilingual E5 | Lời nói | 10 | 0.40 | 0.50 (0.20-0.80) | 0.45 (0.15-0.75) | 100% |
| Multilingual E5 | Slide | 10 | 0.80 | 0.90 (0.70-1.00) | 0.85 (0.60-1.00) | 100% |
| Multilingual E5 | Kết hợp | 10 | 0.90 | 1.00 (1.00-1.00) | 0.95 (0.85-1.00) | 100% |

## Câu diễn đạt lại

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 10 | 0.60 | 0.90 (0.70-1.00) | 0.75 (0.53-0.95) | 70% |
| TF-IDF | Slide | 10 | 0.30 | 0.70 (0.40-1.00) | 0.44 (0.21-0.69) | 100% |
| TF-IDF | Kết hợp | 10 | 0.40 | 0.90 (0.70-1.00) | 0.65 (0.45-0.85) | 78% |
| Multilingual E5 | Lời nói | 10 | 0.50 | 1.00 (1.00-1.00) | 0.68 (0.47-0.88) | 80% |
| Multilingual E5 | Slide | 10 | 0.50 | 0.70 (0.40-1.00) | 0.58 (0.31-0.85) | 100% |
| Multilingual E5 | Kết hợp | 10 | 0.70 | 0.70 (0.40-1.00) | 0.73 (0.45-1.00) | 100% |

## Thời gian truy vấn (đã nạp mô hình và chỉ mục)

| Phương pháp | Nguồn | Trung vị (ms) | p95 (ms) |
|---|---|---:|---:|
| TF-IDF | Lời nói | 7.2 | 8.8 |
| TF-IDF | Slide | 6.7 | 8.0 |
| TF-IDF | Kết hợp | 7.4 | 8.8 |
| Multilingual E5 | Lời nói | 17.5 | 22.2 |
| Multilingual E5 | Slide | 19.3 | 23.1 |
| Multilingual E5 | Kết hợp | 18.3 | 22.0 |

## So sánh cặp E5 − TF-IDF (theo reciprocal rank)

| Nguồn | Chênh lệch trung bình (KTC 95%) | E5 tốt hơn | TF-IDF tốt hơn | Hòa |
|---|---:|---:|---:|---:|
| Lời nói | -0.05 (-0.19-0.07) | 4 | 5 | 11 |
| Slide | +0.03 (-0.11-0.16) | 4 | 1 | 15 |
| Kết hợp | +0.01 (-0.09-0.12) | 3 | 3 | 14 |

## Độ nhạy theo quy tắc chấm

| Phương pháp | Nguồn | Success@5 chính | Giao bất kỳ | Đoạn nằm ≥80% trong đáp án |
|---|---|---:|---:|---:|
| TF-IDF | Lời nói | 0.70 | 0.70 | 0.50 |
| TF-IDF | Slide | 0.85 | 0.85 | 0.85 |
| TF-IDF | Kết hợp | 0.95 | 0.95 | 0.80 |
| Multilingual E5 | Lời nói | 0.75 | 0.75 | 0.65 |
| Multilingual E5 | Slide | 0.80 | 0.90 | 0.75 |
| Multilingual E5 | Kết hợp | 0.85 | 0.90 | 0.85 |

## Câu trượt top 5: 22 lượt

Chi tiết ở `pilot_errors.csv`. Cột `goi_y_tu_dong` chỉ là gợi ý; nhóm cần điền `loai_loi_nguoi_xac_nhan`.

Với 20 câu, khoảng tin cậy rất rộng. Đây là tập development nên không dùng để kết luận chất lượng cuối cùng.
