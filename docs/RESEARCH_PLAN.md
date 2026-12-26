# Đồ án cuối kỳ — Tái lập MADM đánh giá rủi ro IoT và phân tích độ đơn điệu
## Nguồn và mục tiêu
- Survey chính của thầy: Waqdan, Louafi, Mouhoub (2025), Computers & Security 154, DOI [10.1016/j.cose.2025.104456](https://doi.org/10.1016/j.cose.2025.104456). Bài khảo sát, không có dữ liệu thực nghiệm; tài liệu tham khảo dẫn đến framework dưới đây.
- Mô hình chọn: Waqdan, Louafi, Mouhoub (2025), ICISSP, pp. 121–132, DOI [10.5220/0013081700003899](https://doi.org/10.5220/0013081700003899). [Bản công bố](https://www.scitepress.org/publishedPapers/2025/130817/pdf/index.html).
- Mục tiêu 1: đối chiếu SAW, WP với các điểm đã công bố trên case healthcare.
- Mục tiêu 2: phân tích độ nhạy và tính đơn điệu theo CVSS, thiết kế MADM-Mono như biến thể có tính chất định hướng rủi ro tốt hơn trong phép thử xác định.
- Mục tiêu 3: đối chứng thứ hạng và so sánh công thức rút gọn trên ba nguồn công bố với giới hạn rõ ràng.

## Công thức và đóng góp
Với q là trọng số tỷ lệ thiết bị từ bài báo (không phải tỷ lệ số lượng thô), c là trọng số cruciality, s = CVSS/10:
- SAW: I=q*sum(i_j*w_j), P=q*sum(p_j*w_j), V=q*sum(c*s_k).
- WP: I=q*prod(i_j^w_j), P=q*prod(p_j^w_j), V=q*prod(c^s_k).
- R=I*P*V. q xuất hiện ba lần. Dữ liệu một CVSS/nhóm đã được đối chiếu kết quả; nhiều CVSS là phần mở rộng công thức cần kiểm tra thêm.
- MADM-Mono (đề xuất triển khai): giữ I,P của WP; V=q*c*max(s_k), R=I*P*V. Với c,q,I,P không âm, V không giảm nếu tăng bất kỳ CVSS nào. Dùng max để không tăng quá miền [0,q]; nhược điểm không phản ánh số lượng lỗ hổng. Không tuyên bố mới về mặt học thuật hoặc chính xác hơn ngoài thuộc tính đã kiểm tra.
- Traditional: tích hai tổng có trọng số I và P (không V, q).
- AHP_adapted: bốn nhóm điểm I/P/V/q, trọng số nhóm đều 0.25, pairwise nhất quán do xây từ tỷ lệ, chuẩn hóa ưu tiên phương án theo tổng cột. Không có expert elicitation.
- MARCOS_adapted: cùng bốn nhóm và trọng số, tất cả là tiêu chí tăng mức ưu tiên, lý tưởng/phi lý tưởng từ cực đại/cực tiểu từng cột; so sánh rank. Không triển khai LDF fuzzy MARCOS.
- Kết quả Table 10 và Table 7 dùng trọng số khác nhau; giữ hai variant, không tự chọn để che sai khác. Các giá trị tham chiếu trong CSV là điểm đã in ở bảng kết quả của bài MADM và được đối chiếu trên trang tác giả đăng.

## Ma trận thực nghiệm
EXP01: 2 variant trọng số x 2 phương pháp x 3 nhóm tài sản; MAE là sai lệch tái lập, không phải sai số dự báo.
EXP02: một case, sáu phương pháp, rank/Spearman/Kendall. Các phương pháp đối chứng thích nghi nên không tuyên bố vượt các paper nguyên bản.
EXP03: ba seed 127/2026/42, 100 draws/seed; nhiễu tương đối +/-20% mỗi trọng số I/P, chuẩn hóa tổng bằng 1. Báo cáo mức duy trì thứ hạng.
EXP04: lưới CVSS 0..10, bước .5, giữ các đầu vào khác; đếm cặp kế tiếp làm điểm giảm. Counterfactual diagnostic, không phải dữ liệu thực mới.
EXP05: ablation bỏ V; thời gian riêng mỗi phương pháp 100 lần, median/min/max; peak traced Python allocation bằng tracemalloc trong lượt riêng (không phải tổng bộ nhớ tiến trình); không tính I/O. Không có kiểm định suy rộng vì n=3 nhóm.
EXP06: kiểm tra OSCAL, manifest, số control và phân bố. Không dùng control như nhãn rủi ro.
EXP07: external traffic audit, không chạy vì thiếu ngữ cảnh. EXP08: phép thử rút gọn trên 3 nguồn công bố 31 dòng; tham số c cố định .25/.5/.75, bỏ q, không bù trường thiếu; Kendall tau-b, Spearman, cặp đảo hạng, biến thiên severity.

## Tài liệu liên quan
LITERATURE.csv có 12 DOI đã đối chiếu. Bảng ghi phạm vi, phương pháp, dữ liệu, đầu ra, giới hạn áp dụng và mức độ đọc nguồn; không khẳng định đã đọc toàn văn nếu chỉ có abstract. Không dùng tài liệu chưa xuất bản làm bằng chứng đã tái lập. Không nhầm 10 tài liệu khảo sát với 10 thuật toán phải chạy.

## Hạn chế / phần phải hoàn thiện
1. Một case đủ trường gốc; hai case từ hai công bố khác dùng phép thử rút gọn. Chưa có ba bộ dữ liệu quan sát thực tế đầy đủ MADM.
2. Điểm công bố làm kiểm tra tái lập, không phải ground truth khách quan.
3. Table 7 và 10 bất nhất; q trong ví dụ cần theo bảng số cụ thể.
4. WP vulnerability có tính chất giảm theo CVSS khi c nằm giữa 0 và 1; MADM-Mono khắc phục thuộc tính đó, chưa chứng minh chất lượng quyết định thực tế.
5. Không có đánh giá độc lập chuyên gia, không đủ n để suy rộng thống kê.
6. AHP/MARCOS thích nghi, chưa tái lập đầy đủ hai bài liên quan.
7. OSCAL chỉ là catalog; không suy ra mức kiểm soát được triển khai từ sự tồn tại của ID.
8. Ba dataset traffic chỉ khảo sát, không chạy; 3 bảng nguồn công bố đã chạy ở chế độ rút gọn.
9. Sau khi gom I/P, SAW và MADM-Mono rút gọn tương đương. Không thể chứng minh hơn SAW bằng phép này.

## Ánh xạ nguồn – artifact
| Thành phần | Vị trí nguồn MADM 2025 | Artifact |
|---|---|---|
| CVSS và cruciality | Table 7 trang in 128, Table 10 và ví dụ tính | paper_assets.csv: cvss, c7, c10 |
| Điểm I và P, trọng số q | Tables 8–9 trang in 129 | paper_assets.csv: N P D A H L C M q; models/madm.py |
| Điểm tham chiếu R | Table 11 trang in 131 (bản PDF, trang thứ 11) | results/exp01.csv |
| Phân tích riêng | Không thuộc paper | results/monotonicity_summary.csv, weight_sensitivity_summary.csv |
| NIST OSCAL | File do giảng viên cung cấp, không thuộc dataset paper | results/oscal_manifest.json |
