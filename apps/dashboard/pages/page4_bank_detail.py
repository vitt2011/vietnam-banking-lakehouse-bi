"""Page 4 — Chi tiết Ngân hàng (100% dữ liệu thực tế: Tài chính, Tín dụng PDF, Định giá & Sự kiện)."""

from __future__ import annotations

import html
import json
import re
from typing import Any, Dict, List

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from apps.dashboard.components.chart_card import render_chart_card
from apps.dashboard.components.theme import (
    COLOR_DOWN,
    COLOR_UP,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    apply_plotly_layout,
    render_static_metric,
)
from apps.dashboard.services.bi_rules import (
    DISCLOSURE_KEYWORD_GROUPS,
    MISSING_QUARTER_2021Q2,
    PB_VALUATION_DATE_STR,
    compute_attention_flags,
    compute_bank_strengths_risks,
    compute_waterfall_components,
    format_pdf_na,
    format_pdf_status_badge,
    map_tier_label,
    resolve_local_pdf_path,
)
from apps.dashboard.services.query_service import (
    get_active_data_mode,
    get_available_quarters,
    get_latest_pb_date_str,
    get_pb_history,
    get_quarter_panel,
    load_corporate_events,
    load_dim_bank,
    load_disclosures_feed,
    load_financials_quarterly,
    load_officers,
    load_ohlcv_daily,
    load_pdf_financial_notes,
    load_ratios_quarterly,
    load_shareholders,
    load_subsidiaries,
)


def _fmt_date_vi(val: Any) -> str:
    s = str(val or "").strip()
    if len(s) >= 10 and s[4] == "-":
        return f"{s[8:10]}/{s[5:7]}/{s[0:4]}"
    return s[:10] or "—"


def render_page4_bank_detail() -> None:
    """Render Page 4 — Chi tiết Ngân hàng."""
    mode = get_active_data_mode()
    dim = load_dim_bank(mode)
    all_tks = sorted(dim["ticker"].astype(str).tolist()) if not dim.empty else ["MBB"]
    quarters = get_available_quarters(mode)
    default_q = "2026Q3" if "2026Q3" in quarters else quarters[0]

    cur_tk = st.session_state.get("drilldown_ticker", "MBB")
    if cur_tk not in all_tks:
        cur_tk = all_tks[0]

    # Top selector bar
    c_tk, c_q, c_empty = st.columns([1.2, 0.9, 1.9], vertical_alignment="bottom")
    with c_tk:
        ticker = st.selectbox(
            "Chọn Ngân hàng",
            options=all_tks,
            index=all_tks.index(cur_tk),
            format_func=lambda t: f"{t} — {dim.loc[dim['ticker'] == t, 'short_name'].iloc[0]}" if not dim.empty else t,
            key="p4_bank_select",
        )
        if ticker != cur_tk:
            st.session_state["drilldown_ticker"] = ticker
            st.rerun()
    with c_q:
        prev_q = st.session_state.get("global_quarter", default_q)
        sel_q = st.selectbox(
            "Kỳ báo cáo",
            options=quarters,
            index=quarters.index(prev_q) if prev_q in quarters else 0,
            key="p4_quarter_select",
            help="Số liệu BCTC phản ánh tại từng kỳ quý; các biểu đồ xu hướng bên dưới hiển thị đầy đủ giai đoạn 2018–2026.",
        )
        if sel_q != prev_q:
            st.session_state["global_quarter"] = sel_q
            st.rerun()

    panel = get_quarter_panel(sel_q, mode)
    fs_all = load_financials_quarterly(mode)
    rat_all = load_ratios_quarterly(mode)
    pdf_all = load_pdf_financial_notes(mode)

    row_df = panel[panel["ticker"] == ticker]
    if row_df.empty:
        st.warning(f"Không có dữ liệu tỷ số cho **{ticker}** tại kỳ **{sel_q}** (có thể nằm trong kỳ khuyết `2021Q2`).")
        return
    row = row_df.iloc[0].to_dict()

    # Pick matching quarter PDF evidence row if available, else fall back to latest available PDF quarter
    pb_date_str = get_latest_pb_date_str(mode)
    pdf_tk_hist = (
        pdf_all[pdf_all["ticker"] == ticker].sort_values(["fiscal_year", "fiscal_quarter"]).reset_index(drop=True)
        if not pdf_all.empty
        else pd.DataFrame()
    )
    pdf_row_df = pd.DataFrame()
    if not pdf_tk_hist.empty:
        m_q = pdf_tk_hist[pdf_tk_hist["period_name"] == sel_q]
        pdf_row_df = m_q if not m_q.empty else pdf_tk_hist.tail(1)
    pdf_row = pdf_row_df.iloc[0].to_dict() if not pdf_row_df.empty else {}

    flags_df, _ = compute_attention_flags(panel, rat_all, fs_all, pdf_all, sel_q)
    fl_sub = flags_df[flags_df["ticker"] == ticker]
    n_flags = int(fl_sub["total_flags"].iloc[0]) if not fl_sub.empty else 0
    active_flag_txts = []
    if not fl_sub.empty:
        fr = fl_sub.iloc[0]
        for lbl_c in ["f1_label", "f2_label", "f3_label", "f4_label", "f5_label"]:
            val_s = str(fr.get(lbl_c, ""))
            if val_s.startswith("⚑"):
                active_flag_txts.append(val_s)

    # Identity Header Strip + Automatic 3 Strengths / 3 Watch Points
    with st.container(border=True):
        h1, h2, h3, h4, h5 = st.columns([2.2, 0.9, 0.9, 0.9, 1.3])
        with h1:
            st.markdown(f"### {ticker} · {row.get('bank_name') or row.get('short_name')}")
            st.caption(
                f"Sàn **{row.get('listing_exchange', '—')}** · Phân khúc **{map_tier_label(row.get('tier_group'), full=True)}** · "
                f"Vốn điều lệ: **{(float(row.get('charter_capital_vnd') or 0) / 1e12):,.1f} nghìn tỷ**"
            )
        with h2:
            px = row.get("close_price")
            ret3m = row.get("ret_3m_pct")
            st.metric(
                f"Giá {pb_date_str}",
                f"{px:,.0f} đ" if pd.notna(px) else "—",
                f"{ret3m:+.1f}% (3T)" if pd.notna(ret3m) else None,
            )
        with h3:
            adtv = row.get("adtv_20d_bn")
            render_static_metric(h3, "Thanh khoản 20P", f"{adtv:,.1f} tỷ" if pd.notna(adtv) else "—", "VNĐ/phiên", help="Giá trị giao dịch bình quân 20 phiên gần nhất.")
        with h4:
            pb = row.get("pb_ratio")
            render_static_metric(
                h4,
                f"P/B ({sel_q})",
                f"{pb:.2f}x" if pd.notna(pb) else "—",
                f"Chốt {pb_date_str}" if sel_q == quarters[0] else sel_q,
                help="Hệ số Giá thị trường / Giá trị sổ sách mỗi cổ phiếu (tự động đồng bộ theo giá đóng cửa ở kỳ mới nhất).",
            )
        with h5:
            aud_op = str(pdf_row.get("auditor_opinion") or "—")
            aud_short = {"UNQUALIFIED": "Chấp nhận toàn phần", "QUALIFIED": "Ngoại trừ", "EMPHASIS_OF_MATTER": "Vấn đề nhấn mạnh"}.get(aud_op, aud_op)
            render_static_metric(h5, "Tín hiệu chú ý", f"{n_flags} cờ", "Không bật cờ rủi ro" if n_flags == 0 else f"Có {n_flags} tín hiệu cần xem", help=f"Ý kiến kiểm toán: {aud_short}.")

        if active_flag_txts:
            st.warning("**Tín hiệu đang bật:** " + "  ·  ".join(active_flag_txts))

        def _md_bold_to_html(txt: str) -> str:
            esc = html.escape(str(txt))
            return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc)

        strengths, risks = compute_bank_strengths_risks(ticker, panel)
        s_col, r_col = st.columns(2, gap="medium")
        with s_col:
            s_items = "".join(f"<li style='margin-bottom:5px;'>{_md_bold_to_html(item)}</li>" for item in strengths)
            st.markdown(
                f'<div class="vn-callout-good" style="min-height:122px;">'
                f'<div style="font-weight:700;color:#15803D;margin-bottom:6px;">✅ {len(strengths)} Điểm mạnh nổi bật trong 27 NH ({html.escape(sel_q)})</div>'
                f'<ul style="margin:0;padding-left:18px;">{s_items}</ul>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with r_col:
            if risks:
                r_items = "".join(f"<li style='margin-bottom:5px;'>{_md_bold_to_html(item)}</li>" for item in risks)
                st.markdown(
                    f'<div class="vn-callout-warn" style="min-height:122px;">'
                    f'<div style="font-weight:700;color:#B45309;margin-bottom:6px;">⚠️ {len(risks)} Điểm cần theo dõi trong 27 NH ({html.escape(sel_q)})</div>'
                    f'<ul style="margin:0;padding-left:18px;">{r_items}</ul>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="vn-callout-good" style="min-height:122px;">'
                    f'<div style="font-weight:700;color:#15803D;margin-bottom:6px;">✅ Nhóm chỉ tiêu còn lại ({html.escape(sel_q)})</div>'
                    f'<p style="margin:0;">Không có chỉ tiêu nào thuộc nhóm yếu — toàn bộ các chỉ tiêu lõi đều đạt từ mức trung vị 27 ngân hàng trở lên.</p>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

    tab1, tab2, tab3 = st.tabs(
        [
            "📈 Tab 4.1 · Lợi nhuận, Cấu trúc BCTC & Xu hướng",
            "🛡️ Tab 4.2 · Cơ cấu 5 Nhóm nợ & Thuyết minh PDF (8 Quý)",
            "💹 Tab 4.3 · Định giá Lịch sử, Giá, Công bố & Sở hữu",
        ]
    )

    # ==================================================================
    # TAB 4.1 — BALANCE SHEET STRUCTURE, WATERFALL + EXPLANATION, 2x2 TRENDS
    # ==================================================================
    with tab1:
        # 2 Balance-sheet structure indicators
        ta = float(row.get("total_assets") or 0.0)
        tl = float(row.get("total_liabilities") or 0.0)
        loans = float(row.get("loans_to_customers") or 0.0)
        deps = float(row.get("deposits_from_customers") or 0.0)
        loans_to_assets = (loans / ta * 100.0) if ta > 0 else np.nan
        deps_to_liab = (deps / tl * 100.0) if tl > 0 else np.nan

        bs1, bs2, bs3, bs4 = st.columns(4)
        render_static_metric(bs1, "Cho vay KH / Tổng tài sản", f"{loans_to_assets:.1f}%" if pd.notna(loans_to_assets) else "—", f"Dư nợ {loans/1e12:,.0f} nghìn tỷ")
        render_static_metric(bs2, "Tiền gửi KH / Tổng nợ phải trả", f"{deps_to_liab:.1f}%" if pd.notna(deps_to_liab) else "—", f"Tiền gửi {deps/1e12:,.0f} nghìn tỷ")
        render_static_metric(bs3, "Vốn chủ / Tổng tài sản", f"{row.get('equity_to_assets_pct', np.nan):.2f}%", "Bộ đệm vốn trực tiếp")
        render_static_metric(bs4, "ROE (TTM) · NIM (TTM)", f"{row.get('roe_pct', np.nan):.1f}% · {row.get('nim_pct', np.nan):.2f}%", f"Chi phí CIR: {row.get('cir_pct', np.nan):.1f}%")

        # Side-by-side: P&L Waterfall (Left) + Bank Explanation from PDF (Right)
        wf_col, ex_col = st.columns([0.62, 0.38], gap="medium")

        with wf_col:
            @st.fragment
            def _render_waterfall_frag() -> None:
                def _draw_waterfall() -> None:
                    wf_mode = st.radio("Chế độ dòng chảy lợi nhuận", options=["1 Quý chọn", "4 Quý gần nhất (TTM)"], horizontal=True, key="p4_wf_mode")
                    yr, qtr = int(sel_q[:4]), int(sel_q[-1])
                    fs_tk = fs_all[fs_all["ticker"] == ticker].sort_values(["fiscal_year", "fiscal_quarter"])
                    up_fs = fs_tk[(fs_tk["fiscal_year"] < yr) | ((fs_tk["fiscal_year"] == yr) & (fs_tk["fiscal_quarter"] <= qtr))]
                    if wf_mode == "4 Quý gần nhất (TTM)" and len(up_fs) >= 4:
                        agg_row = up_fs.tail(4)[
                            [
                                "net_interest_income", "net_fee_income", "net_gain_fx", "net_gain_securities",
                                "total_operating_income", "general_and_admin_expenses", "provision_expense_signed",
                                "net_profit_before_tax", "net_profit_after_tax",
                            ]
                        ].sum().to_dict()
                        wf = compute_waterfall_components(agg_row)
                        lbl_period = f"TTM kết thúc {sel_q}"
                    else:
                        wf = compute_waterfall_components(row)
                        lbl_period = sel_q

                    x_steps = ["Lãi thuần\n(NII)", "Dịch vụ\n(NFI)", "Ngoại hối\n(FX)", "Chứng khoán", "Khác thuần", "Tổng TN\n(TOI)", "Chi phí\n(OPEX)", "LN trước DP\n(PPOP)", "Dự phòng\nRRTD", "LNTT\n(PBT)", "LNST\n(NPAT)"]
                    measures = ["relative", "relative", "relative", "relative", "relative", "total", "relative", "total", "relative", "total", "total"]
                    y_vals = [
                        wf["nii"], wf["nfi"], wf["fx"], wf["sec"], wf["other_true"],
                        wf["toi"], -wf["opex_abs"], wf["ppop"], -wf["prov_signed"], wf["pbt"], wf["npat"],
                    ]
                    fig_wf = go.Figure(
                        go.Waterfall(
                            orientation="v",
                            measure=measures,
                            x=x_steps,
                            y=y_vals,
                            text=[f"{v:+,.0f}" if m == "relative" else f"{v:,.0f}" for v, m in zip(y_vals, measures)],
                            textposition="outside",
                            textfont=dict(size=11),
                            increasing=dict(marker=dict(color="#0F766E")),
                            decreasing=dict(marker=dict(color="#DC2626")),
                            totals=dict(marker=dict(color="#1E3A5F")),
                            connector=dict(line=dict(color="#CBD5E1", width=1)),
                        )
                    )
                    apply_plotly_layout(fig_wf, height=355, margin=dict(l=48, r=16, t=34, b=54), show_legend=False)
                    fig_wf.update_yaxes(title_text="Tỷ VND")
                    st.plotly_chart(fig_wf, use_container_width=True, key="p4_wf_chart")

                    p_ratio = wf["prov_to_ppop_pct"]
                    prov_note = "hoàn nhập dự phòng" if wf["prov_signed"] < 0 else "tỷ trọng trích lập dự phòng"
                    st.caption(
                        f"**{lbl_period}:** `TOI` = **{wf['toi']:,.0f} tỷ** · `PPOP` = **{wf['ppop']:,.0f} tỷ** · "
                        f"`Dự phòng / PPOP` = **{p_ratio:.1f}%** ({prov_note}) · `PBT` = **{wf['pbt']:,.0f} tỷ** · `NPAT` = **{wf['npat']:,.0f} tỷ**."
                    )

                render_chart_card(
                    title=f"Thác Lợi nhuận {ticker} (Thu nhập → Lãi trước dự phòng → Lợi nhuận)",
                    subtitle="Phân tách cơ cấu nguồn thu nhập, chi phí vận hành và trích lập dự phòng tạo nên lợi nhuận",
                    render_body_fn=_draw_waterfall,
                    metric_keys=["PPOP", "PROVISION_TO_PPOP", "CIR"],
                    help_parts={
                        "why": "Biểu đồ thác nước phân tách đóng góp từ thu nhập lãi thuần, thu phí dịch vụ, kinh doanh ngoại hối/chứng khoán — cũng như phần giảm trừ từ chi phí vận hành và trích lập dự phòng.",
                        "how_to_read": (
                            "- **Các cột xanh bên trái:** Từng nguồn tiền chảy vào tạo nên Tổng thu nhập hoạt động (TOI).\n"
                            "- **Cột đỏ OPEX:** Chi phí vận hành (lương, mặt bằng, công nghệ) trừ đi để ra Lợi nhuận thuần trước dự phòng (PPOP).\n"
                            "- **Cột Dự phòng:** Phần trích lập cho nợ xấu (nếu có màu xanh là ngân hàng được hoàn nhập dự phòng) để ra Lợi nhuận trước thuế (PBT)."
                        ),
                    },
                    key_prefix="p4_wf",
                )

            _render_waterfall_frag()

        with ex_col:
            with st.container(border=True):
                st.markdown(f"**📝 Ngân hàng giải trình biến động lợi nhuận sau thuế (2026Q3)**")
                st.caption("Trích nguyên văn lý do từ công văn giải trình chính thức (theo Thông tư 96 chỉ bắt buộc khi LNST biến động ≥ 10% so cùng kỳ).")
                lnst_chg = pdf_row.get("lnst_change_pct")
                raw_reasons = pdf_row.get("lnst_variance_reasons_json")
                reasons: List[str] = []
                if isinstance(raw_reasons, str) and raw_reasons.strip():
                    try:
                        parsed = json.loads(raw_reasons)
                        if isinstance(parsed, list):
                            reasons = [str(x) for x in parsed if str(x).strip()]
                    except Exception:
                        reasons = []

                if pd.notna(lnst_chg):
                    st.metric("Biến động LNST (theo công văn Q3/2026)", f"{float(lnst_chg):+.2f}%")

                if reasons:
                    for idx_r, rtxt in enumerate(reasons, start=1):
                        st.markdown(f"{idx_r}. {rtxt}")
                    expl_url = pdf_row.get("explanation_pdf_url")
                    cit = {}
                    if isinstance(pdf_row.get("citations_json"), str):
                        try:
                            cit = json.loads(pdf_row["citations_json"])
                        except Exception:
                            cit = {}
                    p_exp = (cit.get("explanation") or {}).get("page")
                    if p_exp:
                        st.caption(f"Trích dẫn: Trang {p_exp} công văn giải trình Q3/2026.")
                    b_u, b_loc = st.columns(2)
                    with b_u:
                        if isinstance(expl_url, str) and expl_url.startswith("http"):
                            st.link_button("📄 Mở công văn gốc ↗", expl_url, use_container_width=True)
                    with b_loc:
                        lp = resolve_local_pdf_path(ticker, "GIAI_TRINH_Q3")
                        if lp is not None:
                            st.download_button(
                                "⬇️ Tải PDF cục bộ",
                                data=lp.read_bytes(),
                                file_name=lp.name,
                                mime="application/pdf",
                                use_container_width=True,
                                key=f"p4_dl_gt_{ticker}",
                            )
                else:
                    st.info(
                        f"**{ticker}** không có công văn giải trình biến động LNST riêng trong bộ hồ sơ Q3/2026 "
                        "(thường do mức thay đổi LNST dưới ngưỡng 10% hoặc gộp trong thuyết minh)."
                    )

            # Balanced Revenue Structure card right below LNST explanation (eliminates right-column dead space)
            wf_cur = compute_waterfall_components(row)
            toi_base = max(abs(wf_cur["toi"]), 1.0)
            rev_df = pd.DataFrame(
                [
                    {"Nguồn thu": "Thu nhập lãi thuần (NII)", "Giá trị (tỷ)": round(wf_cur["nii"], 1), "Tỷ trọng (%)": round(max(0.0, wf_cur["nii"] / toi_base * 100.0), 1)},
                    {"Nguồn thu": "Thu phí dịch vụ (NFI)", "Giá trị (tỷ)": round(wf_cur["nfi"], 1), "Tỷ trọng (%)": round(max(0.0, wf_cur["nfi"] / toi_base * 100.0), 1)},
                    {"Nguồn thu": "Ngoại hối & Chứng khoán", "Giá trị (tỷ)": round(wf_cur["fx"] + wf_cur["sec"], 1), "Tỷ trọng (%)": round(max(0.0, (wf_cur["fx"] + wf_cur["sec"]) / toi_base * 100.0), 1)},
                    {"Nguồn thu": "Thu nhập khác thuần", "Giá trị (tỷ)": round(wf_cur["other_true"], 1), "Tỷ trọng (%)": round(max(0.0, wf_cur["other_true"] / toi_base * 100.0), 1)},
                ]
            )
            with st.container(border=True):
                st.markdown(f"**📊 Cơ cấu Nguồn thu nhập {ticker} ({sel_q})**")
                st.caption(f"Tỷ trọng từng mảng trong Tổng thu nhập hoạt động (`TOI = {wf_cur['toi']:,.0f} tỷ`).")
                st.dataframe(
                    rev_df,
                    use_container_width=True,
                    height=38 * (len(rev_df) + 1) + 4,
                    hide_index=True,
                    column_config={
                        "Giá trị (tỷ)": st.column_config.NumberColumn("Tỷ VND", format="%,.0f"),
                        "Tỷ trọng (%)": st.column_config.ProgressColumn("Tỷ trọng", format="%.1f%%", min_value=0, max_value=100),
                    },
                )

        # 2x2 8-year trend grid vs 27-bank median (connectgaps=False, 2021Q2 marked)
        def _draw_2x2_trends() -> None:
            r_all = rat_all.sort_values(["fiscal_year", "fiscal_quarter"]).copy()
            r_all["period"] = r_all["fiscal_year"].astype(str) + "Q" + r_all["fiscal_quarter"].astype(str)
            r_all["roe_pct"] = r_all["roe"] * 100.0
            r_all["nim_pct"] = r_all["net_interest_margin"] * 100.0
            r_all["cir_pct"] = r_all["cost_to_income_ratio"] * 100.0
            r_all["casa_pct"] = r_all["casa_ratio"] * 100.0
            r_all["npl_pct"] = r_all["npl_ratio"] * 100.0
            r_all["llr_pct"] = r_all["loan_loss_reserve_to_npls"] * 100.0
            r_all["lg_pct"] = r_all["loan_growth_yoy"] * 100.0
            r_all["dg_pct"] = r_all["deposit_growth_yoy"] * 100.0

            all_p = sorted(r_all["period"].unique())
            tk_h = r_all[r_all["ticker"] == ticker].set_index("period")
            med_h = r_all.groupby("period")[["roe_pct", "nim_pct", "cir_pct", "casa_pct", "npl_pct", "llr_pct", "lg_pct", "dg_pct"]].median()
            med_h.loc[MISSING_QUARTER_2021Q2] = np.nan

            fig22 = make_subplots(
                rows=2,
                cols=2,
                subplot_titles=(
                    "(1) ROE (%) & NIM (%)",
                    "(2) CIR (%) & CASA (%)",
                    "(3) Nợ xấu NPL (%) & Bao phủ LLR (%)",
                    "(4) Tăng trưởng Tín dụng & Huy động YoY (%)",
                ),
                specs=[
                    [{"secondary_y": True}, {"secondary_y": False}],
                    [{"secondary_y": True}, {"secondary_y": False}],
                ],
                vertical_spacing=0.18,
                horizontal_spacing=0.10,
            )

            def _ser(df_src: pd.DataFrame, col: str) -> List[Any]:
                return df_src[col].reindex(all_p).tolist() if col in df_src.columns else [np.nan] * len(all_p)

            # (1) ROE & NIM
            fig22.add_trace(go.Scatter(x=all_p, y=_ser(tk_h, "roe_pct"), name=f"{ticker} ROE", line=dict(color="#0F3D5E", width=2.2), connectgaps=False), row=1, col=1, secondary_y=False)
            fig22.add_trace(go.Scatter(x=all_p, y=_ser(med_h, "roe_pct"), name="TV 27NH ROE", line=dict(color="#94A3B8", width=1.4, dash="dash"), connectgaps=False), row=1, col=1, secondary_y=False)
            fig22.add_trace(go.Scatter(x=all_p, y=_ser(tk_h, "nim_pct"), name=f"{ticker} NIM", line=dict(color="#D97706", width=2.0), connectgaps=False), row=1, col=1, secondary_y=True)

            # (2) CIR & CASA
            fig22.add_trace(go.Scatter(x=all_p, y=_ser(tk_h, "cir_pct"), name=f"{ticker} CIR", line=dict(color="#DC2626", width=2.2), connectgaps=False), row=1, col=2)
            fig22.add_trace(go.Scatter(x=all_p, y=_ser(tk_h, "casa_pct"), name=f"{ticker} CASA", line=dict(color="#0D9488", width=2.2), connectgaps=False), row=1, col=2)
            fig22.add_trace(go.Scatter(x=all_p, y=_ser(med_h, "casa_pct"), name="TV 27NH CASA", line=dict(color="#94A3B8", width=1.4, dash="dash"), connectgaps=False), row=1, col=2)

            # (3) NPL & LLR
            fig22.add_trace(go.Scatter(x=all_p, y=_ser(tk_h, "npl_pct"), name=f"{ticker} NPL", line=dict(color="#DC2626", width=2.2), connectgaps=False), row=2, col=1, secondary_y=False)
            fig22.add_trace(go.Scatter(x=all_p, y=_ser(med_h, "npl_pct"), name="TV 27NH NPL", line=dict(color="#94A3B8", width=1.4, dash="dash"), connectgaps=False), row=2, col=1, secondary_y=False)
            fig22.add_trace(go.Scatter(x=all_p, y=_ser(tk_h, "llr_pct"), name=f"{ticker} LLR", line=dict(color="#0D9488", width=2.0), connectgaps=False), row=2, col=1, secondary_y=True)

            # (4) Loan & Deposit growth YoY
            fig22.add_trace(go.Scatter(x=all_p, y=_ser(tk_h, "lg_pct"), name=f"{ticker} TD YoY", line=dict(color="#1D4ED8", width=2.2), connectgaps=False), row=2, col=2)
            fig22.add_trace(go.Scatter(x=all_p, y=_ser(tk_h, "dg_pct"), name=f"{ticker} HĐ YoY", line=dict(color="#D97706", width=2.0), connectgaps=False), row=2, col=2)
            fig22.add_trace(go.Scatter(x=all_p, y=_ser(med_h, "lg_pct"), name="TV 27NH TD YoY", line=dict(color="#94A3B8", width=1.4, dash="dash"), connectgaps=False), row=2, col=2)

            apply_plotly_layout(fig22, height=580, margin=dict(l=48, r=48, t=44, b=95))
            fig22.update_layout(
                legend=dict(
                    orientation="h",
                    yanchor="top",
                    y=-0.13,
                    xanchor="center",
                    x=0.5,
                    font=dict(size=11, color=TEXT_PRIMARY),
                    bgcolor="rgba(255,255,255,0.92)",
                )
            )
            fig22.update_yaxes(tickformat=".1f", secondary_y=True)
            fig22.update_xaxes(nticks=10, tickangle=-35)
            st.plotly_chart(fig22, use_container_width=True, key="p4_2x2_trends")

        render_chart_card(
            title=f"Xu hướng 8 năm của {ticker} so với Mặt bằng 27 Ngân hàng (2018Q1–2026Q3)",
            subtitle="Đường màu = Ngân hàng này · Đường đứt nét xám = Trung vị 27 NH qua các chu kỳ",
            render_body_fn=_draw_2x2_trends,
            metric_keys=["ROE", "NIM", "CIR", "CASA", "NPL", "LLR", "LOAN_GROWTH_YOY", "DEPOSIT_GROWTH_YOY"],
            help_parts={
                "why": "Đặt 4 cặp chỉ tiêu cốt lõi giai đoạn 2018–2026 cạnh trung vị ngành để đánh giá sự cải thiện hay suy giảm mang tính dài hạn.",
                "how_to_read": (
                    "- **Ô Trên–Trái (Sinh lời):** ROE & NIM duy trì trên trung vị ngành và ổn định.\n"
                    "- **Ô Trên–Phải (Hiệu quả vốn):** Chi phí CIR có xu hướng giảm trong khi tỷ lệ CASA tăng phản ánh lợi thế vận hành.\n"
                    "- **Ô Dưới–Trái (Rủi ro nợ):** Nợ xấu NPL thấp kết hợp bao phủ LLR cao cho thấy bộ đệm phòng thủ tốt.\n"
                    "- **Ô Dưới–Phải (Tăng trưởng):** Đối chiếu nhịp tăng trưởng tín dụng và huy động vốn theo năm."
                ),
                "caveat": "Quý 2021Q2 được ngắt đoạn do thiếu số liệu tỷ số của 23/27 ngân hàng.",
            },
            key_prefix="p4_trends",
        )

    # ==================================================================
    # TAB 4.2 — 5 LOAN GROUPS (TT31/2024) & PDF AUDIT TRACEABILITY
    # ==================================================================
    with tab2:
        if pdf_tk_hist.empty:
            st.info(f"Chưa có bản ghi thuyết minh PDF cho {ticker}.")
        else:
            avail_pdf_pers = sorted(pdf_tk_hist["period_name"].dropna().unique().tolist(), reverse=True)
            def_pdf_per = sel_q if sel_q in avail_pdf_pers else avail_pdf_pers[0]
            p_sel_c, p_info_c = st.columns([0.28, 0.72], vertical_alignment="center")
            with p_sel_c:
                sel_pdf_q = st.selectbox(
                    "Kỳ thuyết minh PDF",
                    options=avail_pdf_pers,
                    index=avail_pdf_pers.index(def_pdf_per),
                    key=f"p4_pdf_per_{ticker}",
                )
            pdf_row = pdf_tk_hist[pdf_tk_hist["period_name"] == sel_pdf_q].iloc[0].to_dict()
            eff_status = str(pdf_row.get("effective_dq_status") or "")
            eff_period = str(pdf_row.get("effective_period") or sel_pdf_q)
            diff_v = float(pdf_row.get("loan_diff_pct") or 0.0)
            warn_note = ""
            if eff_status == "WARNING":
                if diff_v < 0.5:
                    warn_note = " *(Khớp tổng dư nợ với BCTC chính; thiếu đánh số trang trích dẫn PDF)*"
                else:
                    warn_note = f" *(Chênh {diff_v:.2f}% so với dư nợ hợp nhất)*"
            with p_info_c:
                st.caption(
                    f"Trạng thái đối soát: **{format_pdf_status_badge(eff_status, eff_period)}** · "
                    f"Kỳ hiệu lực: **{eff_period}** · Sai lệch dư nợ PDF vs BCTC chính: **{diff_v:.2f}%**"
                    + warn_note
                    + (f" *(dùng số liệu soát xét {eff_period})*" if eff_status in ("VERIFIED_H1_FALLBACK", "VERIFIED_PRIOR_FALLBACK") else "")
                    + (" *(thuyết minh phân loại nợ theo phạm vi NH mẹ)*" if eff_status == "VERIFIED_BANK_ONLY_SCOPE" else "")
                )

            # Metric Cards row: Accrued interest, Corp Bond, Real Estate, CAR, Auditor (uniform height, zero fake arrows)
            m1, m2, m3, m4, m5 = st.columns([1.0, 1.0, 1.0, 1.0, 1.35])
            render_static_metric(m1, "Lãi dự thu / TTS", format_pdf_na(pdf_row.get("effective_accrued_interest_to_assets_pct")), eff_period, help="Tỷ lệ lãi đã ghi nhận thu nhập nhưng chưa thu tiền mặt trên tổng tài sản.")
            render_static_metric(m2, "TPDN / Dư nợ", format_pdf_na(pdf_row.get("effective_corp_bond_to_loans_pct"), "%", pdf_row.get("corp_bond_source_period")), "Thuyết minh PDF", help="Tỷ trọng trái phiếu doanh nghiệp trên tổng dư nợ tín dụng.")
            render_static_metric(m3, "Cho vay BĐS", format_pdf_na(pdf_row.get("effective_re_lending_ratio_pct"), "%", pdf_row.get("re_lending_source_period")), "Thuyết minh PDF", help="Tỷ trọng dư nợ cho vay lĩnh vực bất động sản.")
            car_val = row.get("car_pct")
            car_cf = bool(row.get("car_is_carried_forward_bronze", True))
            car_lbl = "PDF Q3/2026" if (not car_cf and pd.notna(car_val)) else "Mang sang 2025H1"
            render_static_metric(m4, "CAR (Tối thiểu 8%)", f"{car_val:.2f}%" if pd.notna(car_val) else "N/A", car_lbl if pd.notna(car_val) else "Chưa công bố", help="Hệ số an toàn vốn tối thiểu theo chuẩn Basel II (đa số ngân hàng công bố bán niên).")
            aud_op_t2 = str(pdf_row.get("auditor_opinion") or "—")
            aud_vi_t2 = {"UNQUALIFIED": "Chấp nhận TP", "QUALIFIED": "Ngoại trừ", "EMPHASIS_OF_MATTER": "Cần nhấn mạnh"}.get(aud_op_t2, aud_op_t2)
            aud_help = "Chấp nhận toàn phần: mức đánh giá tốt nhất của kiểm toán độc lập, báo cáo không có ngoại trừ trọng yếu." if aud_op_t2 == "UNQUALIFIED" else None
            render_static_metric(m5, "Ý kiến kiểm toán", aud_vi_t2, f"Kỳ {str(pdf_row.get('auditor_source_period') or '—')}", help=aud_help)

            emp_raw = pdf_row.get("emphasis_summary")
            emp_txt = str(emp_raw).strip() if pd.notna(emp_raw) else ""
            if emp_txt.lower() in ("nan", "none", "null", "-"):
                emp_txt = ""
            if pdf_row.get("auditor_firm"):
                st.caption(
                    f"Đơn vị kiểm toán/soát xét: **{pdf_row.get('auditor_firm')}** ({pdf_row.get('auditor_source_period')})"
                    + (f" · *Vấn đề nhấn mạnh:* {emp_txt}" if emp_txt else "")
                )

            c_l5, c_r5 = st.columns([0.55, 0.45], gap="medium")
            with c_l5:
                def _draw_5groups() -> None:
                    if eff_status == "VERIFIED_H1_FALLBACK":
                        st.warning(
                            "Số liệu 5 nhóm nợ Q3/2026 của **OCB** có chênh lệch lớn so với tổng dư nợ BCTC chính (`95,9%`). "
                            f"Hiển thị tỷ lệ đã soát xét từ báo cáo **2026H1**: "
                            f"**Nợ nhóm 2 = {pdf_row.get('effective_group_2_ratio_pct'):.2f}%**, **NPL = {pdf_row.get('effective_npl_pdf_ratio_pct'):.2f}%**."
                        )
                        return

                    g_vals = [
                        ("Nhóm 1 · Đủ tiêu chuẩn", pdf_row.get("group_1_bn")),
                        ("Nhóm 2 · Cần chú ý", pdf_row.get("group_2_bn")),
                        ("Nhóm 3 · Dưới tiêu chuẩn", pdf_row.get("group_3_bn")),
                        ("Nhóm 4 · Nghi ngờ", pdf_row.get("group_4_bn")),
                        ("Nhóm 5 · Có khả năng mất vốn", pdf_row.get("group_5_bn")),
                    ]
                    tot_bn = sum(float(v) for _, v in g_vals if pd.notna(v)) or 1.0
                    tbl_5 = pd.DataFrame(
                        [
                            {
                                "Nhóm nợ (TT31/2024)": lbl,
                                "Dư nợ (tỷ VND)": round(float(v), 1) if pd.notna(v) else np.nan,
                                "Tỷ trọng (%)": round(float(v) / tot_bn * 100.0, 2) if pd.notna(v) else np.nan,
                            }
                            for lbl, v in g_vals
                        ]
                    )
                    # Bar chart focused on Groups 2-5 so Group 1 (~95%) doesn't squash them
                    prob = tbl_5.iloc[1:].copy()
                    fig_g = go.Figure(
                        go.Bar(
                            x=prob["Nhóm nợ (TT31/2024)"],
                            y=prob["Tỷ trọng (%)"],
                            marker_color=["#F59E0B", "#F97316", "#EF4444", "#991B1B"],
                            text=[f"{p:.2f}%<br>({b:,.0f} tỷ)" if pd.notna(p) else "—" for p, b in zip(prob["Tỷ trọng (%)"], prob["Dư nợ (tỷ VND)"])],
                            textposition="outside",
                        )
                    )
                    apply_plotly_layout(fig_g, height=270, margin=dict(l=42, r=14, t=26, b=40), show_legend=False)
                    fig_g.update_yaxes(title_text="% tổng dư nợ phân loại")
                    st.plotly_chart(fig_g, use_container_width=True, key="p4_5groups_bar")
                    st.dataframe(
                        tbl_5,
                        use_container_width=True,
                        hide_index=True,
                        column_config={
                            "Dư nợ (tỷ VND)": st.column_config.NumberColumn("Dư nợ (tỷ)", format="%,.1f"),
                            "Tỷ trọng (%)": st.column_config.ProgressColumn("Tỷ trọng (%)", format="%.2f%%", min_value=0, max_value=100),
                        },
                    )

                    st.caption(
                        f"**Đối chiếu NPL:** Thuyết minh PDF = **{pdf_row.get('effective_npl_pdf_ratio_pct'):.2f}%** vs "
                        f"BCTC chính = **{row.get('npl_pct', np.nan):.2f}%** (chênh lệch dư nợ: {pdf_row.get('loan_diff_pct', 0.0):.2f}%)."
                    )

                render_chart_card(
                    title=f"Cấu trúc 5 Nhóm nợ theo Thông tư 31/2024 — {ticker} ({eff_period})",
                    subtitle="Hiển thị riêng Nhóm 2–5 để quan sát rõ cơ cấu nợ có vấn đề; bảng bên dưới gồm đầy đủ 5 nhóm",
                    render_body_fn=_draw_5groups,
                    metric_keys=["NPL", "GROUP2_RATIO"],
                    help_parts={
                        "why": "Cùng một tỷ lệ nợ xấu 2%, nhưng nếu phần lớn nằm ở Nhóm 5 (tỷ lệ trích lập 100%) áp lực dự phòng sẽ lớn hơn Nhóm 3; Nợ nhóm 2 giúp theo dõi rủi ro chuyển nhóm.",
                        "how_to_read": (
                            "- **Nhóm 2 (Nợ cần chú ý, màu vàng):** Khoản vay quá hạn 10–90 ngày — nguồn dự báo sớm cho nợ xấu 1–2 quý tới.\n"
                            "- **Nhóm 3, 4, 5 (màu cam → đỏ đậm):** Cấu thành Nợ xấu (NPL); tỷ trọng Nhóm 5 càng lớn thì áp lực trích lập/xóa nợ càng cao."
                        ),
                        "caveat": "Số liệu trích xuất trực tiếp từ thuyết minh báo cáo tài chính PDF và có cột đối chiếu sai lệch với dữ liệu BCTC chuẩn hóa.",
                    },
                    key_prefix="p4_g5",
                )

            with c_r5:
                with st.container(border=True):
                    st.markdown("**🔍 Trích dẫn nguyên văn & Đối chứng PDF gốc**")
                    cit_dict: Dict[str, Any] = {}
                    if isinstance(pdf_row.get("citations_json"), str) and pdf_row["citations_json"].strip():
                        try:
                            cit_dict = json.loads(pdf_row["citations_json"])
                        except Exception:
                            cit_dict = {}

                    for c_key, c_lbl in [
                        ("loan_quality_tt11", "5 nhóm nợ (Thông tư 31/2024)"),
                        ("accrued_interest", "Lãi & phí phải thu"),
                        ("corporate_bonds", "Trái phiếu doanh nghiệp"),
                        ("real_estate_lending", "Cho vay Bất động sản"),
                        ("auditor", "Báo cáo kiểm toán / soát xét"),
                    ]:
                        item = cit_dict.get(c_key) or {}
                        quote = str(item.get("quote") or "").strip()
                        pg = item.get("page")
                        per = item.get("period") or ""
                        if quote or pg:
                            meta_bits = []
                            if pg:
                                meta_bits.append(f"Trang {pg}")
                            if per:
                                meta_bits.append(str(per))
                            meta_s = f" *({' · '.join(meta_bits)})*" if meta_bits else ""
                            st.markdown(f"- **{c_lbl}**{meta_s}:")
                            if quote:
                                # Clean raw English extractor notes if present
                                is_en_meta = sum(1 for w in ("million vnd", "on page", "of the pdf", "statement of") if w in quote.lower()) >= 2
                                clean_q = "Số liệu trích từ bảng thuyết minh BCTC gốc (xem chi tiết tại tài liệu PDF bên dưới)." if is_en_meta else f"\"{quote[:220]}{'…' if len(quote) > 220 else ''}\""
                                st.caption(clean_q)

                    st.divider()
                    st.markdown("**Mở / Tải tài liệu PDF đối chứng:**")
                    u1, u2 = st.columns(2)
                    with u1:
                        src_u = pdf_row.get("source_pdf_url")
                        if isinstance(src_u, str) and src_u.startswith("http"):
                            st.link_button("🌐 Mở BCTC Q3 gốc ↗", src_u, use_container_width=True)
                        aud_u = pdf_row.get("auditor_pdf_url")
                        if isinstance(aud_u, str) and aud_u.startswith("http"):
                            st.link_button("🌐 Mở BCTC 6T Soát xét ↗", aud_u, use_container_width=True)
                    with u2:
                        lp_q3 = resolve_local_pdf_path(ticker, "BCTC_PERIOD", period=sel_pdf_q)
                        if lp_q3 is not None:
                            st.download_button(
                                f"⬇️ Tải BCTC {sel_pdf_q} cục bộ",
                                data=lp_q3.read_bytes(),
                                file_name=lp_q3.name,
                                mime="application/pdf",
                                use_container_width=True,
                                key=f"p4_dl_pdf_{ticker}_{sel_pdf_q}",
                            )
                        if sel_pdf_q == "2026Q3":
                            lp_h1 = resolve_local_pdf_path(ticker, "BCTC_H1")
                            if lp_h1 is not None:
                                st.download_button(
                                    "⬇️ Tải BCTC 6T cục bộ",
                                    data=lp_h1.read_bytes(),
                                    file_name=lp_h1.name,
                                    mime="application/pdf",
                                    use_container_width=True,
                                    key=f"p4_dl_h1_{ticker}",
                                )

            # Multi-quarter PDF notes trend chart (2x2) when >= 2 quarters exist
            if len(pdf_tk_hist) >= 2:
                def _draw_pdf_trends() -> None:
                    p_all_valid = pdf_all[
                        ~pdf_all["effective_dq_status"].fillna("").isin(
                            ["VERIFIED_H1_FALLBACK", "VERIFIED_PRIOR_FALLBACK", "VERIFIED_BANK_ONLY_SCOPE", "QUARANTINED", "NO_BCTC", ""]
                        )
                    ].copy()
                    p_med = p_all_valid.groupby("period_name")[
                        [
                            "effective_group_2_ratio_pct",
                            "effective_accrued_interest_to_assets_pct",
                            "effective_corp_bond_to_loans_pct",
                            "effective_re_lending_ratio_pct",
                        ]
                    ].median()
                    x_pers = sorted(pdf_all["period_name"].dropna().unique().tolist())
                    tk_idx = pdf_tk_hist.set_index("period_name")

                    fig_pt = make_subplots(
                        rows=2,
                        cols=2,
                        subplot_titles=(
                            "(1) Nợ nhóm 2 / Dư nợ (%)",
                            "(2) Lãi dự thu / Tổng tài sản (%)",
                            "(3) TPDN / Dư nợ (%)",
                            "(4) Cho vay BĐS / Dư nợ (%)",
                        ),
                        vertical_spacing=0.22,
                        horizontal_spacing=0.10,
                    )
                    panels_cfg = [
                        (1, 1, "effective_group_2_ratio_pct", "#D97706"),
                        (1, 2, "effective_accrued_interest_to_assets_pct", "#0F3D5E"),
                        (2, 1, "effective_corp_bond_to_loans_pct", "#7C3AED"),
                        (2, 2, "effective_re_lending_ratio_pct", "#DC2626"),
                    ]
                    for r_i, c_i, col_n, clr in panels_cfg:
                        y_tk = [float(tk_idx.at[p, col_n]) if (p in tk_idx.index and pd.notna(tk_idx.at[p, col_n])) else np.nan for p in x_pers]
                        y_md = [float(p_med.at[p, col_n]) if (p in p_med.index and pd.notna(p_med.at[p, col_n])) else np.nan for p in x_pers]
                        fig_pt.add_trace(
                            go.Scatter(x=x_pers, y=y_tk, name=f"{ticker}" if (r_i == 1 and c_i == 1) else col_n, showlegend=(r_i == 1 and c_i == 1), mode="lines+markers", line=dict(color=clr, width=2.3), marker=dict(size=6), connectgaps=False),
                            row=r_i, col=c_i,
                        )
                        fig_pt.add_trace(
                            go.Scatter(x=x_pers, y=y_md, name="Trung vị ngành (mẫu sạch)" if (r_i == 1 and c_i == 1) else "TV", showlegend=(r_i == 1 and c_i == 1), mode="lines", line=dict(color="#94A3B8", width=1.6, dash="dash"), connectgaps=False),
                            row=r_i, col=c_i,
                        )
                    apply_plotly_layout(fig_pt, height=450, margin=dict(l=46, r=20, t=44, b=64))
                    fig_pt.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.12, xanchor="center", x=0.5))
                    st.plotly_chart(fig_pt, use_container_width=True, key=f"p4_pdf_trends_{ticker}")

                render_chart_card(
                    title=f"Xu hướng các chỉ tiêu Thuyết minh PDF của {ticker} ({pdf_tk_hist['period_name'].iloc[0]}–{pdf_tk_hist['period_name'].iloc[-1]})",
                    subtitle="Đường màu = Ngân hàng này · Đường đứt nét xám = Trung vị ngành trên các hồ sơ khớp chuẩn; ô thiếu giữ ngắt đoạn",
                    render_body_fn=_draw_pdf_trends,
                    metric_keys=["GROUP2_RATIO", "ACCRUED_INTEREST", "CORP_BOND_RATIO", "RE_LENDING_RATIO"],
                    help_parts={
                        "why": "Theo dõi diễn biến nhiều quý liên tiếp của nợ nhóm 2, lãi dự thu, trái phiếu doanh nghiệp và cho vay bất động sản — các chỉ tiêu không có trong API bảng thông thường.",
                        "how_to_read": "Đường đi lên đều ở nợ nhóm 2 hoặc lãi dự thu là tín hiệu sớm cần đối chiếu trực tiếp với báo cáo gốc.",
                        "caveat": "Các kỳ khuyết thuyết minh hoặc bị gắn cờ lệch phạm vi được tách khỏi trung vị ngành và không tự nối qua chỗ trống.",
                    },
                    key_prefix="p4_pdf_tr",
                )

    # ==================================================================
    # TAB 4.3 — HISTORICAL P/B BAND, PRICE + EVENTS, DISCLOSURES, GOVERNANCE
    # ==================================================================
    with tab3:
        c_pb, c_px = st.columns([0.46, 0.54], gap="medium")

        with c_pb:
            def _draw_pb_band() -> None:
                pb_h = get_pb_history(ticker, mode)
                if pb_h.empty or pb_h["pb_ratio"].dropna().empty:
                    st.info("Thiếu lịch sử P/B.")
                    return
                all_p = sorted(
                    (rat_all["fiscal_year"].astype(str) + "Q" + rat_all["fiscal_quarter"].astype(str)).unique()
                )
                s_pb = pb_h.set_index("quarter_label")["pb_ratio"].reindex(all_p)
                p25 = float(pb_h["p25"].iloc[0]) if "p25" in pb_h.columns else np.nan
                p50 = float(pb_h["p50"].iloc[0]) if "p50" in pb_h.columns else np.nan
                p75 = float(pb_h["p75"].iloc[0]) if "p75" in pb_h.columns else np.nan

                fig_pb = go.Figure()
                if pd.notna(p25) and pd.notna(p75):
                    fig_pb.add_hrect(y0=p25, y1=p75, fillcolor="#CCFBF1", opacity=0.45, line_width=0, annotation_text="Vùng phổ biến 8 năm (P25–P75)", annotation_position="top right", annotation_font_size=10.5)
                if pd.notna(p50):
                    fig_pb.add_hline(y=p50, line_dash="dash", line_color="#0F766E", annotation_text=f"Trung vị {ticker}: {p50:.2f}x", annotation_position="bottom left", annotation_font_size=10.5)
                fig_pb.add_trace(
                    go.Scatter(
                        x=all_p,
                        y=s_pb.values,
                        name=f"P/B {ticker}",
                        mode="lines+markers",
                        line=dict(color="#1E3A5F", width=2.4),
                        marker=dict(size=4.5),
                        connectgaps=False,
                    )
                )
                if MISSING_QUARTER_2021Q2 in all_p:
                    fig_pb.add_vrect(x0="2021Q1", x1="2021Q3", fillcolor="#FEF3C7", opacity=0.4, line_width=0)
                apply_plotly_layout(fig_pb, height=370, margin=dict(l=46, r=24, t=36, b=48), show_legend=False)
                fig_pb.update_xaxes(tickangle=-45, nticks=12)
                pb_vals = s_pb.dropna()
                pb_lo = float(pb_vals.min()) * 0.85 if not pb_vals.empty else 0.0
                pb_hi = float(pb_vals.max()) * 1.12 if not pb_vals.empty else 3.0
                fig_pb.update_yaxes(title_text="Định giá P/B (lần)", range=[max(0.0, pb_lo), pb_hi])
                st.plotly_chart(fig_pb, use_container_width=True, key="p4_pb_hist_chart")

                pe_cur = row.get("pe_ratio")
                st.caption(
                    f"P/B hiện tại ({sel_q}): **{row.get('pb_ratio', np.nan):.2f}x** (trung vị 8 năm của {ticker}: **{p50:.2f}x**, "
                    f"vùng phổ biến P25–P75: **{p25:.2f}x–{p75:.2f}x**) · Chỉ số P/E (Giá / Lợi nhuận): **{pe_cur:.1f}x**" if pd.notna(pe_cur) else f"P/B hiện tại ({sel_q}): **{row.get('pb_ratio', np.nan):.2f}x**."
                )

            render_chart_card(
                title=f"Vùng Định giá P/B Lịch sử của chính {ticker} (2018Q1–2026Q3)",
                subtitle=f"So mức P/B hiện tại với dải thường thấy trong 8 năm qua của chính {ticker} (đồng bộ giá đóng cửa {pb_date_str})",
                render_body_fn=_draw_pb_band,
                metric_keys=["PB", "PE"],
                help_parts={
                    "why": "Mỗi ngân hàng có một mặt bằng định giá riêng (VD: VCB thường giao dịch ở P/B cao hơn nhiều ngân hàng nhỏ). Vì vậy ngoài so với ngành, cần so P/B hôm nay với chính lịch sử 8 năm của ngân hàng đó.",
                    "how_to_read": (
                        "- **Dải tô màu xanh nhạt ở giữa (P25–P75):** Vùng định giá phổ biến nhất của cổ phiếu này trong 8 năm qua.\n"
                        "- **Đường hiện tại nằm gần mép dưới hoặc dưới dải tô:** Định giá đang thấp hơn lịch sử chính nó.\n"
                        "- **Đường nằm sát mép trên hoặc vượt dải tô:** Thị trường đang trả mức định giá cao hơn thông lệ lịch sử."
                    ),
                    "caveat": f"Định giá P/B thấp chỉ thực sự hấp dẫn khi chất lượng lợi nhuận và nợ xấu không bị suy giảm. P/B kỳ mới nhất được đồng bộ theo giá đóng cửa {pb_date_str}.",
                },
                key_prefix="p4_pb_band",
            )

        with c_px:
            days_map = {"6M": 180, "1Y": 365, "3Y": 1095}
            win_lbl_map = {"6M": "6 tháng", "1Y": "1 năm", "3Y": "3 năm"}
            ohlcv = load_ohlcv_daily(mode)
            ev_all = load_corporate_events()
            px_win_cur = st.session_state.get("p4_px_win", "1Y")
            sub_px_all = ohlcv[ohlcv["ticker"] == ticker].sort_values("trading_date").copy() if not ohlcv.empty else pd.DataFrame()
            start_dt, end_dt = None, None

            def _draw_price_events() -> None:
                nonlocal start_dt, end_dt
                px_win = st.radio(
                    "Khung thời gian giá & công bố",
                    options=["6M", "1Y", "3Y"],
                    format_func=lambda w: win_lbl_map[w],
                    horizontal=True,
                    index=1,
                    key="p4_px_win",
                )
                sub_px = sub_px_all.copy()
                if not sub_px.empty:
                    end_dt = sub_px["trading_date"].max()
                    start_dt = end_dt - pd.Timedelta(days=days_map[px_win])
                    sub_px = sub_px[sub_px["trading_date"] >= start_dt].copy()
                if sub_px.empty:
                    st.info("Không có dữ liệu giá.")
                    return
                ev_tk = ev_all[ev_all["ticker"] == ticker].copy() if not ev_all.empty else pd.DataFrame()
                if not ev_tk.empty:
                    ev_tk["ex_dt"] = pd.to_datetime(ev_tk["exright_date"], errors="coerce")
                    ev_tk = ev_tk[(ev_tk["ex_dt"] >= start_dt) & (ev_tk["ex_dt"] <= end_dt)].dropna(subset=["ex_dt"])

                fig_px = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.70, 0.30], vertical_spacing=0.05)
                fig_px.add_trace(
                    go.Scatter(
                        x=sub_px["trading_date"],
                        y=sub_px["close_price"],
                        name=f"Giá đóng cửa {ticker}",
                        mode="lines",
                        line=dict(color="#1E3A5F", width=2.2),
                    ),
                    row=1,
                    col=1,
                )
                # Mark corporate_events ONLY (zero SMA, zero cluttered disclosure dots)
                ev_x: List[Any] = []
                if not ev_tk.empty:
                    px_map = sub_px.set_index("trading_date")["close_price"]
                    ev_y, ev_txt = [], []
                    for er in ev_tk.itertuples(index=False):
                        idx_hits = sub_px["trading_date"][sub_px["trading_date"] >= er.ex_dt]
                        if len(idx_hits) == 0:
                            continue
                        dt_m = idx_hits.iloc[0]
                        ev_x.append(dt_m)
                        ev_y.append(float(px_map.loc[dt_m]))
                        ev_txt.append(f"<b>{er.ex_dt.strftime('%d/%m/%Y')}</b><br>{er.event_title}")
                    if ev_x:
                        fig_px.add_trace(
                            go.Scatter(
                                x=ev_x,
                                y=ev_y,
                                mode="markers",
                                name="Sự kiện quyền / cổ tức",
                                marker=dict(size=10, color="#D97706", symbol="star", line=dict(width=1, color="#FFFFFF")),
                                text=ev_txt,
                                hovertemplate="%{text}<extra></extra>",
                            ),
                            row=1,
                            col=1,
                        )

                vol_colors = np.where(sub_px["volume_surge_ratio"].fillna(0) >= 1.5, "#0F766E", "#CBD5E1")
                fig_px.add_trace(
                    go.Bar(x=sub_px["trading_date"], y=sub_px["volume"], name="Khối lượng", marker_color=vol_colors),
                    row=2,
                    col=1,
                )
                apply_plotly_layout(fig_px, height=330, margin=dict(l=48, r=16, t=38, b=32))
                fig_px.update_yaxes(title_text="VND", row=1, col=1)
                fig_px.update_yaxes(title_text="KL", row=2, col=1)
                st.plotly_chart(fig_px, use_container_width=True, key="p4_px_events_chart")
                if not ev_x:
                    st.caption(f"ℹ️ Trong khung **{win_lbl_map.get(px_win, px_win)}** gần đây của {ticker} không có ngày chốt quyền cổ tức/phát hành mới; chọn **3 năm** để xem các đợt trước.")

            render_chart_card(
                title=f"Diễn biến Giá cổ phiếu & Các mốc Sự kiện Doanh nghiệp ({win_lbl_map.get(px_win_cur, px_win_cur)})",
                subtitle="Gắn trực tiếp mốc chia cổ tức / phát hành lên đường giá · Cột xanh ngọc = phiên có khối lượng tăng đột biến",
                render_body_fn=_draw_price_events,
                help_parts={
                    "why": "Theo dõi diễn biến giá cổ phiếu gắn với các sự kiện quyền (cổ tức tiền mặt, cổ phiếu thưởng) và các phiên thanh khoản đột biến.",
                    "how_to_read": (
                        "- **Ngôi sao màu cam trên đường giá:** Ngày chốt quyền chia cổ tức hoặc phát hành — rê chuột vào để đọc chi tiết sự kiện.\n"
                        "- **Cột xanh ngọc ở biểu đồ khối lượng phía dưới:** Các phiên có khối lượng giao dịch lớn từ 1,5 lần mức trung bình 20 phiên."
                    ),
                    "caveat": "Giá đã điều chỉnh cổ tức/chia tách đến phiên 11/12/2026 và tự đồng bộ khung thời gian với Sổ Công bố Thông tin ngay bên dưới.",
                },
                key_prefix="p4_px",
            )
            px_win = st.session_state.get("p4_px_win", "1Y")

        # Synchronized Disclosures lookup table inside @st.fragment for instant keyword filtering
        @st.fragment
        def _render_disclosures_frag() -> None:
            with st.container(border=True):
                st.markdown(f"**📜 Sổ Công bố Thông tin của {ticker} (đồng bộ khung {win_lbl_map.get(px_win, px_win)})**")
                dc1, dc2, dc3 = st.columns([1.3, 1.0, 1.3], vertical_alignment="bottom")
                with dc1:
                    kw_grp = st.selectbox("Lọc theo nhóm từ khóa", options=list(DISCLOSURE_KEYWORD_GROUPS.keys()), key="p4_disc_kw_grp")
                with dc2:
                    only_official = st.checkbox("Chỉ Công bố chính thức", value=True, key="p4_disc_official")
                with dc3:
                    free_kw = st.text_input("Tìm thêm từ khóa", value="", key="p4_disc_free_kw")

                disc = load_disclosures_feed()
                sub_d = disc[disc["ticker"] == ticker].copy() if not disc.empty else pd.DataFrame()
                if not sub_d.empty:
                    sub_d["dt"] = pd.to_datetime(sub_d["full_date"], errors="coerce")
                    if start_dt is not None and end_dt is not None:
                        sub_d = sub_d[(sub_d["dt"] >= start_dt) & (sub_d["dt"] <= end_dt)]
                    if only_official:
                        sub_d = sub_d[sub_d["is_official_disclosure"] == True]
                    pat = DISCLOSURE_KEYWORD_GROUPS.get(kw_grp, "")
                    if pat:
                        sub_d = sub_d[sub_d["title"].astype(str).str.lower().str.contains(pat, regex=True, na=False)]
                    if free_kw.strip():
                        sub_d = sub_d[sub_d["title"].astype(str).str.lower().str.contains(free_kw.strip().lower(), regex=False, na=False)]
                    sub_d = sub_d.sort_values("dt", ascending=False).head(150)

                if sub_d.empty:
                    st.info("Không có công bố thông tin khớp bộ lọc trong khung thời gian này.")
                else:
                    st.caption(f"Tìm thấy **{len(sub_d)}** văn bản.")
                    disp_d = pd.DataFrame(
                        {
                            "Ngày": sub_d["full_date"].apply(_fmt_date_vi),
                            "Phân loại": sub_d["category_name"].astype(str).str.slice(0, 28),
                            "Tiêu đề": sub_d["title"].astype(str).str.slice(0, 96),
                            "PDF đính kèm": sub_d["attachment_pdf_url"].replace("", pd.NA).fillna(sub_d["source_url"]),
                        }
                    )
                    st.dataframe(
                        disp_d,
                        use_container_width=True,
                        height=260,
                        hide_index=True,
                        column_config={"PDF đính kèm": st.column_config.LinkColumn("Mở PDF", display_text="📄 Mở")},
                    )

        _render_disclosures_frag()

        # Full-width Governance Expander inside @st.fragment for instant radio switching
        with st.expander(f"🏢 Cổ đông lớn, Công ty con & Ban lãnh đạo của {ticker}", expanded=False):
            @st.fragment
            def _render_gov_frag() -> None:
                sh = load_shareholders()
                sb = load_subsidiaries()
                of = load_officers()
                sh_tk = sh[sh["ticker"] == ticker].sort_values("ownership_pct", ascending=False).head(12) if not sh.empty else pd.DataFrame()
                sb_tk = sb[sb["ticker"] == ticker].sort_values("ownership_pct", ascending=False) if not sb.empty else pd.DataFrame()
                of_tk = of[of["ticker"] == ticker].sort_values("ownership_pct", ascending=False).head(15).copy() if not of.empty else pd.DataFrame()

                gov_view = st.radio(
                    "Chọn bảng quản trị",
                    options=[
                        f"👥 Top Cổ đông lớn ({len(sh_tk)})",
                        f"🏢 Công ty con / Liên kết ({len(sb_tk)})",
                        f"👔 Ban lãnh đạo ({len(of_tk)})",
                    ],
                    horizontal=True,
                    label_visibility="collapsed",
                    key="p4_gov_radio",
                )

                if gov_view.startswith("👥"):
                    if not sh_tk.empty:
                        upd_s = sh_tk["update_date"].dropna().astype(str).max() if "update_date" in sh_tk.columns else "—"
                        st.caption(f"Ngày cập nhật gần nhất: {_fmt_date_vi(upd_s)}")
                        sh_disp = pd.DataFrame(
                            {
                                "Cổ đông lớn": sh_tk["shareholder_name"].astype(str),
                                "Tỷ lệ (%)": sh_tk["ownership_pct"].round(2),
                                "Cập nhật": sh_tk["update_date"].apply(_fmt_date_vi) if "update_date" in sh_tk.columns else "—",
                            }
                        )
                        st.dataframe(
                            sh_disp,
                            use_container_width=True,
                            height=min(340, 38 * (len(sh_disp) + 1) + 4),
                            hide_index=True,
                            column_config={
                                "Cổ đông lớn": st.column_config.TextColumn("Cổ đông lớn", width="large"),
                                "Tỷ lệ (%)": st.column_config.ProgressColumn("Tỷ lệ (%)", format="%.2f%%", min_value=0, max_value=80),
                                "Cập nhật": st.column_config.TextColumn("Cập nhật", width="small"),
                            },
                        )
                    else:
                        st.caption("Không có dữ liệu cổ đông.")
                elif gov_view.startswith("🏢"):
                    if not sb_tk.empty:
                        sb_disp = pd.DataFrame(
                            {
                                "Tên công ty con / liên kết": sb_tk["subsidiary_name"].astype(str),
                                "Sở hữu (%)": sb_tk["ownership_pct"].round(2),
                            }
                        )
                        st.dataframe(
                            sb_disp,
                            use_container_width=True,
                            height=min(340, 38 * (len(sb_disp) + 1) + 4),
                            hide_index=True,
                            column_config={
                                "Tên công ty con / liên kết": st.column_config.TextColumn("Tên công ty con / liên kết", width="large"),
                                "Sở hữu (%)": st.column_config.ProgressColumn("Sở hữu (%)", format="%.1f%%", min_value=0, max_value=100),
                            },
                        )
                    else:
                        st.caption("Chưa có dữ liệu công ty con.")
                else:
                    if not of_tk.empty:
                        of_disp = pd.DataFrame(
                            {
                                "Họ và tên": of_tk["officer_name"].astype(str),
                                "Chức vụ": of_tk["position_title"].astype(str),
                                "Sở hữu (%)": of_tk["ownership_pct"].round(3),
                            }
                        )
                        st.dataframe(
                            of_disp,
                            use_container_width=True,
                            height=min(360, 38 * (len(of_disp) + 1) + 4),
                            hide_index=True,
                            column_config={
                                "Họ và tên": st.column_config.TextColumn("Họ và tên", width="medium"),
                                "Chức vụ": st.column_config.TextColumn("Chức vụ", width="large"),
                                "Sở hữu (%)": st.column_config.NumberColumn("Sở hữu (%)", format="%.2f%%", width="small"),
                            },
                        )
                    else:
                        st.caption("Không có dữ liệu ban lãnh đạo.")

            _render_gov_frag()
