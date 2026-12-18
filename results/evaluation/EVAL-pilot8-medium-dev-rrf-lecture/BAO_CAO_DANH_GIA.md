# Kết quả đánh giá EVAL-pilot8-medium-dev-rrf-lecture

Bộ câu hỏi: `data\pilots\queries_dev.csv` (20 câu). Quy tắc đúng: cùng video và phần giao ≥ 50% khoảng ngắn hơn (đoạn hoặc đáp án). Lấy top 10, có lọc trùng như demo.

## Toàn bộ câu hỏi

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 20 | 0.60 | 0.85 (0.70-1.00) | 0.72 (0.55-0.88) | 76% |
| TF-IDF | Slide | 20 | 0.70 | 0.90 (0.75-1.00) | 0.78 (0.61-0.93) | 100% |
| TF-IDF | Kết hợp | 20 | 0.80 | 1.00 (1.00-1.00) | 0.90 (0.80-0.97) | 85% |
| Multilingual E5 | Lời nói | 20 | 0.65 | 0.90 (0.75-1.00) | 0.75 (0.59-0.89) | 95% |
| Multilingual E5 | Slide | 20 | 0.75 | 0.95 (0.85-1.00) | 0.84 (0.71-0.95) | 100% |
| Multilingual E5 | Kết hợp | 20 | 0.85 | 0.95 (0.85-1.00) | 0.91 (0.80-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 20 | 0.60 | 0.95 (0.85-1.00) | 0.73 (0.57-0.87) | 85% |
| Lai RRF (TF-IDF + E5) | Slide | 20 | 0.80 | 0.95 (0.85-1.00) | 0.86 (0.72-0.97) | 100% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 20 | 0.90 | 1.00 (1.00-1.00) | 0.94 (0.84-1.00) | 95% |

## Chỉ câu có đáp án ≤ 300 giây

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 15 | 0.67 | 0.93 (0.80-1.00) | 0.80 (0.63-0.93) | 79% |
| TF-IDF | Slide | 15 | 0.73 | 1.00 (1.00-1.00) | 0.84 (0.69-0.97) | 100% |
| TF-IDF | Kết hợp | 15 | 0.80 | 1.00 (1.00-1.00) | 0.90 (0.80-1.00) | 87% |
| Multilingual E5 | Lời nói | 15 | 0.67 | 0.87 (0.67-1.00) | 0.76 (0.57-0.92) | 93% |
| Multilingual E5 | Slide | 15 | 0.80 | 0.93 (0.80-1.00) | 0.87 (0.70-1.00) | 100% |
| Multilingual E5 | Kết hợp | 15 | 0.93 | 0.93 (0.80-1.00) | 0.94 (0.83-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 15 | 0.60 | 0.93 (0.80-1.00) | 0.74 (0.57-0.90) | 80% |
| Lai RRF (TF-IDF + E5) | Slide | 15 | 0.87 | 0.93 (0.80-1.00) | 0.89 (0.73-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 15 | 0.87 | 1.00 (1.00-1.00) | 0.92 (0.80-1.00) | 93% |

## Câu từ khóa

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 10 | 0.60 | 0.70 (0.40-1.00) | 0.65 (0.35-0.90) | 86% |
| TF-IDF | Slide | 10 | 1.00 | 1.00 (1.00-1.00) | 1.00 (1.00-1.00) | 100% |
| TF-IDF | Kết hợp | 10 | 1.00 | 1.00 (1.00-1.00) | 1.00 (1.00-1.00) | 90% |
| Multilingual E5 | Lời nói | 10 | 0.50 | 0.90 (0.70-1.00) | 0.65 (0.43-0.87) | 100% |
| Multilingual E5 | Slide | 10 | 0.90 | 0.90 (0.70-1.00) | 0.90 (0.70-1.00) | 100% |
| Multilingual E5 | Kết hợp | 10 | 0.90 | 1.00 (1.00-1.00) | 0.95 (0.85-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 10 | 0.60 | 0.90 (0.70-1.00) | 0.71 (0.47-0.93) | 90% |
| Lai RRF (TF-IDF + E5) | Slide | 10 | 0.90 | 0.90 (0.70-1.00) | 0.90 (0.70-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 10 | 1.00 | 1.00 (1.00-1.00) | 1.00 (1.00-1.00) | 90% |

## Câu diễn đạt lại

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 10 | 0.60 | 1.00 (1.00-1.00) | 0.80 (0.65-0.95) | 70% |
| TF-IDF | Slide | 10 | 0.40 | 0.80 (0.50-1.00) | 0.56 (0.31-0.80) | 100% |
| TF-IDF | Kết hợp | 10 | 0.60 | 1.00 (1.00-1.00) | 0.80 (0.65-0.95) | 80% |
| Multilingual E5 | Lời nói | 10 | 0.80 | 0.90 (0.70-1.00) | 0.85 (0.63-1.00) | 90% |
| Multilingual E5 | Slide | 10 | 0.60 | 1.00 (1.00-1.00) | 0.78 (0.62-0.95) | 100% |
| Multilingual E5 | Kết hợp | 10 | 0.80 | 0.90 (0.70-1.00) | 0.86 (0.68-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 10 | 0.60 | 1.00 (1.00-1.00) | 0.75 (0.55-0.93) | 80% |
| Lai RRF (TF-IDF + E5) | Slide | 10 | 0.70 | 1.00 (1.00-1.00) | 0.82 (0.63-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 10 | 0.80 | 1.00 (1.00-1.00) | 0.88 (0.70-1.00) | 100% |

## Thời gian truy vấn (đã nạp mô hình và chỉ mục)

| Phương pháp | Nguồn | Trung vị (ms) | p95 (ms) |
|---|---|---:|---:|
| TF-IDF | Lời nói | 5.6 | 6.9 |
| TF-IDF | Slide | 4.8 | 6.0 |
| TF-IDF | Kết hợp | 5.6 | 6.5 |
| Multilingual E5 | Lời nói | 13.0 | 14.8 |
| Multilingual E5 | Slide | 13.0 | 15.6 |
| Multilingual E5 | Kết hợp | 12.6 | 15.0 |
| Lai RRF (TF-IDF + E5) | Lời nói | 17.7 | 20.3 |
| Lai RRF (TF-IDF + E5) | Slide | 17.6 | 20.0 |
| Lai RRF (TF-IDF + E5) | Kết hợp | 17.8 | 20.3 |

## So sánh cặp E5 − TF-IDF (theo reciprocal rank)

| Nguồn | Chênh lệch trung bình (KTC 95%) | E5 tốt hơn | TF-IDF tốt hơn | Hòa |
|---|---:|---:|---:|---:|

## Độ nhạy theo quy tắc chấm

| Phương pháp | Nguồn | Success@5 chính | Giao bất kỳ | Đoạn nằm ≥80% trong đáp án |
|---|---|---:|---:|---:|
| TF-IDF | Lời nói | 0.85 | 0.85 | 0.80 |
| TF-IDF | Slide | 0.90 | 0.90 | 0.90 |
| TF-IDF | Kết hợp | 1.00 | 1.00 | 0.90 |
| Multilingual E5 | Lời nói | 0.90 | 0.90 | 0.90 |
| Multilingual E5 | Slide | 0.95 | 1.00 | 0.85 |
| Multilingual E5 | Kết hợp | 0.95 | 0.95 | 0.95 |
| Lai RRF (TF-IDF + E5) | Lời nói | 0.95 | 0.95 | 0.90 |
| Lai RRF (TF-IDF + E5) | Slide | 0.95 | 1.00 | 0.90 |
| Lai RRF (TF-IDF + E5) | Kết hợp | 1.00 | 1.00 | 1.00 |

## Câu trượt top 5: 11 lượt

Chi tiết ở `pilot_errors.csv`. Cột `goi_y_tu_dong` chỉ là gợi ý; nhóm cần điền `loai_loi_nguoi_xac_nhan`.

Với 20 câu, khoảng tin cậy rất rộng. Đây là tập development nên không dùng để kết luận chất lượng cuối cùng.

## Phạm vi tìm: chỉ trong bài chứa đáp án

Phương pháp lai: Reciprocal Rank Fusion, k = 60 (giá trị của bài báo gốc, chốt trước khi chạy, không dò).

## So sánh cặp trên cùng câu hỏi (bootstrap theo câu)

| Nguồn | Cặp | Chênh MRR@10 (KTC 95%) | Chênh Success@5 (KTC 95%) | Trước tốt hơn | Sau tốt hơn | Hòa |
|---|---|---:|---:|---:|---:|---:|
| Lời nói | Lai RRF (TF-IDF + E5) − TF-IDF | +0.005 (-0.11 đến +0.12) | +0.100 (+0.00 đến +0.25) | 5 | 4 | 11 |
| Lời nói | Lai RRF (TF-IDF + E5) − Multilingual E5 | -0.020 (-0.15 đến +0.11) | +0.050 (+0.00 đến +0.15) | 3 | 4 | 13 |
| Lời nói | Multilingual E5 − TF-IDF | +0.024 (-0.13 đến +0.18) | +0.050 (-0.10 đến +0.20) | 7 | 4 | 9 |
| Slide | Lai RRF (TF-IDF + E5) − TF-IDF | +0.079 (-0.07 đến +0.23) | +0.050 (-0.10 đến +0.25) | 5 | 1 | 14 |
| Slide | Lai RRF (TF-IDF + E5) − Multilingual E5 | +0.017 (-0.03 đến +0.07) | +0.000 (+0.00 đến +0.00) | 1 | 1 | 18 |
| Slide | Multilingual E5 − TF-IDF | +0.062 (-0.09 đến +0.20) | +0.050 (-0.10 đến +0.25) | 5 | 1 | 14 |
| Kết hợp | Lai RRF (TF-IDF + E5) − TF-IDF | +0.037 (-0.03 đến +0.11) | +0.000 (+0.00 đến +0.00) | 2 | 1 | 17 |
| Kết hợp | Lai RRF (TF-IDF + E5) − Multilingual E5 | +0.030 (-0.05 đến +0.11) | +0.050 (+0.00 đến +0.15) | 3 | 1 | 16 |
| Kết hợp | Multilingual E5 − TF-IDF | +0.007 (-0.09 đến +0.10) | -0.050 (-0.15 đến +0.00) | 2 | 2 | 16 |

Khoảng tin cậy chứa 0 nghĩa là chưa đủ bằng chứng để nói phương pháp nào tốt hơn.
