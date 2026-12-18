# Kết quả đánh giá EVAL-pilot8-small-dev-rrf-lecture

Bộ câu hỏi: `data\pilots\queries_dev.csv` (20 câu). Quy tắc đúng: cùng video và phần giao ≥ 50% khoảng ngắn hơn (đoạn hoặc đáp án). Lấy top 10, có lọc trùng như demo.

## Toàn bộ câu hỏi

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 20 | 0.55 | 0.80 (0.60-0.95) | 0.68 (0.50-0.84) | 76% |
| TF-IDF | Slide | 20 | 0.70 | 0.90 (0.75-1.00) | 0.78 (0.61-0.93) | 100% |
| TF-IDF | Kết hợp | 20 | 0.90 | 1.00 (1.00-1.00) | 0.95 (0.88-1.00) | 80% |
| Multilingual E5 | Lời nói | 20 | 0.50 | 0.85 (0.70-1.00) | 0.66 (0.49-0.82) | 89% |
| Multilingual E5 | Slide | 20 | 0.75 | 0.95 (0.85-1.00) | 0.84 (0.71-0.95) | 100% |
| Multilingual E5 | Kết hợp | 20 | 0.85 | 0.95 (0.85-1.00) | 0.91 (0.80-1.00) | 95% |
| Lai RRF (TF-IDF + E5) | Lời nói | 20 | 0.45 | 0.90 (0.75-1.00) | 0.64 (0.48-0.79) | 79% |
| Lai RRF (TF-IDF + E5) | Slide | 20 | 0.80 | 0.95 (0.85-1.00) | 0.86 (0.72-0.97) | 100% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 20 | 0.95 | 1.00 (1.00-1.00) | 0.97 (0.90-1.00) | 85% |

## Chỉ câu có đáp án ≤ 300 giây

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 15 | 0.53 | 0.87 (0.67-1.00) | 0.70 (0.52-0.87) | 79% |
| TF-IDF | Slide | 15 | 0.73 | 1.00 (1.00-1.00) | 0.84 (0.69-0.97) | 100% |
| TF-IDF | Kết hợp | 15 | 0.87 | 1.00 (1.00-1.00) | 0.93 (0.83-1.00) | 80% |
| Multilingual E5 | Lời nói | 15 | 0.47 | 0.80 (0.60-1.00) | 0.63 (0.43-0.82) | 92% |
| Multilingual E5 | Slide | 15 | 0.80 | 0.93 (0.80-1.00) | 0.87 (0.70-1.00) | 100% |
| Multilingual E5 | Kết hợp | 15 | 0.87 | 0.93 (0.80-1.00) | 0.91 (0.78-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 15 | 0.40 | 0.87 (0.67-1.00) | 0.60 (0.42-0.78) | 79% |
| Lai RRF (TF-IDF + E5) | Slide | 15 | 0.87 | 0.93 (0.80-1.00) | 0.89 (0.73-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 15 | 0.93 | 1.00 (1.00-1.00) | 0.96 (0.87-1.00) | 87% |

## Câu từ khóa

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 10 | 0.40 | 0.60 (0.30-0.90) | 0.52 (0.25-0.77) | 86% |
| TF-IDF | Slide | 10 | 1.00 | 1.00 (1.00-1.00) | 1.00 (1.00-1.00) | 100% |
| TF-IDF | Kết hợp | 10 | 1.00 | 1.00 (1.00-1.00) | 1.00 (1.00-1.00) | 90% |
| Multilingual E5 | Lời nói | 10 | 0.40 | 0.70 (0.40-1.00) | 0.54 (0.29-0.80) | 100% |
| Multilingual E5 | Slide | 10 | 0.90 | 0.90 (0.70-1.00) | 0.90 (0.70-1.00) | 100% |
| Multilingual E5 | Kết hợp | 10 | 0.90 | 1.00 (1.00-1.00) | 0.95 (0.85-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 10 | 0.30 | 0.80 (0.50-1.00) | 0.49 (0.27-0.72) | 89% |
| Lai RRF (TF-IDF + E5) | Slide | 10 | 0.90 | 0.90 (0.70-1.00) | 0.90 (0.70-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 10 | 1.00 | 1.00 (1.00-1.00) | 1.00 (1.00-1.00) | 90% |

## Câu diễn đạt lại

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 10 | 0.70 | 1.00 (1.00-1.00) | 0.83 (0.67-1.00) | 70% |
| TF-IDF | Slide | 10 | 0.40 | 0.80 (0.50-1.00) | 0.56 (0.31-0.80) | 100% |
| TF-IDF | Kết hợp | 10 | 0.80 | 1.00 (1.00-1.00) | 0.90 (0.75-1.00) | 70% |
| Multilingual E5 | Lời nói | 10 | 0.60 | 1.00 (1.00-1.00) | 0.78 (0.60-0.95) | 80% |
| Multilingual E5 | Slide | 10 | 0.60 | 1.00 (1.00-1.00) | 0.78 (0.62-0.95) | 100% |
| Multilingual E5 | Kết hợp | 10 | 0.80 | 0.90 (0.70-1.00) | 0.87 (0.68-1.00) | 90% |
| Lai RRF (TF-IDF + E5) | Lời nói | 10 | 0.60 | 1.00 (1.00-1.00) | 0.78 (0.62-0.95) | 70% |
| Lai RRF (TF-IDF + E5) | Slide | 10 | 0.70 | 1.00 (1.00-1.00) | 0.82 (0.63-1.00) | 100% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 10 | 0.90 | 1.00 (1.00-1.00) | 0.93 (0.80-1.00) | 80% |

## Thời gian truy vấn (đã nạp mô hình và chỉ mục)

| Phương pháp | Nguồn | Trung vị (ms) | p95 (ms) |
|---|---|---:|---:|
| TF-IDF | Lời nói | 5.7 | 6.6 |
| TF-IDF | Slide | 5.2 | 6.2 |
| TF-IDF | Kết hợp | 6.1 | 7.3 |
| Multilingual E5 | Lời nói | 13.7 | 14.7 |
| Multilingual E5 | Slide | 13.3 | 15.8 |
| Multilingual E5 | Kết hợp | 13.8 | 16.0 |
| Lai RRF (TF-IDF + E5) | Lời nói | 17.9 | 23.4 |
| Lai RRF (TF-IDF + E5) | Slide | 18.3 | 20.7 |
| Lai RRF (TF-IDF + E5) | Kết hợp | 17.6 | 19.5 |

## So sánh cặp E5 − TF-IDF (theo reciprocal rank)

| Nguồn | Chênh lệch trung bình (KTC 95%) | E5 tốt hơn | TF-IDF tốt hơn | Hòa |
|---|---:|---:|---:|---:|

## Độ nhạy theo quy tắc chấm

| Phương pháp | Nguồn | Success@5 chính | Giao bất kỳ | Đoạn nằm ≥80% trong đáp án |
|---|---|---:|---:|---:|
| TF-IDF | Lời nói | 0.80 | 0.80 | 0.70 |
| TF-IDF | Slide | 0.90 | 0.90 | 0.90 |
| TF-IDF | Kết hợp | 1.00 | 1.00 | 0.90 |
| Multilingual E5 | Lời nói | 0.85 | 0.85 | 0.80 |
| Multilingual E5 | Slide | 0.95 | 1.00 | 0.85 |
| Multilingual E5 | Kết hợp | 0.95 | 1.00 | 0.90 |
| Lai RRF (TF-IDF + E5) | Lời nói | 0.90 | 0.90 | 0.75 |
| Lai RRF (TF-IDF + E5) | Slide | 0.95 | 1.00 | 0.90 |
| Lai RRF (TF-IDF + E5) | Kết hợp | 1.00 | 1.00 | 0.90 |

## Câu trượt top 5: 14 lượt

Chi tiết ở `pilot_errors.csv`. Cột `goi_y_tu_dong` chỉ là gợi ý; nhóm cần điền `loai_loi_nguoi_xac_nhan`.

Với 20 câu, khoảng tin cậy rất rộng. Đây là tập development nên không dùng để kết luận chất lượng cuối cùng.

## Phạm vi tìm: chỉ trong bài chứa đáp án

Phương pháp lai: Reciprocal Rank Fusion, k = 60 (giá trị của bài báo gốc, chốt trước khi chạy, không dò).

## So sánh cặp trên cùng câu hỏi (bootstrap theo câu)

| Nguồn | Cặp | Chênh MRR@10 (KTC 95%) | Chênh Success@5 (KTC 95%) | Trước tốt hơn | Sau tốt hơn | Hòa |
|---|---|---:|---:|---:|---:|---:|
| Lời nói | Lai RRF (TF-IDF + E5) − TF-IDF | -0.038 (-0.16 đến +0.08) | +0.100 (+0.00 đến +0.25) | 4 | 6 | 10 |
| Lời nói | Lai RRF (TF-IDF + E5) − Multilingual E5 | -0.020 (-0.11 đến +0.07) | +0.050 (+0.00 đến +0.15) | 4 | 4 | 12 |
| Lời nói | Multilingual E5 − TF-IDF | -0.018 (-0.15 đến +0.10) | +0.050 (-0.10 đến +0.20) | 4 | 4 | 12 |
| Slide | Lai RRF (TF-IDF + E5) − TF-IDF | +0.079 (-0.07 đến +0.23) | +0.050 (-0.10 đến +0.25) | 5 | 1 | 14 |
| Slide | Lai RRF (TF-IDF + E5) − Multilingual E5 | +0.017 (-0.03 đến +0.07) | +0.000 (+0.00 đến +0.00) | 1 | 1 | 18 |
| Slide | Multilingual E5 − TF-IDF | +0.062 (-0.09 đến +0.20) | +0.050 (-0.10 đến +0.25) | 5 | 1 | 14 |
| Kết hợp | Lai RRF (TF-IDF + E5) − TF-IDF | +0.017 (-0.03 đến +0.07) | +0.000 (+0.00 đến +0.00) | 1 | 1 | 18 |
| Kết hợp | Lai RRF (TF-IDF + E5) − Multilingual E5 | +0.058 (+0.00 đến +0.13) | +0.050 (+0.00 đến +0.15) | 3 | 0 | 17 |
| Kết hợp | Multilingual E5 − TF-IDF | -0.042 (-0.13 đến +0.05) | -0.050 (-0.15 đến +0.00) | 1 | 3 | 16 |

Khoảng tin cậy chứa 0 nghĩa là chưa đủ bằng chứng để nói phương pháp nào tốt hơn.
