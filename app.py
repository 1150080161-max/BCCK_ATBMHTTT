from pathlib import Path
import pandas as pd
import streamlit as st
R=Path(__file__).resolve().parent
st.set_page_config(page_title="MADM IoT",layout="wide")
st.title("MADM IoT — Tái lập và phân tích")
st.warning("Một case tái lập đầy đủ; ba nguồn công bố dùng cho phép thử rút gọn 31 dòng. Không phải ba bộ dữ liệu đầy đủ MADM hay ground truth.")
sections={"Tái lập":["exp01"],"Đối chứng":["comparison_paper","spearman","kendall"],"Độ nhạy / đề xuất":["monotonicity_summary","weight_sensitivity_summary","ablation","runtime"],"Dataset":["transfer_rank_summary","transfer_monotonicity_summary","external_status"]}
for title,tab in zip([*sections,"OSCAL"],st.tabs([*sections,"OSCAL"])):
    with tab:
        if title in sections:
            for name in sections[title]:
                st.subheader(name)
                p=R/'results'/f'{name}.csv'
                if p.exists(): st.dataframe(pd.read_csv(p),use_container_width=True)
        else:
            df=pd.read_csv(R/'data/processed/oscal_controls.csv')
            st.caption("Catalog control, không phải ground truth.")
            q=st.text_input("Tìm mã hoặc tên control")
            st.dataframe(df[df.astype(str).apply(lambda c:c.str.contains(q,case=False,regex=False)).any(axis=1)] if q else df,use_container_width=True)
