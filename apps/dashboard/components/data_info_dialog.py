"""Compact Data Trust & YAML Metric Dictionary modal (@st.dialog) — zero dedicated Metadata page."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from apps.dashboard.components.theme import apply_plotly_layout, render_static_metric
from apps.dashboard.services.bi_rules import (
    PB_VALUATION_DATE_STR,
    format_pdf_status_badge,
    load_metrics_dictionary,
)
from apps.dashboard.services.query_service import (
    get_active_data_mode,
    get_latest_pb_date_str,
    load_dq1_ohlcv_quarantine,
    load_ops_pipeline_runs,
    load_pdf_financial_notes,
    load_ratios_quarterly,
    load_session_pulse,
)


@st.dialog("ⓘ Thông tin Dữ liệu, Độ phủ & Từ điển Chỉ tiêu", width="large")
def open_data_info_dialog() -> None:
    """Compact pop-up displaying freshness, 2021Q2 coverage, 77 DQ1 candles, 27 PDFs, and YAML dictionary."""
    mode = get_active_data_mode()
    sp = load_session_pulse()
    td_str = str(sp.get("trading_date") or "2026-12-11")
    try:
        td_fmt = pd.to_datetime(td_str).strftime("%d/%m/%Y")
    except Exception:
        td_fmt = "11/12/2026"

    pb_fmt = get_latest_pb_date_str(mode)
    c1, c2, c3, c4 = st.columns(4)
    render_static_metric(c1, "Chốt giá thị trường", td_fmt, "Chốt phiên")
    render_static_metric(c2, "BCTC mới nhất", "2026Q3", "35 quý (2018–2026)")
    render_static_metric(c3, "Định giá P/B", pb_fmt, "Đồng bộ giá đóng cửa")
    render_static_metric(c4, "Nguồn dữ liệu", "Bản nén nhanh" if mode == "parquet" else "Cơ sở dữ liệu", "Sẵn sàng tra cứu")

    st.caption(
        "Lưu ý quy ước: Nhóm Quốc doanh niêm yết gồm **3 NH** (BID, VCB, CTG; Agribank chưa niêm yết). "
        "Tỷ lệ an toàn vốn CAR nguồn gốc cập nhật bán niên (25/26 mã Q3/2026 mang sang từ bán niên 2025H1, riêng MSB 11,65% từ PDF Q3/2026). "
        "Phân loại 5 nhóm nợ áp dụng chuẩn **Thông tư 31/2024/TT-NHNN** (thay Thông tư 11/2021). "
        "Tỷ lệ Cho vay / Tiền gửi (LDR) tính trực tiếp từ BCTC, khác với công thức LDR điều tiết theo Thông tư 50/2026/TT-NHNN."
    )

    tab_cov, tab_pdf, tab_dq, tab_dict = st.tabs(
        [
            "1. Độ phủ 27 NH × 35 Quý",
            "2. Đối soát 27 Thuyết minh PDF",
            "3. Kiểm soát Dữ liệu Giá (77 phiên lỗi)",
            "4. Từ điển Chỉ tiêu Tài chính",
        ]
    )

    with tab_cov:
        ratios = load_ratios_quarterly(mode)
        if not ratios.empty:
            r = ratios.copy()
            r["period"] = r["fiscal_year"].astype(str) + "Q" + r["fiscal_quarter"].astype(str)
            piv = r.pivot_table(index="ticker", columns="period", values="roe", aggfunc="count").fillna(0)
            all_p = sorted(piv.columns)
            piv = piv[all_p].sort_index(ascending=False)
            n_total = piv.size
            n_present = int((piv > 0).sum().sum())
            st.caption(
                f"Độ phủ bảng chỉ số tài chính theo quý: **{n_present}/{n_total}** ô có dữ liệu (khuyết {n_total - n_present} ô; "
                "riêng quý **2021Q2** thiếu **23/27 NH** nên đường dữ liệu chuỗi thời gian được ngắt đoạn tại quý này)."
            )
            fig = go.Figure(
                go.Heatmap(
                    z=(piv > 0).astype(int).values,
                    x=all_p,
                    y=piv.index.tolist(),
                    colorscale=[[0, "#F1F5F9"], [1, "#0D9488"]],
                    showscale=False,
                    hovertemplate="NH: %{y}<br>Kỳ: %{x}<br>Có số liệu: %{z}<extra></extra>",
                )
            )
            apply_plotly_layout(fig, height=340, margin=dict(l=46, r=10, t=12, b=42), show_legend=False)
            fig.update_xaxes(tickangle=-45, tickfont=dict(size=9))
            fig.update_yaxes(tickfont=dict(size=9))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, key="info_cov_hm")

    with tab_pdf:
        pdf_all = load_pdf_financial_notes(mode)
        if not pdf_all.empty:
            all_pers = sorted(pdf_all["period_name"].dropna().unique().tolist(), reverse=True)
            total_pers = len(all_pers)
            sel_pdf_p = st.selectbox(
                f"Chọn kỳ đối soát thuyết minh PDF ({len(pdf_all)} hồ sơ / {total_pers} kỳ)",
                options=all_pers,
                index=0,
                key="info_pdf_period_sel",
            )
            pdf = pdf_all[pdf_all["period_name"] == sel_pdf_p].copy()
            vc = pdf["effective_dq_status"].value_counts().to_dict()
            n_fb = int(vc.get("VERIFIED_H1_FALLBACK", 0) + vc.get("VERIFIED_PRIOR_FALLBACK", 0))
            st.caption(
                f"Trạng thái kiểm chứng **{len(pdf)}** hồ sơ PDF kỳ **{sel_pdf_p}**: **{vc.get('VERIFIED', 0)} đạt chuẩn** · "
                f"**{vc.get('WARNING', 0)} cần lưu ý** · **{n_fb} dùng kỳ soát xét liền trước** · "
                f"**{vc.get('VERIFIED_BANK_ONLY_SCOPE', 0)} phạm vi NH mẹ**."
            )
            disp = pd.DataFrame(
                {
                    "Mã": pdf["ticker"],
                    "Trạng thái": [format_pdf_status_badge(s, p) for s, p in zip(pdf["effective_dq_status"], pdf["effective_period"])],
                    "Kỳ dùng": pdf["effective_period"],
                    "Lệch dư nợ (%)": pdf["loan_diff_pct"].round(2),
                    "Nợ N2 (%)": pdf["effective_group_2_ratio_pct"].round(2),
                    "NPL PDF (%)": pdf["effective_npl_pdf_ratio_pct"].round(2),
                    "Kiểm toán (Kỳ)": pdf["auditor_opinion"].fillna("—") + " (" + pdf["auditor_source_period"].fillna("—") + ")",
                }
            )
            st.dataframe(disp, use_container_width=True, height=300, hide_index=True)

    with tab_dq:
        q_df = load_dq1_ohlcv_quarantine()
        st.markdown("**Kiểm soát chất lượng dữ liệu giá — Các phiên bất thường đã lọc (giá cao nhất < thấp nhất, giá âm/0):**")
        if not q_df.empty:
            tcol = "time" if "time" in q_df.columns else q_df.columns[0]
            dts = pd.to_datetime(q_df[tcol], errors="coerce")
            st.caption(
                f"Tổng cộng **{len(q_df)}** dòng lịch sử từ **{dts.min().strftime('%d/%m/%Y')}** đến **{dts.max().strftime('%d/%m/%Y')}** "
                "(toàn bộ nằm trước năm 2023; giai đoạn 2025–2026 không có bản ghi lỗi)."
            )
            by_tk = q_df["ticker"].value_counts().reset_index()
            by_tk.columns = ["Mã NH", "Số phiên lỗi đã lọc (2007–2022)"]
            st.dataframe(by_tk, use_container_width=True, height=175, hide_index=True)
        else:
            st.info("Không có bản ghi cách ly.")

        runs = load_ops_pipeline_runs(mode)
        if not runs.empty:
            st.markdown("**Lịch sử cập nhật dữ liệu cuối ngày gần nhất:**")
            cols_r = [c for c in ["run_id", "job_name", "status", "records_published", "duration_seconds", "started_at"] if c in runs.columns]
            st.dataframe(runs[cols_r].head(8), use_container_width=True, height=175, hide_index=True)

    with tab_dict:
        mdict = load_metrics_dictionary()
        kw = st.text_input("Tìm nhanh chỉ tiêu tài chính (VD: ROE, NIM, nợ xấu, CASA...)", value="", key="info_yaml_search")
        rows = []
        for k, v in mdict.items():
            blob = f"{k} {v.get('name', '')} {v.get('short_label', '')} {v.get('description', '')}".lower()
            if kw.strip() and kw.strip().lower() not in blob:
                continue
            rows.append(
                {
                    "Mã": k,
                    "Chỉ tiêu": v.get("short_label") or v.get("name") or k,
                    "Công thức": v.get("formula") or "—",
                    "Diễn giải & Lưu ý": f"{v.get('description', '')} {('⚠️ ' + v['caveat']) if v.get('caveat') else ''}".strip(),
                }
            )
        st.dataframe(pd.DataFrame(rows), use_container_width=True, height=320, hide_index=True)
