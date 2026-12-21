# Kết quả đánh giá EVAL-pilot8-small-test-all

Bộ câu hỏi: `data\pilots\queries_test.csv` (48 câu). Quy tắc đúng: cùng video và phần giao ≥ 50% khoảng ngắn hơn (đoạn hoặc đáp án). Lấy top 10, có lọc trùng như demo.

Hai thành viên cùng duyệt bản nháp do Claude soạn trong một buổi. Không có vòng kiểm tra chéo độc lập.

## Toàn bộ câu hỏi

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 48 | 0.23 | 0.50 (0.35-0.65) | 0.35 (0.24-0.46) | 94% |
| TF-IDF | Slide | 48 | 0.19 | 0.38 (0.23-0.52) | 0.27 (0.16-0.38) | 86% |
| TF-IDF | Kết hợp | 48 | 0.29 | 0.62 (0.48-0.75) | 0.43 (0.32-0.54) | 97% |
| Multilingual E5 | Lời nói | 48 | 0.29 | 0.58 (0.44-0.73) | 0.42 (0.31-0.54) | 97% |
| Multilingual E5 | Slide | 48 | 0.29 | 0.46 (0.31-0.60) | 0.36 (0.24-0.48) | 96% |
| Multilingual E5 | Kết hợp | 48 | 0.40 | 0.65 (0.52-0.77) | 0.50 (0.38-0.62) | 97% |
| Lai RRF (TF-IDF + E5) | Lời nói | 48 | 0.25 | 0.56 (0.42-0.71) | 0.40 (0.29-0.51) | 97% |
| Lai RRF (TF-IDF + E5) | Slide | 48 | 0.27 | 0.44 (0.29-0.58) | 0.34 (0.22-0.47) | 91% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 48 | 0.40 | 0.71 (0.58-0.83) | 0.53 (0.41-0.65) | 92% |

## Chỉ câu có đáp án ≤ 300 giây

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 30 | 0.27 | 0.53 (0.37-0.70) | 0.38 (0.25-0.53) | 100% |
| TF-IDF | Slide | 30 | 0.17 | 0.30 (0.13-0.47) | 0.23 (0.10-0.37) | 80% |
| TF-IDF | Kết hợp | 30 | 0.30 | 0.67 (0.50-0.83) | 0.43 (0.30-0.58) | 96% |
| Multilingual E5 | Lời nói | 30 | 0.27 | 0.57 (0.40-0.73) | 0.39 (0.25-0.54) | 100% |
| Multilingual E5 | Slide | 30 | 0.20 | 0.40 (0.23-0.57) | 0.28 (0.14-0.42) | 93% |
| Multilingual E5 | Kết hợp | 30 | 0.23 | 0.57 (0.40-0.73) | 0.37 (0.23-0.51) | 95% |
| Lai RRF (TF-IDF + E5) | Lời nói | 30 | 0.30 | 0.57 (0.40-0.73) | 0.41 (0.27-0.56) | 100% |
| Lai RRF (TF-IDF + E5) | Slide | 30 | 0.27 | 0.37 (0.20-0.53) | 0.31 (0.16-0.47) | 85% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 30 | 0.37 | 0.70 (0.53-0.87) | 0.52 (0.38-0.66) | 92% |

## Câu từ khóa

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 24 | 0.25 | 0.46 (0.25-0.67) | 0.35 (0.19-0.51) | 86% |
| TF-IDF | Slide | 24 | 0.38 | 0.71 (0.50-0.88) | 0.51 (0.35-0.67) | 83% |
| TF-IDF | Kết hợp | 24 | 0.46 | 0.83 (0.67-0.96) | 0.61 (0.46-0.76) | 95% |
| Multilingual E5 | Lời nói | 24 | 0.33 | 0.71 (0.50-0.88) | 0.49 (0.33-0.65) | 94% |
| Multilingual E5 | Slide | 24 | 0.58 | 0.75 (0.58-0.92) | 0.65 (0.48-0.82) | 95% |
| Multilingual E5 | Kết hợp | 24 | 0.54 | 0.92 (0.79-1.00) | 0.69 (0.55-0.83) | 96% |
| Lai RRF (TF-IDF + E5) | Lời nói | 24 | 0.29 | 0.58 (0.38-0.79) | 0.43 (0.27-0.59) | 95% |
| Lai RRF (TF-IDF + E5) | Slide | 24 | 0.54 | 0.79 (0.62-0.96) | 0.64 (0.47-0.80) | 89% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 24 | 0.50 | 1.00 (1.00-1.00) | 0.69 (0.57-0.82) | 92% |

## Câu diễn đạt lại

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 24 | 0.21 | 0.54 (0.33-0.75) | 0.34 (0.20-0.50) | 100% |
| TF-IDF | Slide | 24 | 0.00 | 0.04 (0.00-0.12) | 0.03 (0.00-0.06) | 100% |
| TF-IDF | Kết hợp | 24 | 0.12 | 0.42 (0.21-0.62) | 0.24 (0.13-0.38) | 100% |
| Multilingual E5 | Lời nói | 24 | 0.25 | 0.46 (0.25-0.67) | 0.36 (0.20-0.52) | 100% |
| Multilingual E5 | Slide | 24 | 0.00 | 0.17 (0.04-0.33) | 0.07 (0.01-0.13) | 100% |
| Multilingual E5 | Kết hợp | 24 | 0.25 | 0.38 (0.21-0.58) | 0.31 (0.15-0.48) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 24 | 0.21 | 0.54 (0.33-0.75) | 0.38 (0.23-0.53) | 100% |
| Lai RRF (TF-IDF + E5) | Slide | 24 | 0.00 | 0.08 (0.00-0.21) | 0.04 (0.00-0.10) | 100% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 24 | 0.29 | 0.42 (0.21-0.62) | 0.36 (0.20-0.54) | 94% |

## Thời gian truy vấn (đã nạp mô hình và chỉ mục)

| Phương pháp | Nguồn | Trung vị (ms) | p95 (ms) |
|---|---|---:|---:|
| TF-IDF | Lời nói | 14.1 | 22.6 |
| TF-IDF | Slide | 16.2 | 23.0 |
| TF-IDF | Kết hợp | 17.2 | 25.0 |
| Multilingual E5 | Lời nói | 30.6 | 35.5 |
| Multilingual E5 | Slide | 32.3 | 43.3 |
| Multilingual E5 | Kết hợp | 32.9 | 44.9 |
| Lai RRF (TF-IDF + E5) | Lời nói | 43.6 | 50.5 |
| Lai RRF (TF-IDF + E5) | Slide | 48.9 | 79.3 |
| Lai RRF (TF-IDF + E5) | Kết hợp | 48.8 | 54.2 |

## So sánh cặp E5 − TF-IDF (theo reciprocal rank)

| Nguồn | Chênh lệch trung bình (KTC 95%) | E5 tốt hơn | TF-IDF tốt hơn | Hòa |
|---|---:|---:|---:|---:|

## Độ nhạy theo quy tắc chấm

| Phương pháp | Nguồn | Success@5 chính | Giao bất kỳ | Đoạn nằm ≥80% trong đáp án |
|---|---|---:|---:|---:|
| TF-IDF | Lời nói | 0.50 | 0.54 | 0.46 |
| TF-IDF | Slide | 0.38 | 0.42 | 0.29 |
| TF-IDF | Kết hợp | 0.62 | 0.62 | 0.54 |
| Multilingual E5 | Lời nói | 0.58 | 0.60 | 0.56 |
| Multilingual E5 | Slide | 0.46 | 0.48 | 0.38 |
| Multilingual E5 | Kết hợp | 0.65 | 0.67 | 0.60 |
| Lai RRF (TF-IDF + E5) | Lời nói | 0.56 | 0.62 | 0.54 |
| Lai RRF (TF-IDF + E5) | Slide | 0.44 | 0.46 | 0.38 |
| Lai RRF (TF-IDF + E5) | Kết hợp | 0.71 | 0.73 | 0.65 |

## Câu trượt top 5: 197 lượt

Chi tiết ở `pilot_errors.csv`. Cột `goi_y_tu_dong` chỉ là gợi ý; nhóm cần điền `loai_loi_nguoi_xac_nhan`.

Với 20 câu, khoảng tin cậy rất rộng. Đây là tập development nên không dùng để kết luận chất lượng cuối cùng.

## Phạm vi tìm: toàn bộ các bài

Phương pháp lai: Reciprocal Rank Fusion, k = 60 (giá trị của bài báo gốc, chốt trước khi chạy, không dò).

## So sánh cặp trên cùng câu hỏi (bootstrap theo câu)

| Nguồn | Cặp | Chênh MRR@10 (KTC 95%) | Chênh Success@5 (KTC 95%) | Trước tốt hơn | Sau tốt hơn | Hòa |
|---|---|---:|---:|---:|---:|---:|
| Lời nói | Lai RRF (TF-IDF + E5) − TF-IDF | +0.055 (-0.03 đến +0.14) | +0.062 (-0.06 đến +0.19) | 20 | 6 | 22 |
| Lời nói | Lai RRF (TF-IDF + E5) − Multilingual E5 | -0.022 (-0.10 đến +0.06) | -0.021 (-0.12 đến +0.08) | 10 | 11 | 27 |
| Lời nói | Multilingual E5 − TF-IDF | +0.077 (-0.04 đến +0.19) | +0.083 (-0.06 đến +0.23) | 16 | 12 | 20 |
| Slide | Lai RRF (TF-IDF + E5) − TF-IDF | +0.074 (+0.02 đến +0.14) | +0.062 (+0.00 đến +0.15) | 11 | 3 | 34 |
| Slide | Lai RRF (TF-IDF + E5) − Multilingual E5 | -0.017 (-0.08 đến +0.05) | -0.021 (-0.10 đến +0.06) | 5 | 8 | 35 |
| Slide | Multilingual E5 − TF-IDF | +0.090 (-0.00 đến +0.18) | +0.083 (+0.00 đến +0.19) | 13 | 6 | 29 |
| Kết hợp | Lai RRF (TF-IDF + E5) − TF-IDF | +0.101 (+0.02 đến +0.18) | +0.083 (-0.02 đến +0.19) | 20 | 7 | 21 |
| Kết hợp | Lai RRF (TF-IDF + E5) − Multilingual E5 | +0.029 (-0.08 đến +0.13) | +0.062 (-0.04 đến +0.17) | 19 | 9 | 20 |
| Kết hợp | Multilingual E5 − TF-IDF | +0.072 (-0.06 đến +0.21) | +0.021 (-0.12 đến +0.17) | 19 | 15 | 14 |

Khoảng tin cậy chứa 0 nghĩa là chưa đủ bằng chứng để nói phương pháp nào tốt hơn.
