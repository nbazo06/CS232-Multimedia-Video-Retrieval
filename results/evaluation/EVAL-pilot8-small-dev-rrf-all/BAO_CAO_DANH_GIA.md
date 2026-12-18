# Kết quả đánh giá EVAL-pilot8-small-dev-rrf-all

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
| Lai RRF (TF-IDF + E5) | Lời nói | 20 | 0.40 | 0.80 (0.60-0.95) | 0.56 (0.38-0.73) | 75% |
| Lai RRF (TF-IDF + E5) | Slide | 20 | 0.70 | 0.85 (0.70-1.00) | 0.74 (0.56-0.91) | 100% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 20 | 0.80 | 0.95 (0.85-1.00) | 0.87 (0.74-0.97) | 85% |

## Chỉ câu có đáp án ≤ 300 giây

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 15 | 0.47 | 0.73 (0.47-0.93) | 0.61 (0.42-0.81) | 79% |
| TF-IDF | Slide | 15 | 0.60 | 0.93 (0.80-1.00) | 0.71 (0.52-0.89) | 100% |
| TF-IDF | Kết hợp | 15 | 0.73 | 1.00 (1.00-1.00) | 0.87 (0.77-0.97) | 80% |
| Multilingual E5 | Lời nói | 15 | 0.40 | 0.80 (0.60-1.00) | 0.55 (0.35-0.75) | 92% |
| Multilingual E5 | Slide | 15 | 0.67 | 0.87 (0.67-1.00) | 0.75 (0.56-0.93) | 100% |
| Multilingual E5 | Kết hợp | 15 | 0.87 | 0.93 (0.80-1.00) | 0.91 (0.78-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 15 | 0.33 | 0.87 (0.67-1.00) | 0.54 (0.37-0.73) | 77% |
| Lai RRF (TF-IDF + E5) | Slide | 15 | 0.73 | 0.93 (0.80-1.00) | 0.79 (0.60-0.96) | 100% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 15 | 0.87 | 1.00 (1.00-1.00) | 0.92 (0.81-1.00) | 87% |

## Câu từ khóa

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 10 | 0.40 | 0.50 (0.20-0.80) | 0.47 (0.20-0.75) | 86% |
| TF-IDF | Slide | 10 | 0.90 | 1.00 (1.00-1.00) | 0.93 (0.78-1.00) | 100% |
| TF-IDF | Kết hợp | 10 | 1.00 | 1.00 (1.00-1.00) | 1.00 (1.00-1.00) | 90% |
| Multilingual E5 | Lời nói | 10 | 0.40 | 0.50 (0.20-0.80) | 0.45 (0.15-0.75) | 100% |
| Multilingual E5 | Slide | 10 | 0.80 | 0.90 (0.70-1.00) | 0.85 (0.60-1.00) | 100% |
| Multilingual E5 | Kết hợp | 10 | 0.90 | 1.00 (1.00-1.00) | 0.95 (0.85-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 10 | 0.40 | 0.60 (0.30-0.90) | 0.47 (0.20-0.75) | 83% |
| Lai RRF (TF-IDF + E5) | Slide | 10 | 0.80 | 0.90 (0.70-1.00) | 0.83 (0.60-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 10 | 1.00 | 1.00 (1.00-1.00) | 1.00 (1.00-1.00) | 90% |

## Câu diễn đạt lại

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 10 | 0.60 | 0.90 (0.70-1.00) | 0.75 (0.53-0.95) | 70% |
| TF-IDF | Slide | 10 | 0.30 | 0.70 (0.40-1.00) | 0.44 (0.21-0.69) | 100% |
| TF-IDF | Kết hợp | 10 | 0.40 | 0.90 (0.70-1.00) | 0.65 (0.45-0.85) | 78% |
| Multilingual E5 | Lời nói | 10 | 0.50 | 1.00 (1.00-1.00) | 0.68 (0.47-0.88) | 80% |
| Multilingual E5 | Slide | 10 | 0.50 | 0.70 (0.40-1.00) | 0.58 (0.31-0.85) | 100% |
| Multilingual E5 | Kết hợp | 10 | 0.70 | 0.70 (0.40-1.00) | 0.73 (0.45-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 10 | 0.40 | 1.00 (1.00-1.00) | 0.64 (0.46-0.83) | 70% |
| Lai RRF (TF-IDF + E5) | Slide | 10 | 0.60 | 0.80 (0.50-1.00) | 0.65 (0.37-0.92) | 100% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 10 | 0.60 | 0.90 (0.70-1.00) | 0.73 (0.51-0.93) | 80% |

## Thời gian truy vấn (đã nạp mô hình và chỉ mục)

| Phương pháp | Nguồn | Trung vị (ms) | p95 (ms) |
|---|---|---:|---:|
| TF-IDF | Lời nói | 7.3 | 8.4 |
| TF-IDF | Slide | 6.8 | 7.6 |
| TF-IDF | Kết hợp | 7.4 | 8.2 |
| Multilingual E5 | Lời nói | 14.9 | 17.0 |
| Multilingual E5 | Slide | 15.9 | 18.0 |
| Multilingual E5 | Kết hợp | 15.8 | 17.4 |
| Lai RRF (TF-IDF + E5) | Lời nói | 27.5 | 30.2 |
| Lai RRF (TF-IDF + E5) | Slide | 27.8 | 30.2 |
| Lai RRF (TF-IDF + E5) | Kết hợp | 27.9 | 30.2 |

## So sánh cặp E5 − TF-IDF (theo reciprocal rank)

| Nguồn | Chênh lệch trung bình (KTC 95%) | E5 tốt hơn | TF-IDF tốt hơn | Hòa |
|---|---:|---:|---:|---:|

## Độ nhạy theo quy tắc chấm

| Phương pháp | Nguồn | Success@5 chính | Giao bất kỳ | Đoạn nằm ≥80% trong đáp án |
|---|---|---:|---:|---:|
| TF-IDF | Lời nói | 0.70 | 0.70 | 0.50 |
| TF-IDF | Slide | 0.85 | 0.85 | 0.85 |
| TF-IDF | Kết hợp | 0.95 | 0.95 | 0.80 |
| Multilingual E5 | Lời nói | 0.75 | 0.75 | 0.65 |
| Multilingual E5 | Slide | 0.80 | 0.90 | 0.75 |
| Multilingual E5 | Kết hợp | 0.85 | 0.90 | 0.85 |
| Lai RRF (TF-IDF + E5) | Lời nói | 0.80 | 0.80 | 0.65 |
| Lai RRF (TF-IDF + E5) | Slide | 0.85 | 0.90 | 0.80 |
| Lai RRF (TF-IDF + E5) | Kết hợp | 0.95 | 0.95 | 0.85 |

## Câu trượt top 5: 30 lượt

Chi tiết ở `pilot_errors.csv`. Cột `goi_y_tu_dong` chỉ là gợi ý; nhóm cần điền `loai_loi_nguoi_xac_nhan`.

Với 20 câu, khoảng tin cậy rất rộng. Đây là tập development nên không dùng để kết luận chất lượng cuối cùng.

## Phạm vi tìm: toàn bộ các bài

Phương pháp lai: Reciprocal Rank Fusion, k = 60 (giá trị của bài báo gốc, chốt trước khi chạy, không dò).

## So sánh cặp trên cùng câu hỏi (bootstrap theo câu)

| Nguồn | Cặp | Chênh MRR@10 (KTC 95%) | Chênh Success@5 (KTC 95%) | Trước tốt hơn | Sau tốt hơn | Hòa |
|---|---|---:|---:|---:|---:|---:|
| Lời nói | Lai RRF (TF-IDF + E5) − TF-IDF | -0.052 (-0.18 đến +0.09) | +0.100 (+0.00 đến +0.25) | 3 | 6 | 11 |
| Lời nói | Lai RRF (TF-IDF + E5) − Multilingual E5 | -0.006 (-0.10 đến +0.08) | +0.050 (+0.00 đến +0.15) | 4 | 3 | 13 |
| Lời nói | Multilingual E5 − TF-IDF | -0.046 (-0.19 đến +0.07) | +0.050 (-0.10 đến +0.20) | 4 | 5 | 11 |
| Slide | Lai RRF (TF-IDF + E5) − TF-IDF | +0.062 (-0.10 đến +0.22) | +0.000 (-0.15 đến +0.15) | 4 | 1 | 15 |
| Slide | Lai RRF (TF-IDF + E5) − Multilingual E5 | +0.028 (-0.03 đến +0.13) | +0.050 (+0.00 đến +0.15) | 1 | 2 | 17 |
| Slide | Multilingual E5 − TF-IDF | +0.033 (-0.11 đến +0.16) | -0.050 (-0.15 đến +0.00) | 4 | 1 | 15 |
| Kết hợp | Lai RRF (TF-IDF + E5) − TF-IDF | +0.041 (-0.03 đến +0.12) | +0.000 (+0.00 đến +0.00) | 3 | 2 | 15 |
| Kết hợp | Lai RRF (TF-IDF + E5) − Multilingual E5 | +0.027 (-0.05 đến +0.10) | +0.100 (+0.00 đến +0.25) | 4 | 1 | 15 |
| Kết hợp | Multilingual E5 − TF-IDF | +0.014 (-0.09 đến +0.12) | -0.100 (-0.25 đến +0.00) | 3 | 3 | 14 |

Khoảng tin cậy chứa 0 nghĩa là chưa đủ bằng chứng để nói phương pháp nào tốt hơn.
