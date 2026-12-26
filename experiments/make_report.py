"""Create an offline Vietnamese report/dashboard; no server or Internet required."""
from pathlib import Path
import pandas as pd
import json,html
ROOT=Path(__file__).resolve().parents[1]
def build():
    R=ROOT/'results'
    m=json.loads((R/'oscal_manifest.json').read_text())
    ex=pd.read_csv(R/'exp01.csv')
    mae=ex.groupby(['variant','method']).error.mean().reset_index(name='MAE')
    def table(x):
        return x.to_html(index=False,border=0,escape=True,float_format=lambda v:f'{v:.8g}')
    def tab(n):
        return table(pd.read_csv(R/(n+'.csv')))
    def image(n,alt):
        return f'<img src="results/{n}.png" alt="{html.escape(alt)}">'
    sections=[
        ('01','Tái lập MADM 2025', '<p>Bài survey 2025 không có dataset thực nghiệm. Case study dùng trong báo cáo là từ bài MADM ICISSP 2025 (DOI 10.5220/0013081700003899). Ba nhóm thiết bị, 20 thiết bị theo số lượng trong bài; Table 7 và Table 10 là hai cách dùng trọng số của cùng case.</p>'+table(mae)+tab('exp01')+image('SAW_comparison','SAW so với paper')+image('WP_comparison','WP so với paper')),
        ('02','So sánh thứ hạng', '<p>Cùng dữ liệu đầu vào; thang điểm khác nhau, chỉ so sánh thứ hạng. AHP và MARCOS là bản thích nghi đơn giản, không phải tái lập toàn bộ nghiên cứu đối chứng. Không có ground truth độc lập.</p>'+tab('comparison_paper')+image('ranking','Thứ hạng')+'<h3>Spearman</h3>'+tab('spearman')+'<h3>Kendall</h3>'+tab('kendall')),
        ('03','Phân tích CVSS và đề xuất MADM-Mono','<p>Phép thử chẩn đoán giữ nguyên các yếu tố khác và thay CVSS trên lưới 0–10. Đây không phải dataset mới. MADM-Mono giữ WP cho impact và likelihood, dùng mức nghiêm trọng lớn nhất nhân cruciality cho phần vulnerability. Đo số lần điểm giảm trái chiều CVSS; chưa chứng minh chính xác hơn với thực tế.</p>'+tab('monotonicity_summary')+image('monotonicity','Độ đơn điệu khi tăng CVSS')),
        ('04','Độ nhạy và chi phí','<p>Ba seed, 100 lần/seed, cùng trọng số nhiễu cho các phương pháp. Không huấn luyện, không cross-validation.</p>'+tab('weight_sensitivity_summary')+'<h3>Thời gian mỗi lần tính (ms) và peak traced Python allocation (bytes)</h3>'+tab('runtime')+'<h3>Ablation bỏ yếu tố vulnerability</h3>'+tab('ablation')),
        ('05','Nguồn NIST OSCAL','<p>Danh mục kiểm soát lấy từ ZIP gốc thầy cung cấp, không phải dữ liệu ground truth của MADM.</p>'+table(pd.DataFrame([{'Phiên bản':m['version'],'OSCAL':m['oscal_version'],'Số họ':m['families'],'Controls':m['controls'],'Trùng':m['duplicates']}]))+'<p>SHA-256: <code>'+m['sha256']+'</code></p>'+image('oscal_families','Phân bố control theo họ')+'<p>Danh mục đầy đủ: <a href="data/processed/oscal_controls.csv">oscal_controls.csv</a>; <a href="results/oscal_manifest.json">manifest</a>.</p>'),
        ('06','Đánh giá mở rộng ba nguồn', '<p><strong>31 dòng, ba nguồn công bố.</strong> Chỉ case Waqdan có đủ đầu vào MADM đầy đủ. Hai nguồn bổ sung được dùng trong phép so sánh rút gọn I/P/V với c cố định, bỏ q. Huda dùng vulnerability rating, không phải CVSS. Điểm tham chiếu là điểm mô hình công bố, không phải kết quả quan sát độc lập.</p>'+tab('transfer_data_quality')+image('transfer_eda','Phân bố đầu vào từng nguồn')+table(pd.read_csv(R/'transfer_rank_summary.csv').query('c == 0.5'))+image('transfer_rank','Kendall tau-b trên ba nguồn')+table(pd.read_csv(R/'transfer_monotonicity_summary.csv').query('c == 0.5'))+image('transfer_monotonicity','Tỷ lệ vi phạm đơn điệu')+'<p>SAW và MADM-Mono rút gọn trùng công thức trên một mức severity. Đối chiếu nguồn tại <a href="data/published/sources.json">sources.json</a>.</p>'),
        ('07','Khảo sát và giới hạn','<p>CICIoMT2024, CICIoT2023 và IoT-23 không được dùng để tính điểm: không đủ trường ngữ cảnh. Ba bảng công bố không phải dữ liệu vận hành thật. Không sử dụng ba nguồn lưu lượng làm đối chứng.</p>'+tab('external_status')+'<p>Đọc <a href="docs/DATASET_AUDIT.md">DATASET_AUDIT.md</a>, <a href="docs/LITERATURE.csv">LITERATURE.csv</a> và <a href="docs/REPORT_READY.md">REPORT_READY.md</a> trước khi làm báo cáo.</p>')]
    css='''*{box-sizing:border-box}body{font:16px/1.55 system-ui,sans-serif;margin:0;color:#183143;background:#edf3f6}main{max-width:1160px;margin:auto;padding:28px}header{background:#123249;color:white;padding:32px;border-radius:14px}header h1{margin:4px 0}nav{display:flex;gap:12px;flex-wrap:wrap;margin:20px 0}nav a{background:white;padding:9px 14px;border-radius:8px;text-decoration:none;color:#125d87}section{padding:24px;background:white;border:1px solid #d1dee5;border-radius:12px;margin:18px 0;overflow:auto}h2{color:#125d87}table{border-collapse:collapse;width:100%;margin:12px 0;font-size:13px}th,td{padding:8px;text-align:left;border-bottom:1px solid #dce7ee}th{background:#e4edf3}img{max-width:100%;height:auto;margin:12px 0}code{overflow-wrap:anywhere}p.warn{background:#fff1d4;padding:12px;border-left:4px solid #d7850d}'''
    body=''.join(f'<section id="s{n}"><h2>{n} · {title}</h2>{content}</section>' for n,title,content in sections)
    nav=''.join(f'<a href="#s{n}">{title}</a>' for n,title,_ in sections)
    (ROOT/'DEMO_REPORT.html').write_text(f'<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>MADM IoT – Báo cáo thực nghiệm</title><style>{css}</style><main><header><p>Đồ án cuối kỳ · An toàn bảo mật hệ thống thông tin</p><h1>MADM IoT — tái lập và phân tích</h1><p>1 case tái lập đầy đủ · 3 nguồn so sánh rút gọn · 6 phương pháp · NIST OSCAL</p></header><nav>{nav}</nav>{body}</main></html>',encoding='utf-8')
if __name__=='__main__':build()
