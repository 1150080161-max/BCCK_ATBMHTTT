# Dữ kiện chốt để viết báo cáo Word

## Đề xuất tên
Khung đánh giá rủi ro an toàn thông tin trong môi trường IoT dựa trên MADM: tái lập và phân tích tính đơn điệu.

## Phạm vi
Kế thừa survey DOI 10.1016/j.cose.2025.104456 và chọn mô hình MADM từ tài liệu tham khảo DOI 10.5220/0013081700003899. Không gọi survey là paper có dataset, không khẳng định tái lập SLR. Tiếp nối đề tài giữa kỳ Smart Lab nhưng case thực nghiệm công bố là IoMT; kết quả không chứng minh triển khai trên Smart Lab thật. OSCAL là nguồn danh mục kiểm soát thầy cấp.

## Kết quả
- EXP01: 3 nhóm, n=20 thiết bị theo số lượng bài; Table 10: MAE SAW 0.0000329390; WP 0.00000114703, thứ hạng trùng 3/3 cả hai; Table 7 là biến thể sai khác trọng số, báo cáo riêng.
- EXP02: sáu phương pháp trên cùng case. AHP và MARCOS thích nghi, không tái lập fuzzy/IMPSO.
- EXP03: ba seed cố định 127/2026/42; 100 lần nhiễu trọng số mỗi seed, không phải cross-validation.
- EXP04: mô hình đầy đủ: WP 60/60 vi phạm đơn điệu; SAW và MADM-Mono 0/60. Đánh giá thuộc tính toán học, không phải accuracy.
- EXP08: ba nguồn công bố, 31 dòng, cùng đặc tả rút gọn, c=.25/.5/.75; ở c=.5, WP 620/620 vi phạm, Mono và SAW 0/620. Dữ liệu Huda là severity rating, không gọi là CVSS.
- Kendall tau-b c=.5: Waqdan WP/Mono rút gọn cùng 0.3333; Nadifi WP 0.8641, Mono 0.8967, Traditional 1.0; Huda WP 0.5472, Mono 1.0 (SAW cũng 1.0). Điểm tham chiếu Huda là tích I/P/V nên đồng thuận hoàn hảo là hệ quả công thức, không xác nhận độc lập. Nadifi Traditional phù hợp reference vì cùng công thức I×P; không khẳng định Mono thắng mọi phương pháp.
- OSCAL 1.196 control, 20 họ, phiên bản catalog 5.2.0, SHA-256 xác minh đúng file gốc.
- Đo runtime và Python allocation: dùng bảng results/runtime.csv, results/transfer_runtime.csv của lần chạy được đóng gói, không trích số từ lần khác.

## Phần còn lại khi viết Word
Chờ file mẫu của người dùng, xác nhận thông tin trang bìa và quy định hình thức. Có thể triển khai 7 phần: mục tiêu; khảo sát; dữ liệu & khoảng trống; phương pháp; kiến trúc và thực nghiệm; kết quả & phân tích; kết luận. Không tạo PowerPoint theo yêu cầu mới.
