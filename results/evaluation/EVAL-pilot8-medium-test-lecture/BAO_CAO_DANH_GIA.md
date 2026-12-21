# Kết quả đánh giá EVAL-pilot8-medium-test-lecture

Bộ câu hỏi: `data\pilots\queries_test.csv` (48 câu). Quy tắc đúng: cùng video và phần giao ≥ 50% khoảng ngắn hơn (đoạn hoặc đáp án). Lấy top 10, có lọc trùng như demo.

Hai thành viên cùng duyệt bản nháp do Claude soạn trong một buổi. Không có vòng kiểm tra chéo độc lập.

## Toàn bộ câu hỏi

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 48 | 0.35 | 0.75 (0.62-0.88) | 0.51 (0.40-0.62) | 100% |
| TF-IDF | Slide | 48 | 0.21 | 0.42 (0.27-0.56) | 0.29 (0.19-0.41) | 86% |
| TF-IDF | Kết hợp | 48 | 0.48 | 0.88 (0.77-0.96) | 0.63 (0.53-0.74) | 96% |
| Multilingual E5 | Lời nói | 48 | 0.29 | 0.75 (0.62-0.88) | 0.47 (0.37-0.58) | 97% |
| Multilingual E5 | Slide | 48 | 0.35 | 0.67 (0.52-0.79) | 0.49 (0.38-0.61) | 94% |
| Multilingual E5 | Kết hợp | 48 | 0.46 | 0.83 (0.73-0.94) | 0.62 (0.51-0.73) | 98% |
| Lai RRF (TF-IDF + E5) | Lời nói | 48 | 0.33 | 0.75 (0.62-0.88) | 0.51 (0.40-0.62) | 95% |
| Lai RRF (TF-IDF + E5) | Slide | 48 | 0.33 | 0.65 (0.50-0.77) | 0.47 (0.35-0.59) | 91% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 48 | 0.58 | 0.90 (0.81-0.98) | 0.71 (0.61-0.81) | 98% |

## Chỉ câu có đáp án ≤ 300 giây

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 30 | 0.37 | 0.70 (0.53-0.87) | 0.52 (0.38-0.66) | 100% |
| TF-IDF | Slide | 30 | 0.17 | 0.30 (0.13-0.47) | 0.23 (0.11-0.38) | 80% |
| TF-IDF | Kết hợp | 30 | 0.47 | 0.87 (0.73-0.97) | 0.63 (0.50-0.76) | 93% |
| Multilingual E5 | Lời nói | 30 | 0.27 | 0.77 (0.60-0.90) | 0.47 (0.34-0.60) | 100% |
| Multilingual E5 | Slide | 30 | 0.27 | 0.57 (0.40-0.73) | 0.40 (0.26-0.55) | 89% |
| Multilingual E5 | Kết hợp | 30 | 0.40 | 0.80 (0.63-0.93) | 0.56 (0.43-0.70) | 96% |
| Lai RRF (TF-IDF + E5) | Lời nói | 30 | 0.33 | 0.73 (0.57-0.90) | 0.52 (0.39-0.65) | 100% |
| Lai RRF (TF-IDF + E5) | Slide | 30 | 0.30 | 0.53 (0.37-0.70) | 0.40 (0.24-0.56) | 81% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 30 | 0.57 | 0.87 (0.73-0.97) | 0.71 (0.58-0.83) | 96% |

## Câu từ khóa

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 24 | 0.33 | 0.67 (0.46-0.83) | 0.49 (0.33-0.65) | 100% |
| TF-IDF | Slide | 24 | 0.42 | 0.71 (0.50-0.88) | 0.53 (0.37-0.70) | 83% |
| TF-IDF | Kết hợp | 24 | 0.62 | 0.96 (0.88-1.00) | 0.75 (0.62-0.88) | 91% |
| Multilingual E5 | Lời nói | 24 | 0.29 | 0.79 (0.62-0.96) | 0.51 (0.36-0.65) | 95% |
| Multilingual E5 | Slide | 24 | 0.58 | 0.83 (0.67-0.96) | 0.71 (0.56-0.85) | 95% |
| Multilingual E5 | Kết hợp | 24 | 0.62 | 0.96 (0.88-1.00) | 0.76 (0.63-0.89) | 96% |
| Lai RRF (TF-IDF + E5) | Lời nói | 24 | 0.29 | 0.75 (0.58-0.92) | 0.50 (0.35-0.64) | 90% |
| Lai RRF (TF-IDF + E5) | Slide | 24 | 0.50 | 0.79 (0.62-0.96) | 0.62 (0.47-0.78) | 89% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 24 | 0.67 | 0.96 (0.88-1.00) | 0.80 (0.67-0.91) | 96% |

## Câu diễn đạt lại

| Phương pháp | Nguồn | Số câu | Success@1 | Success@5 (KTC 95%) | MRR@10 (KTC 95%) | Phát đúng mốc |
|---|---|---:|---:|---:|---:|---:|
| TF-IDF | Lời nói | 24 | 0.38 | 0.83 (0.67-0.96) | 0.54 (0.38-0.69) | 100% |
| TF-IDF | Slide | 24 | 0.00 | 0.12 (0.00-0.25) | 0.06 (0.00-0.12) | 100% |
| TF-IDF | Kết hợp | 24 | 0.33 | 0.79 (0.62-0.92) | 0.51 (0.36-0.66) | 100% |
| Multilingual E5 | Lời nói | 24 | 0.29 | 0.71 (0.50-0.88) | 0.44 (0.29-0.60) | 100% |
| Multilingual E5 | Slide | 24 | 0.12 | 0.50 (0.29-0.71) | 0.28 (0.16-0.42) | 93% |
| Multilingual E5 | Kết hợp | 24 | 0.29 | 0.71 (0.50-0.88) | 0.47 (0.33-0.62) | 100% |
| Lai RRF (TF-IDF + E5) | Lời nói | 24 | 0.38 | 0.75 (0.58-0.92) | 0.52 (0.37-0.67) | 100% |
| Lai RRF (TF-IDF + E5) | Slide | 24 | 0.17 | 0.50 (0.29-0.71) | 0.31 (0.17-0.46) | 93% |
| Lai RRF (TF-IDF + E5) | Kết hợp | 24 | 0.50 | 0.83 (0.67-0.96) | 0.62 (0.46-0.78) | 100% |

## Thời gian truy vấn (đã nạp mô hình và chỉ mục)

| Phương pháp | Nguồn | Trung vị (ms) | p95 (ms) |
|---|---|---:|---:|
| TF-IDF | Lời nói | 11.5 | 14.6 |
| TF-IDF | Slide | 9.9 | 13.0 |
| TF-IDF | Kết hợp | 11.7 | 13.1 |
| Multilingual E5 | Lời nói | 22.7 | 31.8 |
| Multilingual E5 | Slide | 23.3 | 32.8 |
| Multilingual E5 | Kết hợp | 21.8 | 26.1 |
| Lai RRF (TF-IDF + E5) | Lời nói | 31.7 | 39.0 |
| Lai RRF (TF-IDF + E5) | Slide | 32.4 | 39.0 |
| Lai RRF (TF-IDF + E5) | Kết hợp | 33.3 | 40.3 |

## So sánh cặp E5 − TF-IDF (theo reciprocal rank)

| Nguồn | Chênh lệch trung bình (KTC 95%) | E5 tốt hơn | TF-IDF tốt hơn | Hòa |
|---|---:|---:|---:|---:|

## Độ nhạy theo quy tắc chấm

| Phương pháp | Nguồn | Success@5 chính | Giao bất kỳ | Đoạn nằm ≥80% trong đáp án |
|---|---|---:|---:|---:|
| TF-IDF | Lời nói | 0.75 | 0.79 | 0.73 |
| TF-IDF | Slide | 0.42 | 0.50 | 0.33 |
| TF-IDF | Kết hợp | 0.88 | 0.92 | 0.81 |
| Multilingual E5 | Lời nói | 0.75 | 0.77 | 0.71 |
| Multilingual E5 | Slide | 0.67 | 0.71 | 0.56 |
| Multilingual E5 | Kết hợp | 0.83 | 0.90 | 0.77 |
| Lai RRF (TF-IDF + E5) | Lời nói | 0.75 | 0.77 | 0.73 |
| Lai RRF (TF-IDF + E5) | Slide | 0.65 | 0.73 | 0.58 |
| Lai RRF (TF-IDF + E5) | Kết hợp | 0.90 | 0.94 | 0.85 |

## Câu trượt top 5: 116 lượt

Chi tiết ở `pilot_errors.csv`. Cột `goi_y_tu_dong` chỉ là gợi ý; nhóm cần điền `loai_loi_nguoi_xac_nhan`.

Với 20 câu, khoảng tin cậy rất rộng. Đây là tập development nên không dùng để kết luận chất lượng cuối cùng.

## Phạm vi tìm: chỉ trong bài chứa đáp án

Phương pháp lai: Reciprocal Rank Fusion, k = 60 (giá trị của bài báo gốc, chốt trước khi chạy, không dò).

## So sánh cặp trên cùng câu hỏi (bootstrap theo câu)

| Nguồn | Cặp | Chênh MRR@10 (KTC 95%) | Chênh Success@5 (KTC 95%) | Trước tốt hơn | Sau tốt hơn | Hòa |
|---|---|---:|---:|---:|---:|---:|
| Lời nói | Lai RRF (TF-IDF + E5) − TF-IDF | -0.003 (-0.08 đến +0.07) | +0.000 (-0.08 đến +0.08) | 13 | 11 | 24 |
| Lời nói | Lai RRF (TF-IDF + E5) − Multilingual E5 | +0.037 (-0.06 đến +0.13) | +0.000 (-0.10 đến +0.10) | 15 | 13 | 20 |
| Lời nói | Multilingual E5 − TF-IDF | -0.040 (-0.16 đến +0.08) | +0.000 (-0.12 đến +0.12) | 13 | 16 | 19 |
| Slide | Lai RRF (TF-IDF + E5) − TF-IDF | +0.175 (+0.10 đến +0.26) | +0.229 (+0.12 đến +0.35) | 20 | 2 | 26 |
| Slide | Lai RRF (TF-IDF + E5) − Multilingual E5 | -0.025 (-0.10 đến +0.05) | -0.021 (-0.08 đến +0.04) | 5 | 7 | 36 |
| Slide | Multilingual E5 − TF-IDF | +0.200 (+0.09 đến +0.31) | +0.250 (+0.12 đến +0.40) | 22 | 6 | 20 |
| Kết hợp | Lai RRF (TF-IDF + E5) − TF-IDF | +0.080 (+0.00 đến +0.16) | +0.021 (-0.08 đến +0.12) | 18 | 5 | 25 |
| Kết hợp | Lai RRF (TF-IDF + E5) − Multilingual E5 | +0.093 (-0.01 đến +0.19) | +0.062 (+0.00 đến +0.15) | 17 | 9 | 22 |
| Kết hợp | Multilingual E5 − TF-IDF | -0.013 (-0.14 đến +0.11) | -0.042 (-0.17 đến +0.08) | 16 | 16 | 16 |

Khoảng tin cậy chứa 0 nghĩa là chưa đủ bằng chứng để nói phương pháp nào tốt hơn.
