# Kết quả đánh giá EVAL-pilot8-medium-test-all

Bộ câu hỏi: `data\pilots\queries_test.csv` (48 câu). Quy tắc đúng: cùng video và phần giao ≥ 50% khoảng ngắn hơn (đoạn hoặc đáp án). Lấy top 10, có lọc trùng như demo.

Hai thành viên cùng duyệt bản nháp do Claude soạn trong một buổi. Không có vòng kiểm tra chéo độc lập.

## Toàn bộ câu hỏi

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 48 | 0.29 | 0.65 (0.50-0.77) | 0.43 (0.33-0.55) | 100% |
| TF-IDF | Slide | 48 | 0.19 | 0.38 (0.23-0.52) | 0.27 (0.16-0.38) | 86% |
| TF-IDF | Kết hợp | 48 | 0.38 | 0.71 (0.58-0.83) | 0.50 (0.39-0.62) | 95% |
| Multilingual E5 | Lời nói | 48 | 0.25 | 0.58 (0.44-0.73) | 0.41 (0.31-0.52) | 97% |
| Multilingual E5 | Slide | 48 | 0.29 | 0.46 (0.31-0.60) | 0.36 (0.24-0.48) | 96% |
| Multilingual E5 | Kết hợp | 48 | 0.40 | 0.69 (0.54-0.81) | 0.52 (0.39-0.64) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 48 | 0.23 | 0.67 (0.52-0.79) | 0.42 (0.32-0.52) | 95% |
| Lai RRF (TF-IDF + E5) | Slide | 48 | 0.27 | 0.44 (0.29-0.58) | 0.34 (0.22-0.47) | 91% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 48 | 0.46 | 0.79 (0.67-0.90) | 0.59 (0.47-0.70) | 98% |

## Chỉ câu có đáp án ≤ 300 giây

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 30 | 0.30 | 0.63 (0.47-0.80) | 0.44 (0.30-0.58) | 100% |
| TF-IDF | Slide | 30 | 0.17 | 0.30 (0.13-0.47) | 0.23 (0.10-0.37) | 80% |
| TF-IDF | Kết hợp | 30 | 0.33 | 0.73 (0.57-0.90) | 0.48 (0.34-0.62) | 92% |
| Multilingual E5 | Lời nói | 30 | 0.20 | 0.53 (0.37-0.70) | 0.38 (0.26-0.51) | 100% |
| Multilingual E5 | Slide | 30 | 0.20 | 0.40 (0.23-0.57) | 0.28 (0.14-0.42) | 93% |
| Multilingual E5 | Kết hợp | 30 | 0.30 | 0.60 (0.43-0.77) | 0.43 (0.28-0.57) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 30 | 0.20 | 0.67 (0.50-0.83) | 0.40 (0.29-0.53) | 100% |
| Lai RRF (TF-IDF + E5) | Slide | 30 | 0.27 | 0.37 (0.20-0.53) | 0.31 (0.16-0.47) | 85% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 30 | 0.43 | 0.77 (0.60-0.90) | 0.56 (0.42-0.71) | 96% |

## Câu từ khóa

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 24 | 0.33 | 0.62 (0.42-0.79) | 0.47 (0.30-0.63) | 100% |
| TF-IDF | Slide | 24 | 0.38 | 0.71 (0.50-0.88) | 0.51 (0.35-0.67) | 83% |
| TF-IDF | Kết hợp | 24 | 0.58 | 0.92 (0.79-1.00) | 0.71 (0.56-0.85) | 91% |
| Multilingual E5 | Lời nói | 24 | 0.25 | 0.67 (0.46-0.83) | 0.45 (0.31-0.60) | 95% |
| Multilingual E5 | Slide | 24 | 0.58 | 0.75 (0.58-0.92) | 0.65 (0.48-0.82) | 95% |
| Multilingual E5 | Kết hợp | 24 | 0.62 | 0.92 (0.79-1.00) | 0.75 (0.60-0.89) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 24 | 0.25 | 0.75 (0.58-0.92) | 0.46 (0.31-0.60) | 89% |
| Lai RRF (TF-IDF + E5) | Slide | 24 | 0.54 | 0.79 (0.62-0.96) | 0.64 (0.47-0.80) | 89% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 24 | 0.62 | 1.00 (1.00-1.00) | 0.77 (0.65-0.89) | 96% |

## Câu diễn đạt lại

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 24 | 0.25 | 0.67 (0.46-0.83) | 0.40 (0.26-0.55) | 100% |
| TF-IDF | Slide | 24 | 0.00 | 0.04 (0.00-0.12) | 0.03 (0.00-0.06) | 100% |
| TF-IDF | Kết hợp | 24 | 0.17 | 0.50 (0.29-0.71) | 0.29 (0.16-0.43) | 100% |
| Multilingual E5 | Lời nói | 24 | 0.25 | 0.50 (0.29-0.71) | 0.37 (0.22-0.53) | 100% |
| Multilingual E5 | Slide | 24 | 0.00 | 0.17 (0.04-0.33) | 0.07 (0.01-0.13) | 100% |
| Multilingual E5 | Kết hợp | 24 | 0.17 | 0.46 (0.25-0.67) | 0.28 (0.15-0.43) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 24 | 0.21 | 0.58 (0.38-0.79) | 0.38 (0.24-0.52) | 100% |
| Lai RRF (TF-IDF + E5) | Slide | 24 | 0.00 | 0.08 (0.00-0.21) | 0.04 (0.00-0.10) | 100% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 24 | 0.29 | 0.58 (0.38-0.79) | 0.40 (0.24-0.56) | 100% |

## Thời gian truy vấn (đã nạp mô hình và chỉ mục)

| Phương pháp | Nguồn | Trung vị (ms) | p95 (ms) |
|---|---|---:|---:|
| TF-IDF | Lời nói | 13.3 | 19.3 |
| TF-IDF | Slide | 12.9 | 14.4 |
| TF-IDF | Kết hợp | 15.6 | 19.9 |
| Multilingual E5 | Lời nói | 29.1 | 33.8 |
| Multilingual E5 | Slide | 31.2 | 43.6 |
| Multilingual E5 | Kết hợp | 29.4 | 48.6 |
| Lai RRF (TF-IDF + E5) | Lời nói | 49.8 | 81.1 |
| Lai RRF (TF-IDF + E5) | Slide | 48.0 | 65.9 |
| Lai RRF (TF-IDF + E5) | Kết hợp | 47.9 | 55.3 |

## So sánh cặp E5 − TF-IDF (theo reciprocal rank)

| Nguồn | Chênh lệch trung bình (KTC 95%) | E5 tốt hơn | TF-IDF tốt hơn | Hòa |
|---|---:|---:|---:|---:|

## Độ nhạy theo quy tắc chấm

| Phương pháp | Nguồn | Success@5 chính | Giao bất kỳ | Đoạn nằm ≥80% trong đáp án |
|---|---|---:|---:|---:|
| TF-IDF | Lời nói | 0.65 | 0.67 | 0.62 |
| TF-IDF | Slide | 0.38 | 0.42 | 0.29 |
| TF-IDF | Kết hợp | 0.71 | 0.73 | 0.62 |
| Multilingual E5 | Lời nói | 0.58 | 0.60 | 0.56 |
| Multilingual E5 | Slide | 0.46 | 0.48 | 0.38 |
| Multilingual E5 | Kết hợp | 0.69 | 0.69 | 0.65 |
| Lai RRF (TF-IDF + E5) | Lời nói | 0.67 | 0.69 | 0.65 |
| Lai RRF (TF-IDF + E5) | Slide | 0.44 | 0.46 | 0.38 |
| Lai RRF (TF-IDF + E5) | Kết hợp | 0.79 | 0.81 | 0.73 |

## Câu trượt top 5: 175 lượt

Chi tiết ở `pilot_errors.csv`. Cột `goi_y_tu_dong` chỉ là gợi ý; nhóm cần điền `loai_loi_nguoi_xac_nhan`.

Với 20 câu, khoảng tin cậy rất rộng. Đây là tập development nên không dùng để kết luận chất lượng cuối cùng.

## Phạm vi tìm: toàn bộ các bài

Phương pháp lai: Reciprocal Rank Fusion, k = 60 (giá trị của bài báo gốc, chốt trước khi chạy, không dò).

## So sánh cặp trên cùng câu hỏi (bootstrap theo câu)

| Nguồn | Cặp | Chênh MRR@10 (KTC 95%) | Chênh Success@5 (KTC 95%) | Trước tốt hơn | Sau tốt hơn | Hòa |
|---|---|---:|---:|---:|---:|---:|
| Lời nói | Lai RRF (TF-IDF + E5) − TF-IDF | -0.019 (-0.10 đến +0.05) | +0.021 (-0.08 đến +0.12) | 12 | 12 | 24 |
| Lời nói | Lai RRF (TF-IDF + E5) − Multilingual E5 | +0.004 (-0.09 đến +0.09) | +0.083 (+0.00 đến +0.19) | 16 | 13 | 19 |
| Lời nói | Multilingual E5 − TF-IDF | -0.023 (-0.14 đến +0.10) | -0.062 (-0.21 đến +0.08) | 13 | 17 | 18 |
| Slide | Lai RRF (TF-IDF + E5) − TF-IDF | +0.074 (+0.02 đến +0.14) | +0.062 (+0.00 đến +0.15) | 11 | 3 | 34 |
| Slide | Lai RRF (TF-IDF + E5) − Multilingual E5 | -0.017 (-0.08 đến +0.05) | -0.021 (-0.10 đến +0.06) | 5 | 8 | 35 |
| Slide | Multilingual E5 − TF-IDF | +0.090 (-0.00 đến +0.18) | +0.083 (+0.00 đến +0.19) | 13 | 6 | 29 |
| Kết hợp | Lai RRF (TF-IDF + E5) − TF-IDF | +0.087 (-0.01 đến +0.18) | +0.083 (-0.02 đến +0.21) | 18 | 6 | 24 |
| Kết hợp | Lai RRF (TF-IDF + E5) − Multilingual E5 | +0.071 (-0.03 đến +0.17) | +0.104 (+0.00 đến +0.21) | 16 | 8 | 24 |
| Kết hợp | Multilingual E5 − TF-IDF | +0.016 (-0.12 đến +0.15) | -0.021 (-0.17 đến +0.12) | 15 | 16 | 17 |

Khoảng tin cậy chứa 0 nghĩa là chưa đủ bằng chứng để nói phương pháp nào tốt hơn.
