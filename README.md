# IoT Risk Assessment

**Đề tài DT041 — Môn An toàn và Bảo mật Hệ thống Thông tin**

Khung đánh giá rủi ro an toàn thông tin trong môi trường IoT dựa trên phương pháp ra quyết định đa thuộc tính (MADM). Dự án tái lập kết quả SAW và WP của một công trình năm 2025, phân tích hạn chế của WP khi mức nghiêm trọng của lỗ hổng thay đổi và đề xuất biến thể MADM-Mono.

## 1. Mục tiêu

- Tái lập điểm rủi ro và thứ hạng từ case study được công bố.
- So sánh các phương pháp đánh giá trên cùng dữ liệu và điều kiện thực nghiệm.
- Kiểm tra tính đơn điệu của điểm rủi ro theo mức nghiêm trọng của lỗ hổng.
- Đánh giá biến thể MADM-Mono, độ nhạy trọng số và chi phí tính toán.
- Quản lý dữ liệu NIST OSCAL có nguồn gốc, phiên bản và checksum rõ ràng.
- Lưu mã nguồn, cấu hình, bảng kết quả và biểu đồ để thực nghiệm có thể chạy lại.

## 2. Cơ sở nghiên cứu

- Waqdan, Louafi và Mouhoub (2025), *Security risk assessment in IoT environments: A taxonomy and survey*. Computers & Security. [DOI: 10.1016/j.cose.2025.104456](https://doi.org/10.1016/j.cose.2025.104456).
- Waqdan, Louafi và Mouhoub (2025), *A Customizable Security Risk Assessment Framework Using Multi-Attribute Decision Making for IoT Systems*. ICISSP 2025. [DOI: 10.5220/0013081700003899](https://doi.org/10.5220/0013081700003899).

Bài thứ nhất là công trình tổng quan. Dự án chọn mô hình cụ thể từ công trình thứ hai để tái lập định lượng. Danh mục 12 nghiên cứu liên quan, DOI, phạm vi và giới hạn được lưu trong [docs/LITERATURE.csv](docs/LITERATURE.csv).

## 3. Kiến trúc

![Sơ đồ kiến trúc hệ thống](docs/figures/architecture.png)

Hệ thống xử lý dữ liệu cục bộ. Các mô-đun chuẩn hóa và kiểm tra đầu vào, tính điểm rủi ro, xếp hạng, thực hiện các phép đối chứng và lưu kết quả. NIST OSCAL được xử lý riêng để tạo danh mục kiểm soát và manifest kiểm toán dữ liệu.

## 4. Các phương pháp

| Phương pháp | Vai trò |
|---|---|
| Traditional | Baseline tích khả năng xảy ra và tác động |
| SAW | Tái lập phương pháp tổng có trọng số |
| WP | Tái lập phương pháp tích có trọng số |
| MADM-Mono | Biến thể đề xuất, giữ phép tổng hợp WP ở I/P và sửa thành phần lỗ hổng |
| AHP thích nghi | Đối chứng ra quyết định đa tiêu chí trên đầu vào chung |
| MARCOS thích nghi | Đối chứng xếp hạng trên đầu vào chung |

Điểm rủi ro đầy đủ có dạng R = I × P × V. Với WP gốc, thành phần lỗ hổng chứa lũy thừa c^s, trong đó s là severity chuẩn hóa. Khi 0 < c < 1, thành phần này giảm theo s. MADM-Mono thay bằng V = q × c × max(s), giữ nguyên hai thành phần I và P của WP. Với các biến còn lại cố định và không âm, điểm đề xuất không giảm khi severity tăng.

Mã hiện thực: [models/madm.py](models/madm.py). Các đối chứng thích nghi: [models/comparison.py](models/comparison.py). AHP và MARCOS tại đây không phải bản tái lập toàn bộ thuật toán hoặc mô hình mờ của các bài báo riêng.

## 5. Dữ liệu

| Nguồn | Số dòng | Phạm vi sử dụng |
|---|---:|---|
| Waqdan 2025 | 3 | Ba nhóm tài sản (20 thiết bị theo công bố); tái lập đầy đủ và đánh giá rút gọn |
| Nadifi 2025 | 17 | Bảng 6–7; đánh giá rút gọn |
| Huda 2024 | 11 | Bảng 3; đánh giá rút gọn |
| NIST OSCAL | 1.196 control ID | Danh mục kiểm soát, không phải nhãn rủi ro |

Tổng cộng có **31 dòng đánh giá công bố từ ba nguồn**, trong đó chỉ Waqdan có đầy đủ các trường của mô hình MADM gốc. Hai nguồn còn lại thiếu một số trường bối cảnh nên được chạy theo giao thức rút gọn, không tự điền dữ liệu thiếu. Không trộn các nguồn thành một bảng xếp hạng chung.

**Dữ liệu do giảng viên cung cấp:**

- File gốc: [data/raw/oscal-content-main.zip](data/raw/oscal-content-main.zip).
- Catalog NIST SP 800-53 Revision 5, phiên bản 5.2.0; OSCAL 1.2.2.
- SHA-256 archive: `66bb808564e9222d4eeb69ddc9221d986ddfae8a6ee9ae075f8c617ee6058247`.
- Kiểm toán: 1.196 ID thuộc 20 họ control, không có ID trùng.
- Ngày xác minh bản cục bộ: 26/12/2026. Ngày tải ban đầu không được cung cấp.
- Giấy phép NIST: [data/raw/LICENSE_OSCAL.md](data/raw/LICENSE_OSCAL.md).
- Manifest: [results/oscal_manifest.json](results/oscal_manifest.json).

**Nguồn số liệu chuyển giao:**

- Nadifi và cộng sự (2025): [DOI 10.3991/ijoe.v21i09.55517](https://doi.org/10.3991/ijoe.v21i09.55517).
- Huda và cộng sự (2024): [DOI 10.3390/s24165282](https://doi.org/10.3390/s24165282).
- Nguồn, giấy phép và cách chuẩn hóa: [data/published/sources.json](data/published/sources.json).
- Kiểm toán dữ liệu: [docs/DATASET_AUDIT.md](docs/DATASET_AUDIT.md).

Các CSV tại `data/external/` là mẫu thử schema chưa có số liệu nghiên cứu; hệ thống chặn chấm điểm khi thiếu đầu vào. Chúng không được tính vào số bộ dữ liệu đã đánh giá.

## 6. Cài đặt và chạy

### Yêu cầu môi trường

- Python 3.12.
- Windows PowerShell, VS Code hoặc Terminal tương đương.
- Internet để cài thư viện lần đầu; thực nghiệm không cần API key, tài khoản dịch vụ hoặc truy cập thiết bị thật.

Giải nén project hoặc tải repository về máy. Mở thư mục gốc chứa `requirements.txt` và `experiments/` trong VS Code.

### Bước 1: Tạo môi trường Python

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Bước 2: Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Bản nghiệm thu ghi nhận 22 ca kiểm thử thành công. Log được lưu sẵn tại [results/test_log.txt](results/test_log.txt).

### Bước 3: Chạy toàn bộ thực nghiệm

```powershell
.\.venv\Scripts\python.exe experiments/run_all.py
```

Chương trình kiểm tra băm OSCAL, tái lập SAW/WP, chạy đối chứng, kiểm tra tính đơn điệu, độ nhạy trọng số và đánh giá chuyển giao. Các tệp CSV, biểu đồ và HTML được tạo trong thư mục dự án. Kết quả tính toán tất định có thể đối chiếu giữa các lần chạy; runtime và bộ nhớ có thể thay đổi theo môi trường.

Cấu hình thực nghiệm: [configs/experiment.json](configs/experiment.json), gồm ba seed 127, 2026, 42; 100 lần thay đổi trọng số mỗi seed; độ nhiễu tương đối 20%. Đây là thử nghiệm độ nhạy, không phải cross-validation hay 300 bộ dữ liệu độc lập.

### Bước 4: Xem kết quả

```powershell
Start-Process DEMO_REPORT.html
```

Cũng có thể mở trực tiếp [DEMO_REPORT.html](DEMO_REPORT.html) trên trình duyệt và các CSV trong Excel.

### Dashboard tùy chọn

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dashboard.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Dashboard hiện dữ liệu từ các artifact đã chạy. Không bắt buộc cài Streamlit nếu chỉ thực nghiệm hoặc xem báo cáo HTML.

## 7. Kết quả thực nghiệm

### Tái lập case study gốc, cấu hình c10

| Phương pháp | MAE | Thứ hạng trùng kết quả công bố |
|---|---:|---:|
| SAW | 0,0000329390 | 3/3 |
| WP | 0,00000114703 | 3/3 |

Chi tiết từng nhóm và cấu hình c7: [results/exp01.csv](results/exp01.csv).

### Kiểm tra tính đơn điệu

| Phương pháp | Vi phạm trên case đầy đủ | Vi phạm trên 31 dòng rút gọn, c = 0,5 |
|---|---:|---:|
| SAW | 0/60 | 0/620 |
| WP | 60/60 | 620/620 |
| MADM-Mono | 0/60 | 0/620 |

![Kiểm tra tính đơn điệu trên case đầy đủ](results/monotonicity.png)

Kết quả cho thấy MADM-Mono khắc phục chiều biến thiên không phù hợp của WP trong thử nghiệm. SAW cũng thỏa tính đơn điệu. Các số bước là phép kiểm tra có kiểm soát, không phải số lượng sự cố an ninh đã quan sát.

### Kendall tau-b trên hai nguồn ngoài tại c = 0,5

| Nguồn dữ liệu | WP rút gọn | MADM-Mono rút gọn |
|---|---:|---:|
| Nadifi 2025 | 0,8641 | 0,8967 |
| Huda 2024 | 0,5472 | 1,0000 |

![So sánh thứ hạng trên các nguồn công bố](results/transfer_rank.png)

Các chỉ số là mức đồng thuận với thứ hạng tham chiếu của công trình nguồn, không phải accuracy dự đoán sự cố. Huda dùng công thức tham chiếu dạng tích I × P × V nên giá trị 1,0 của Mono rút gọn có quan hệ trực tiếp với cấu trúc công thức. Không kết luận biến thể thắng tất cả đối chứng.

## 8. Cấu trúc thư mục

```text
IoT_Risk_Assessment/
├── configs/               # Cấu hình thực nghiệm
├── data/
│   ├── raw/               # ZIP OSCAL gốc và giấy phép
│   ├── reproduction/      # Case study MADM gốc
│   ├── published/         # Hai bảng số liệu công bố và nguồn
│   ├── processed/         # Danh mục OSCAL đã xử lý
│   └── external/          # Mẫu schema, chưa được đánh giá
├── docs/                  # Tài liệu nghiên cứu, kiểm toán, sơ đồ
│   └── figures/
├── experiments/           # Script tái lập, đánh giá và tạo báo cáo
├── models/                # Mô hình MADM và các đối chứng
├── results/               # Kết quả thô, tổng hợp, biểu đồ và manifest
├── tests/                 # Kiểm thử tự động
├── app.py                 # Dashboard tùy chọn
├── DEMO_REPORT.html       # Báo cáo kết quả offline
├── requirements.txt      # Thư viện thực nghiệm được khóa phiên bản
├── requirements-dashboard.txt
└── README.md
```

## 9. Đối chiếu báo cáo và kết quả

| Nội dung | Tài nguyên |
|---|---|
| Sơ đồ kiến trúc | [architecture.png](docs/figures/architecture.png) |
| Tổng quan và nghiên cứu liên quan | [LITERATURE.csv](docs/LITERATURE.csv) |
| Phạm vi và kế hoạch nghiên cứu | [RESEARCH_PLAN.md](docs/RESEARCH_PLAN.md) |
| Tái lập SAW/WP | [exp01.csv](results/exp01.csv), [SAW_comparison.png](results/SAW_comparison.png), [WP_comparison.png](results/WP_comparison.png) |
| Đối chứng và xếp hạng | [comparison_paper.csv](results/comparison_paper.csv), [ranking.png](results/ranking.png) |
| Kiểm tra tính đơn điệu | [monotonicity_summary.csv](results/monotonicity_summary.csv), [monotonicity_raw.csv](results/monotonicity_raw.csv) |
| Độ nhạy trọng số | [weight_sensitivity_summary.csv](results/weight_sensitivity_summary.csv) |
| Phân tích thành phần và chi phí | [ablation.csv](results/ablation.csv), [runtime.csv](results/runtime.csv) |
| Kết quả chuyển giao | [transfer_rank_summary.csv](results/transfer_rank_summary.csv), [transfer_monotonicity_summary.csv](results/transfer_monotonicity_summary.csv) |
| Kiểm toán OSCAL | [oscal_manifest.json](results/oscal_manifest.json), [oscal_families.png](results/oscal_families.png) |
| Kết quả kiểm thử và môi trường chạy | [test_log.txt](results/test_log.txt), [run_manifest.json](results/run_manifest.json) |

Các tệp thô, bảng tổng hợp và hình ảnh còn lại được lưu trong `results/`. Chi tiết kết quả chốt cho báo cáo Word: [docs/REPORT_READY.md](docs/REPORT_READY.md).

## 10. Phạm vi và giới hạn

Dự án đánh giá một case MADM đầy đủ, hai nguồn chuyển giao rút gọn và các thử nghiệm về thuộc tính toán học. Không huấn luyện mô hình học máy, không có tập train/test, không dùng danh mục OSCAL làm ground truth, không tuyên bố đã kiểm chứng trên Smart Lab thực tế. Các kết quả không đồng nghĩa với mức giảm xác suất sự cố bảo mật.

Thực nghiệm chỉ sử dụng nguồn công khai và dữ liệu được giảng viên cung cấp; toàn bộ xử lý trong môi trường cục bộ. Không quét hoặc tấn công hệ thống thật, không yêu cầu lưu thông tin xác thực hay dữ liệu cá nhân trong repository.
