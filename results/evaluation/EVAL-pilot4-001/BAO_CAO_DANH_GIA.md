# Kết quả đánh giá EVAL-pilot4-001

Bộ câu hỏi: `..\..\..\Poc's works\CS232-Multimedia-Video-Retrieval\data\pilots\queries_dev.csv` (20 câu). Quy tắc đúng: cùng video và phần giao ≥ 50% khoảng ngắn hơn (đoạn hoặc đáp án). Lấy top 10, có lọc trùng như demo.

## Toàn bộ câu hỏi

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 20 | 0.60 | 0.80 (0.60-0.95) | 0.68 (0.50-0.86) | 76% |
| TF-IDF | Slide | 20 | 0.60 | 0.80 (0.60-0.95) | 0.70 (0.52-0.86) | 100% |
| TF-IDF | Kết hợp | 20 | 0.70 | 0.95 (0.85-1.00) | 0.83 (0.71-0.95) | 80% |
| Multilingual E5 | Lời nói | 20 | 0.50 | 0.85 (0.70-1.00) | 0.62 (0.45-0.80) | 89% |
| Multilingual E5 | Slide | 20 | 0.65 | 0.80 (0.60-0.95) | 0.72 (0.54-0.89) | 100% |
| Multilingual E5 | Kết hợp | 20 | 0.80 | 0.85 (0.70-1.00) | 0.84 (0.68-0.96) | 100% |

## Chỉ câu có đáp án ≤ 300 giây

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 15 | 0.60 | 0.87 (0.67-1.00) | 0.71 (0.51-0.89) | 79% |
| TF-IDF | Slide | 15 | 0.60 | 0.87 (0.67-1.00) | 0.73 (0.55-0.90) | 100% |
| TF-IDF | Kết hợp | 15 | 0.73 | 1.00 (1.00-1.00) | 0.87 (0.77-0.97) | 80% |
| Multilingual E5 | Lời nói | 15 | 0.47 | 0.80 (0.60-1.00) | 0.60 (0.39-0.80) | 92% |
| Multilingual E5 | Slide | 15 | 0.67 | 0.87 (0.67-1.00) | 0.76 (0.57-0.93) | 100% |
| Multilingual E5 | Kết hợp | 15 | 0.87 | 0.93 (0.80-1.00) | 0.91 (0.78-1.00) | 100% |

## Câu từ khóa

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 10 | 0.40 | 0.60 (0.30-0.90) | 0.48 (0.22-0.75) | 86% |
| TF-IDF | Slide | 10 | 0.90 | 1.00 (1.00-1.00) | 0.95 (0.85-1.00) | 100% |
| TF-IDF | Kết hợp | 10 | 1.00 | 1.00 (1.00-1.00) | 1.00 (1.00-1.00) | 90% |
| Multilingual E5 | Lời nói | 10 | 0.40 | 0.70 (0.40-1.00) | 0.51 (0.25-0.77) | 100% |
| Multilingual E5 | Slide | 10 | 0.80 | 0.90 (0.70-1.00) | 0.85 (0.60-1.00) | 100% |
| Multilingual E5 | Kết hợp | 10 | 0.90 | 1.00 (1.00-1.00) | 0.95 (0.85-1.00) | 100% |

## Câu diễn đạt lại

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 10 | 0.80 | 1.00 (1.00-1.00) | 0.88 (0.72-1.00) | 70% |
| TF-IDF | Slide | 10 | 0.30 | 0.60 (0.30-0.90) | 0.44 (0.21-0.69) | 100% |
| TF-IDF | Kết hợp | 10 | 0.40 | 0.90 (0.70-1.00) | 0.67 (0.48-0.85) | 70% |
| Multilingual E5 | Lời nói | 10 | 0.60 | 1.00 (1.00-1.00) | 0.74 (0.53-0.95) | 80% |
| Multilingual E5 | Slide | 10 | 0.50 | 0.70 (0.40-1.00) | 0.59 (0.31-0.85) | 100% |
| Multilingual E5 | Kết hợp | 10 | 0.70 | 0.70 (0.40-1.00) | 0.73 (0.45-1.00) | 100% |

## Thời gian truy vấn (đã nạp mô hình và chỉ mục)

| Phương pháp | Nguồn | Trung vị (ms) | p95 (ms) |
|---|---|---:|---:|
| TF-IDF | Lời nói | 4.6 | 5.2 |
| TF-IDF | Slide | 4.8 | 6.7 |
| TF-IDF | Kết hợp | 4.8 | 7.7 |
| Multilingual E5 | Lời nói | 14.3 | 16.8 |
| Multilingual E5 | Slide | 14.3 | 16.4 |
| Multilingual E5 | Kết hợp | 14.5 | 15.9 |

## So sánh cặp E5 − TF-IDF (theo reciprocal rank)

| Nguồn | Chênh lệch trung bình (KTC 95%) | E5 tốt hơn | TF-IDF tốt hơn | Hòa |
|---|---:|---:|---:|---:|
| Lời nói | -0.06 (-0.20-0.07) | 4 | 6 | 10 |
| Slide | +0.02 (-0.12-0.14) | 4 | 2 | 14 |
| Kết hợp | +0.01 (-0.10-0.12) | 3 | 4 | 13 |

## Độ nhạy theo quy tắc chấm

| Phương pháp | Nguồn | Success@5 chính | Giao bất kỳ | Đoạn nằm ≥80% trong đáp án |
|---|---|---:|---:|---:|
| TF-IDF | Lời nói | 0.80 | 0.80 | 0.65 |
| TF-IDF | Slide | 0.80 | 0.80 | 0.80 |
| TF-IDF | Kết hợp | 0.95 | 0.95 | 0.85 |
| Multilingual E5 | Lời nói | 0.85 | 0.85 | 0.75 |
| Multilingual E5 | Slide | 0.80 | 0.90 | 0.75 |
| Multilingual E5 | Kết hợp | 0.85 | 0.90 | 0.85 |

## Câu trượt top 5: 19 lượt

Chi tiết ở `pilot_errors.csv`. Cột `goi_y_tu_dong` chỉ là gợi ý; nhóm cần điền `loai_loi_nguoi_xac_nhan`.

Với 20 câu, khoảng tin cậy rất rộng. Đây là tập development nên không dùng để kết luận chất lượng cuối cùng.
