# Kiểm tra nguồn dữ liệu
Đối chiếu: 26/12/2026. Chỉ dùng số liệu đã công bố; không tải hoặc chạy công cụ tấn công.

| Nguồn | Đơn vị | Trạng thái | Vai trò |
|---|---|---|---|
| Waqdan et al., ICISSP 2025, DOI 10.5220/0013081700003899 | 3 nhóm tài sản (20 thiết bị theo bài) | case công bố, đủ trường MADM | tái lập đầy đủ + so sánh rút gọn |
| Nadifi et al., 2025, DOI 10.3991/ijoe.v21i09.55517 | 17 dòng điểm rủi ro theo threat ID | CVSS từ Table 6, I/P/risk từ Table 7 | so sánh rút gọn |
| Huda et al., 2024, DOI 10.3390/s24165282 | 11 dòng nhóm tài sản | Table 3: I/P/vulnerability rating/risk | so sánh rút gọn, V là rating không phải CVSS |
| NIST OSCAL thầy cấp | 1.196 ID kiểm soát | ZIP gốc, checksum, manifest | catalog, không phải dataset đánh giá điểm |
| CICIoMT2024, CICIoT2023, IoT-23 | lưu lượng mạng, nhãn flow | nguồn mô tả đã tra, CSV mẫu trống | không dùng để tính điểm MADM |

## Làm sạch
Đối chiếu từng cột số liệu theo bảng gốc, giữ ID nguồn hoặc mã thứ tự dòng; không sao chép mô tả kỹ thuật không cần thiết. Kiểm tra duy nhất source_id, không thiếu, hữu hạn, trong khoảng chuẩn hóa. Kiểm tra reference_risk = I × P (Nadifi) và I × P × V (Huda). Các dòng khác nhau có cùng bộ điểm được giữ nguyên vì không phải bản ghi trùng; sử dụng rank trung bình khi hòa. Không có train/test vì không huấn luyện. Không tối ưu tham số theo điểm tham chiếu. SHA-256 của CSV nhập được tạo khi chạy; checksum này bảo toàn bản nhập, không phải checksum PDF online.

## Phép thử rút gọn (EXP08)
Sử dụng I/P/V đã công bố: Waqdan tính hai tổng trọng số I/P rồi bỏ q; Nadifi chia I/P cho 5, CVSS cho 10; Huda chia ba rating cho 10 (quy ước chuẩn hóa của nhóm, không gọi rating là CVSS, mọi giá trị nguồn nằm trong miền 0–10). Không gán lại các biến N/P/D/A/H/L/C/M thiếu, không ước lượng cruciality hoặc q. c = .25/.5/.75 là tham số kiểm soát cố định cho toàn bộ phương án (không phải số đo của bất kỳ tài sản nào), q bỏ khỏi công thức. Mỗi bảng được đánh giá riêng, không trộn 31 dòng rồi xếp hạng. So sánh thứ hạng với điểm reference từ mỗi tác giả, tính Spearman và Kendall tau-b, cặp đảo hạng; không gọi là accuracy.

Mức độ dữ liệu: 3 nguồn độc lập về công bố, 31 dòng case study do tác giả đánh giá, không phải 31 thiết bị đo thật. Chỉ 1 nguồn có đầy đủ input cho mô hình gốc. Hai nguồn còn lại chứng minh khả năng khảo sát công thức ở đầu vào tổng hợp, không chứng minh hiệu quả thực địa. Nếu giảng viên bắt buộc đủ 3 dataset theo đúng schema gốc, cần thêm case có đủ trường hoặc thu thập được phép; không đổi định nghĩa để tuyên bố đã đạt.

Nguồn và giấy phép chi tiết: data/published/sources.json; artifact: results/transfer_manifest.json. 
