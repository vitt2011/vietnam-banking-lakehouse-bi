"""Page 3 — Sàng lọc & So sánh Ngân hàng (Compact Screener + 3 Clean Comparison Sub-tabs)."""

from __future__ import annotations

import json
from typing import Any, List

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from apps.dashboard.components.chart_card import render_chart_card
from apps.dashboard.components.header_nav import navigate_to
from apps.dashboard.components.theme import (
    P3_PALETTE,
    TEXT_MUTED,
    TEXT_SECONDARY,
    apply_plotly_layout,
    compute_smart_scatter_positions,
)
from apps.dashboard.services.bi_rules import (
    MISSING_QUARTER_2021Q2,
    PB_VALUATION_DATE_STR,
    TIER_LABELS,
    TIER_ORDER,
    format_pdf_na,
    format_pdf_status_badge,
    get_pdf_valid_mask,
    map_tier_label,
    resolve_local_pdf_path,
)
from apps.dashboard.services.query_service import (
    get_active_data_mode,
    get_available_quarters,
    get_quarter_panel,
    get_rebased_price_comparison,
    load_pdf_financial_notes,
    load_periodic_market_summary,
    load_ratios_quarterly,
)


def _extract_pdf_page_num(cit_json: Any) -> str:
    if not isinstance(cit_json, str) or not cit_json.strip():
        return "—"
    try:
        c = json.loads(cit_json)
        p_lq = (c.get("loan_quality_tt11") or {}).get("page")
        return f"Tr. {p_lq}" if p_lq else "—"
    except Exception:
        return "—"


def render_page3_screener_compare() -> None:
    """Render Page 3 — Compact Screener + 3 Organized Peer Comparison Tabs."""
    mode = get_active_data_mode()
    quarters = get_available_quarters(mode)
    default_q = "2026Q3" if "2026Q3" in quarters else quarters[0]

    # ------------------------------------------------------------------
    # STEP 1 — COMPACT SCREENER BAR (ADVANCED SLIDERS COLLAPSED)
    # ------------------------------------------------------------------
    with st.container(border=True):
        r1c1, r1c2 = st.columns([0.24, 0.76], vertical_alignment="bottom")
        with r1c1:
            sel_q = st.selectbox(
                "Kỳ BCTC",
                options=quarters,
                index=quarters.index(st.session_state.get("global_quarter", default_q))
                if st.session_state.get("global_quarter", default_q) in quarters
                else 0,
                key="p3_quarter",
            )
            st.session_state["global_quarter"] = sel_q
        with r1c2:
            preset = st.radio(
                "Bộ lọc tiêu chí",
                options=[
                    "Tất cả (27 NH)",
                    "An toàn tín dụng",
                    "Sinh lời cao · P/B dưới trung vị",
                    "Lợi thế vốn CASA",
                ],
                horizontal=True,
                key="p3_preset",
            )

        tier_opts = [TIER_LABELS[t] for t in TIER_ORDER]
        sel_tiers_lbl = st.multiselect(
            "Nhóm ngân hàng",
            options=tier_opts,
            default=tier_opts,
            key="p3_tiers",
        )
        rev_tier = {v: k for k, v in TIER_LABELS.items()}
        sel_tier_codes = [rev_tier[lbl] for lbl in sel_tiers_lbl if lbl in rev_tier]

        with st.expander("🎛️ Bộ lọc nâng cao (P/B · ROE · Nợ xấu NPL · Thanh khoản)", expanded=False):
            s1, s2, s3, s4 = st.columns(4)
            with s1:
                max_pb = st.slider("P/B tối đa (x)", 0.5, 4.0, 4.0, 0.1, key="p3_max_pb")
            with s2:
                min_roe = st.slider("ROE tối thiểu (%)", -5.0, 25.0, -5.0, 0.5, key="p3_min_roe")
            with s3:
                max_npl = st.slider("Nợ xấu NPL tối đa (%)", 1.0, 10.0, 10.0, 0.2, key="p3_max_npl")
            with s4:
                min_adtv = st.slider("Thanh khoản TB 20 phiên tối thiểu (tỷ)", 0.0, 300.0, 0.0, 10.0, key="p3_min_adtv")

    panel = get_quarter_panel(sel_q, mode)
    if panel.empty:
        st.warning("Chưa có dữ liệu cho kỳ đã chọn.")
        return

    med_roe = float(panel["roe_pct"].median())
    med_pb = float(panel["pb_ratio"].median())
    med_casa = float(panel["casa_pct"].median())

    filt = panel.copy()
    if sel_tier_codes:
        filt = filt[filt["tier_group"].isin(sel_tier_codes)]
    filt = filt[
        (filt["pb_ratio"].fillna(99) <= max_pb)
        & (filt["roe_pct"].fillna(-99) >= min_roe)
        & (filt["npl_pct"].fillna(0) <= max_npl)
        & (filt["adtv_20d_bn"].fillna(0) >= min_adtv)
    ]

    if preset == "An toàn tín dụng":
        filt = filt[(filt["npl_pct"] <= 2.0) & (filt["llr_pct"] >= 80.0)]
        preset_rule_txt = "📌 **Điều kiện lọc (An toàn tín dụng):** Nợ xấu (NPL) ≤ 2,0% **và** Tỷ lệ bao phủ nợ xấu (LLR) ≥ 80%."
    elif preset == "Sinh lời cao · P/B dưới trung vị":
        filt = filt[(filt["roe_pct"] >= med_roe) & (filt["pb_ratio"] <= med_pb)]
        preset_rule_txt = f"📌 **Điều kiện lọc (Sinh lời cao · P/B dưới trung vị):** ROE ≥ {med_roe:.1f}% (trung vị 27 NH) **và** P/B ≤ {med_pb:.2f}x (trung vị 27 NH)."
    elif preset == "Lợi thế vốn CASA":
        filt = filt[filt["casa_pct"] >= med_casa]
        preset_rule_txt = f"📌 **Điều kiện lọc (Lợi thế vốn CASA):** Tỷ lệ tiền gửi không kỳ hạn (CASA) ≥ {med_casa:.1f}% (trung vị 27 NH)."
    else:
        preset_rule_txt = "📌 **Phạm vi hiển thị:** Toàn bộ các ngân hàng đáp ứng bộ lọc nhóm và bộ lọc nâng cao (nếu áp dụng)."

    st.caption(preset_rule_txt)

    filt = filt.sort_values("roe_pct", ascending=False).reset_index(drop=True)

    # Compact 12-column on-screen table (fits laptop cleanly) + full CSV export
    pdf_badges = [
        format_pdf_status_badge(s, p)
        for s, p in zip(filt.get("effective_dq_status", [None] * len(filt)), filt.get("effective_period", [None] * len(filt)))
    ]
    screen_df = pd.DataFrame(
        {
            "Mã": filt["ticker"],
            "Nhóm": filt["tier_group"].apply(map_tier_label),
            "P/B": filt["pb_ratio"].round(2),
            "ROE%": filt["roe_pct"].round(1),
            "NIM%": filt["nim_pct"].round(2),
            "CIR%": filt["cir_pct"].round(1),
            "CASA%": filt["casa_pct"].round(1),
            "PPOP YoY%": filt["ppop_yoy_pct"].round(1),
            "NPL%": filt["npl_pct"].round(2),
            "LLR%": filt["llr_pct"].round(0),
            "GTGD 20P (tỷ)": filt["adtv_20d_bn"].round(1),
            "PDF Q3": pdf_badges,
        }
    )
    csv_full_df = screen_df.copy()
    csv_full_df.insert(7, "Tăng trưởng TD (%)", filt["loan_growth_yoy_pct"].round(1))
    csv_full_df.insert(12, "Lợi suất 3M (%)", filt["ret_3m_pct"].round(2))

    with st.container(border=True):
        th1, th2 = st.columns([0.80, 0.20], vertical_alignment="center")
        with th1:
            st.markdown(f"**📋 Bước 1 · Bảng Sàng lọc Ngân hàng — Kỳ {sel_q} ({len(filt)}/{len(panel)} NH đạt điều kiện)**")
            st.caption(f"Mốc giá P/B 2026Q3: **{PB_VALUATION_DATE_STR}** · Thanh khoản chốt **11/12/2026**. Chọn 2–4 mã ở dòng dưới để so sánh chi tiết.")
        with th2:
            st.download_button(
                "⬇️ Xuất CSV đầy đủ",
                data=csv_full_df.to_csv(index=False).encode("utf-8-sig"),
                file_name=f"sang_loc_ngan_hang_{sel_q}.csv",
                mime="text/csv",
                use_container_width=True,
                key="p3_export_csv",
            )

        st.dataframe(
            screen_df,
            use_container_width=True,
            height=320,
            hide_index=True,
            column_config={
                "Mã": st.column_config.TextColumn("Mã", width="small"),
                "P/B": st.column_config.NumberColumn("P/B", format="%.2fx"),
                "ROE%": st.column_config.ProgressColumn("ROE (%)", format="%.1f%%", min_value=0, max_value=28),
                "NIM%": st.column_config.NumberColumn("NIM (%)", format="%.2f%%"),
                "CIR%": st.column_config.NumberColumn("CIR (%)", format="%.1f%%"),
                "CASA%": st.column_config.ProgressColumn("CASA (%)", format="%.1f%%", min_value=0, max_value=45),
                "PPOP YoY%": st.column_config.NumberColumn("Tăng LN trước DP", format="%+.1f%%", help="Tăng trưởng lợi nhuận thuần trước dự phòng so với cùng kỳ năm trước (YoY)"),
                "NPL%": st.column_config.NumberColumn("NPL (%)", format="%.2f%%"),
                "LLR%": st.column_config.ProgressColumn("LLR (%)", format="%.0f%%", min_value=0, max_value=260),
                "GTGD 20P (tỷ)": st.column_config.NumberColumn("Thanh khoản 20P", format="%.1f tỷ", help="Giá trị giao dịch bình quân 20 phiên gần nhất"),
                "PDF Q3": st.column_config.TextColumn("Đối soát PDF Q3"),
            },
        )

        # Peer selector (2–4 banks) + quick drill-down to Page 4
        all_tks = sorted(panel["ticker"].astype(str).tolist())
        cur_cmp = [t for t in st.session_state.get("compare_tickers", ["VCB", "TCB", "MBB"]) if t in all_tks]
        if len(cur_cmp) < 2:
            cur_cmp = [t for t in ["VCB", "TCB", "MBB"] if t in all_tks][:3]

        selected_peers = st.multiselect(
            "⚖️ Bước 2 · Chọn 2–4 ngân hàng muốn so sánh trực tiếp ở 3 Tab bên dưới",
            options=all_tks,
            default=cur_cmp,
            max_selections=4,
            key="p3_compare_pick",
        )
        if len(selected_peers) >= 2:
            st.session_state["compare_tickers"] = selected_peers

    if len(selected_peers) < 2:
        st.info("Chọn từ **2 đến 4 ngân hàng** để hiển thị phần so sánh.")
        return

    peers_df = panel[panel["ticker"].isin(selected_peers)].copy()
    peers_df["_ord"] = peers_df["ticker"].apply(lambda t: selected_peers.index(t))
    peers_df = peers_df.sort_values("_ord").reset_index(drop=True)

    # ------------------------------------------------------------------
    # STEP 2 — 3 CLEAN COMPARISON SUB-TABS (2 FOCUSED VISUALS PER SCREEN)
    # ------------------------------------------------------------------
    tab_eff, tab_risk, tab_hist = st.tabs(
        [
            "⚡ Tab 3A · Hiệu quả & Vị thế 27 NH",
            "🛡️ Tab 3B · Rủi ro & Nợ xấu (BCTC + PDF)",
            "📈 Tab 3C · Diễn biến Lịch sử & Giá cổ phiếu",
        ]
    )

    # ==================================================================
    # TAB 3A — PROFITABILITY ENGINE (YIELD vs COF) & 27-BANK POSITION
    # ==================================================================
    with tab_eff:
        b1_left, b1_right = st.columns([0.46, 0.54], gap="medium")

        with b1_left:
            def _draw_yield_cof() -> None:
                fig = go.Figure()
                fig.add_trace(
                    go.Bar(
                        name="Lãi đầu ra (Yield, %)",
                        x=peers_df["ticker"],
                        y=peers_df["yield_pct"],
                        marker_color="#1E3A5F",
                        text=[f"{v:.2f}%" if pd.notna(v) else "—" for v in peers_df["yield_pct"]],
                        textposition="inside",
                        insidetextanchor="middle",
                        textfont=dict(size=11, color="#FFFFFF"),
                    )
                )
                fig.add_trace(
                    go.Bar(
                        name="Chi phí vốn (CoF, %)",
                        x=peers_df["ticker"],
                        y=peers_df["cof_pct"],
                        marker_color="#D97706",
                        text=[f"{v:.2f}%" if pd.notna(v) else "—" for v in peers_df["cof_pct"]],
                        textposition="inside",
                        insidetextanchor="middle",
                        textfont=dict(size=11, color="#FFFFFF"),
                    )
                )
                fig.add_trace(
                    go.Scatter(
                        name="Biên lãi NIM (%)",
                        x=peers_df["ticker"],
                        y=peers_df["nim_pct"],
                        mode="markers",
                        marker=dict(size=13, color="#0F766E", symbol="diamond", line=dict(width=1.8, color="#FFFFFF")),
                        hovertemplate="<b>%{x}</b><br>Biên lãi NIM: %{y:.2f}%<extra></extra>",
                    )
                )
                max_y = float(np.nanmax(peers_df[["yield_pct", "cof_pct", "nim_pct"]].values)) if not peers_df.empty else 10.0
                for tk_v, nim_v in zip(peers_df["ticker"], peers_df["nim_pct"]):
                    if pd.notna(nim_v):
                        fig.add_annotation(
                            x=tk_v,
                            y=float(nim_v) + max_y * 0.055,
                            text=f"<b>NIM {float(nim_v):.2f}%</b>",
                            showarrow=False,
                            yanchor="bottom",
                            font=dict(size=10.5, color="#0F766E"),
                            bgcolor="rgba(255, 255, 255, 0.94)",
                            bordercolor="#0F766E",
                            borderwidth=1,
                            borderpad=3,
                        )
                apply_plotly_layout(fig, height=395, margin=dict(l=46, r=16, t=44, b=36))
                fig.update_layout(barmode="group")
                fig.update_yaxes(title_text="%", range=[0, max_y * 1.20])
                st.plotly_chart(fig, use_container_width=True, key="p3_yield_cof")

            render_chart_card(
                title="Cơ cấu Biên lãi: Lãi đầu ra (Yield) vs Chi phí vốn (CoF)",
                subtitle="Phân biệt ngân hàng đạt biên lãi cao nhờ huy động vốn rẻ với ngân hàng cho vay lãi suất cao",
                render_body_fn=_draw_yield_cof,
                metric_keys=["YIELD_ON_ASSETS", "COST_OF_FUNDS", "NIM", "CASA", "CIR"],
                help_parts={
                    "why": "Hai ngân hàng có thể cùng đạt biên lãi (NIM) 4%, nhưng bản chất rủi ro khác hẳn nhau: một bên nhờ vốn đầu vào rất rẻ (nhiều tiền gửi không kỳ hạn), bên kia lại phải cho vay khách hàng rủi ro hơn để lấy lãi cao.",
                    "how_to_read": (
                        "- **Cột xanh đậm (Yield):** Lãi suất bình quân ngân hàng thu về khi cho vay/đầu tư.\n"
                        "- **Cột cam (CoF):** Chi phí lãi ngân hàng phải trả khi huy động tiền gửi — cột này càng thấp càng có lợi thế vốn rẻ.\n"
                        "- **Hình thoi xanh ngọc (NIM):** Khoảng chênh giữa hai cột trên; ngân hàng có CoF thấp kết hợp NIM cao thường duy trì biên lợi nhuận ổn định hơn."
                    ),
                },
                key_prefix="p3_b1a",
            )

        with b1_right:
            def _draw_percentile_strip() -> None:
                metric_defs = [
                    ("roe_pct", "ROE — Sinh lời vốn chủ (%)", True, False),
                    ("nim_pct", "NIM — Biên lãi ròng (%)", True, False),
                    ("cir_pct", "CIR — Chi phí vận hành (thấp tốt)", False, False),
                    ("loan_growth_yoy_pct", "Tăng trưởng tín dụng YoY (%)", True, True),
                    ("npl_pct", "NPL — Tỷ lệ nợ xấu (thấp tốt)", False, False),
                    ("llr_pct", "LLR — Bao phủ nợ xấu (%)", True, False),
                    ("equity_to_assets_pct", "Vốn chủ / Tổng tài sản (%)", True, True),
                    ("casa_pct", "CASA — Tỷ lệ vốn rẻ (%)", True, False),
                    ("ldr_pct", "Cho vay / Tiền gửi (%)", True, True),
                ]
                fig = go.Figure()
                y_labels = [m[1] for m in metric_defs]

                for y_lbl in y_labels:
                    fig.add_trace(
                        go.Scatter(
                            x=[0, 100],
                            y=[y_lbl, y_lbl],
                            mode="lines",
                            line=dict(color="#E2E8F0", width=6),
                            hoverinfo="none",
                            showlegend=False,
                        )
                    )
                fig.add_vline(x=50, line_dash="dash", line_color="#94A3B8", line_width=1.2)

                for idx_tk, tk in enumerate(selected_peers):
                    sub_r = peers_df[peers_df["ticker"] == tk]
                    if sub_r.empty:
                        continue
                    row_t = sub_r.iloc[0]
                    xs, ys, hover_txts = [], [], []
                    for col, lbl, higher_good, is_neutral in metric_defs:
                        s_all = pd.to_numeric(panel[col], errors="coerce").dropna()
                        val = row_t.get(col)
                        if pd.isna(val) or len(s_all) < 3:
                            continue
                        v = float(val)
                        if is_neutral:
                            pct = float((s_all <= v).mean() * 100.0)
                            rank_k = int((s_all > v).sum() + 1)
                            rank_note = f"Cao thứ {rank_k}/{len(s_all)} ngành"
                        else:
                            pct = float((s_all <= v).mean() * 100.0) if higher_good else float((s_all >= v).mean() * 100.0)
                            rank_k = int((s_all > v).sum() + 1) if higher_good else int((s_all < v).sum() + 1)
                            rank_note = f"Hạng {rank_k}/{len(s_all)} ngành"
                        xs.append(round(pct, 1))
                        ys.append(lbl)
                        hover_txts.append(f"<b>{tk}</b> · {lbl}<br>Giá trị: <b>{v:.2f}%</b><br>Vị thế 27 NH: {pct:.0f}/100 ({rank_note})")

                    fig.add_trace(
                        go.Scatter(
                            x=xs,
                            y=ys,
                            mode="markers",
                            name=tk,
                            marker=dict(size=12, color=P3_PALETTE[idx_tk % len(P3_PALETTE)], line=dict(width=1.5, color="#FFFFFF")),
                            text=hover_txts,
                            hovertemplate="%{text}<extra></extra>",
                        )
                    )

                apply_plotly_layout(fig, height=390, margin=dict(l=190, r=16, t=28, b=36))
                fig.update_xaxes(title_text="Vị thế trong 27 NH (0 → 100 · vạch đứt = trung vị)", range=[-4, 104])
                fig.update_yaxes(autorange="reversed")
                st.plotly_chart(fig, use_container_width=True, key="p3_pct_strip")

                car_notes = []
                for r in peers_df.itertuples(index=False):
                    c_val = getattr(r, "car_pct", np.nan)
                    cf = bool(getattr(r, "car_is_carried_forward_bronze", True))
                    if pd.notna(c_val):
                        tag = "Q3/2026 PDF" if not cf else "kỳ bán niên"
                        car_notes.append(f"**{r.ticker}:** {c_val:.2f}% ({tag})")
                    else:
                        car_notes.append(f"**{r.ticker}:** N/A")
                st.caption("📌 **Tham chiếu tỷ lệ an toàn vốn CAR:** " + " · ".join(car_notes))

            render_chart_card(
                title=f"Dải Vị thế 9 Chỉ tiêu Lõi so với 27 Ngân hàng ({sel_q})",
                subtitle="Quy đổi cùng thước đo phân vị để so sánh trực tiếp điểm mạnh – điểm cần lưu ý giữa các ngân hàng",
                render_body_fn=_draw_percentile_strip,
                metric_keys=["ROE", "EQUITY_TO_ASSETS", "CAR", "LDR_SIMPLE"],
                help_parts={
                    "why": "Do các chỉ tiêu có đơn vị khác nhau (%, lần), biểu đồ quy đổi sang vị thế phân vị từ 0 đến 100 trong 27 ngân hàng để so sánh đồng nhất.",
                    "how_to_read": (
                        "- **Vạch đứt ở giữa (mức 50):** Trung vị của 27 ngân hàng.\n"
                        "- **Càng lệch về bên phải (gần 100):** Càng dẫn đầu ngành ở chỉ tiêu đó (với Nợ xấu NPL và Chi phí CIR, thấp hơn nằm bên phải).\n"
                        "- **Rê chuột vào chấm màu** để xem giá trị thực tế và thứ hạng trong 27 ngân hàng."
                    ),
                    "caveat": "Các chỉ tiêu đặc thù chiến lược (Tăng trưởng tín dụng, VCSH/TTS, Cho vay/Tiền gửi) thể hiện quy mô hoặc khẩu vị tăng trưởng tương đối so với ngành.",
                },
                key_prefix="p3_b1b",
            )

    # ==================================================================
    # TAB 3B — ASSET QUALITY & HIDDEN CREDIT RISK (BCTC + PDF 2026Q3)
    # ==================================================================
    with tab_risk:
        @st.fragment
        def _render_tab_risk_frag() -> None:
            pdf_all = load_pdf_financial_notes(mode)
            ratios_all = load_ratios_quarterly(mode)
            panel_26q3 = get_quarter_panel("2026Q3", mode)

            c_chk, c_info = st.columns([1.2, 1.8], vertical_alignment="center")
            with c_chk:
                verified_only = st.checkbox(
                    "Chỉ tính trung vị PDF Q3 trên 21 NH đối khớp hoàn toàn",
                    value=False,
                    key="p3_pdf_ver_only",
                )
            with c_info:
                if sel_q != "2026Q3":
                    st.caption("⚠️ Dữ liệu thuyết minh PDF hiện chỉ có ở **kỳ 2026Q3** nên phần Nợ nhóm 2 / Lãi dự thu / Trái phiếu DN / BĐS cố định theo Q3/2026.")
                elif verified_only:
                    st.caption("📌 Đang tính trung vị khắt khe trên **21 NH đối khớp hoàn toàn** (loại thêm 4 NH có ghi chú đối soát: ACB, MBB, VAB, VPB).")
                else:
                    st.caption("📌 Đang tính trung vị trên **25 NH Q3/2026** (đã tự động loại OCB [báo cáo 6T] và TCB [NH mẹ]). Tích ô bên trái nếu muốn lọc còn **21 NH**.")

            def _draw_risk_core() -> None:
                peers_26 = panel_26q3[panel_26q3["ticker"].isin(selected_peers)].copy() if not panel_26q3.empty else peers_df.copy()
                if not peers_26.empty:
                    st.markdown("**1. Bảng đối chiếu Rủi ro Tín dụng của nhóm đang chọn (2026Q3):**")
                    peer_risk_tbl = pd.DataFrame(
                        {
                            "Mã": peers_26["ticker"],
                            "NPL BCTC (%)": peers_26["npl_pct"].round(2),
                            "Nợ Nhóm 2 (%)": peers_26["effective_group_2_ratio_pct"].round(2),
                            "Bao phủ LLR (%)": peers_26["llr_pct"].round(1),
                            "Dự phòng / PPOP (%)": peers_26["prov_to_ppop_pct"].round(1),
                            "Lãi dự thu / TTS (%)": peers_26["effective_accrued_interest_to_assets_pct"].round(2),
                            "TPDN / Dư nợ": [
                                format_pdf_na(v, "%", sp)
                                for v, sp in zip(peers_26["effective_corp_bond_to_loans_pct"], peers_26["corp_bond_source_period"])
                            ],
                            "Cho vay BĐS": [
                                format_pdf_na(v, "%", sp)
                                for v, sp in zip(peers_26["effective_re_lending_ratio_pct"], peers_26["re_lending_source_period"])
                            ],
                            "Nguồn TM": [
                                format_pdf_status_badge(s, p)
                                for s, p in zip(peers_26["effective_dq_status"], peers_26["effective_period"])
                            ],
                        }
                    )
                    st.dataframe(
                        peer_risk_tbl,
                        use_container_width=True,
                        hide_index=True,
                        column_config={
                            "Mã": st.column_config.TextColumn("Mã", width="small"),
                            "NPL BCTC (%)": st.column_config.NumberColumn("NPL", format="%.2f%%", width="small"),
                            "Nợ Nhóm 2 (%)": st.column_config.NumberColumn("Nợ N2", format="%.2f%%", width="small"),
                            "Bao phủ LLR (%)": st.column_config.NumberColumn("LLR", format="%.0f%%", width="small"),
                            "Dự phòng / PPOP (%)": st.column_config.NumberColumn("DP/PPOP", format="%.1f%%", width="small"),
                            "Lãi dự thu / TTS (%)": st.column_config.NumberColumn("Lãi DT", format="%.2f%%", width="small"),
                            "TPDN / Dư nợ": st.column_config.TextColumn("TPDN", width="small"),
                            "Cho vay BĐS": st.column_config.TextColumn("Cho vay BĐS", width="small"),
                            "Nguồn TM": st.column_config.TextColumn("Nguồn PDF", width="medium"),
                        },
                    )

                if not pdf_all.empty:
                    st.markdown("**2. Bản đồ Nợ xấu hiện tại (NPL) vs Cảnh báo sớm (Nợ nhóm 2) toàn ngành:**")
                    valid_m = get_pdf_valid_mask(pdf_all, verified_only=verified_only)
                    med_npl_pdf = float(pdf_all.loc[valid_m, "effective_npl_pdf_ratio_pct"].median())
                    med_g2_pdf = float(pdf_all.loc[valid_m, "effective_group_2_ratio_pct"].median())

                    fig_r = go.Figure()
                    pdf_plot = pdf_all.dropna(subset=["effective_npl_pdf_ratio_pct", "effective_group_2_ratio_pct"]).reset_index(drop=True)
                    prio_idx = [i for i, tk in enumerate(pdf_plot["ticker"]) if tk in selected_peers]
                    pdf_plot["_tpos"] = compute_smart_scatter_positions(
                        pdf_plot["effective_npl_pdf_ratio_pct"].tolist(),
                        pdf_plot["effective_group_2_ratio_pct"].tolist(),
                        priority_indices=prio_idx,
                    )
                    others = pdf_plot[~pdf_plot["ticker"].isin(selected_peers)]
                    fig_r.add_trace(
                        go.Scatter(
                            x=others["effective_npl_pdf_ratio_pct"],
                            y=others["effective_group_2_ratio_pct"],
                            mode="markers+text",
                            name="Ngân hàng khác (Q3/2026)",
                            text=[
                                f"{r.ticker}" + (" [6T]" if r.ticker == "OCB" else (" [Mẹ]" if r.ticker == "TCB" else ""))
                                for r in others.itertuples(index=False)
                            ],
                            textposition=others["_tpos"].tolist(),
                            textfont=dict(size=10, color=TEXT_MUTED),
                            marker=dict(size=9, color="#94A3B8", opacity=0.72),
                            hovertemplate="<b>%{text}</b><br>Nợ xấu NPL: %{x:.2f}%<br>Nợ nhóm 2: %{y:.2f}%<extra></extra>",
                        )
                    )
                    hi = pdf_plot[pdf_plot["ticker"].isin(selected_peers)]
                    fig_r.add_trace(
                        go.Scatter(
                            x=hi["effective_npl_pdf_ratio_pct"],
                            y=hi["effective_group_2_ratio_pct"],
                            mode="markers+text",
                            name="Nhóm đang so sánh",
                            text=hi["ticker"],
                            textposition=hi["_tpos"].tolist(),
                            textfont=dict(size=11, color="#0F172A"),
                            marker=dict(size=15, color="#DC2626", line=dict(width=2, color="#FFFFFF")),
                            hovertemplate="<b>%{text}</b><br>Nợ xấu NPL: %{x:.2f}%<br>Nợ nhóm 2: %{y:.2f}%<extra></extra>",
                        )
                    )
                    fig_r.add_vline(x=med_npl_pdf, line_dash="dash", line_color="#64748B", annotation_text=f"TV NPL {med_npl_pdf:.2f}% (n={int(valid_m.sum())})", annotation_position="top right", annotation_font_size=11)
                    fig_r.add_hline(y=med_g2_pdf, line_dash="dash", line_color="#64748B", annotation_text=f"TV N2 {med_g2_pdf:.2f}%", annotation_position="bottom right", annotation_font_size=11)
                    y_min_s = float(pdf_plot["effective_group_2_ratio_pct"].min())
                    y_max_s = float(pdf_plot["effective_group_2_ratio_pct"].max())
                    apply_plotly_layout(fig_r, height=385, margin=dict(l=48, r=18, t=44, b=52))
                    fig_r.update_xaxes(title_text="Nợ xấu NPL theo Thuyết minh Thông tư 31/2024 (%)")
                    fig_r.update_yaxes(title_text="Nợ nhóm 2 — Cảnh báo sớm (%)", range=[max(-0.45, y_min_s - 0.55), y_max_s + 0.55])
                    st.plotly_chart(fig_r, use_container_width=True, key="p3_npl_g2_scatter")

            render_chart_card(
                title="So sánh Chất lượng Tín dụng & Rủi ro Tiềm ẩn (BCTC + Thuyết minh Q3/2026)",
                subtitle="Đặt nợ xấu đã ghi nhận (NPL) cạnh nợ chớm quá hạn (Nhóm 2) để theo dõi áp lực trích lập các quý tới",
                render_body_fn=_draw_risk_core,
                metric_keys=["NPL", "GROUP2_RATIO", "LLR", "PROVISION_TO_PPOP", "ACCRUED_INTEREST_RATIO", "CORP_BOND_RATIO", "RE_LENDING_RATIO"],
                help_parts={
                    "why": "Tỷ lệ nợ xấu (NPL) trên báo cáo thường có độ trễ — một ngân hàng có thể đang báo NPL thấp nhưng Nợ nhóm 2 (quá hạn 10–90 ngày) hoặc Lãi dự thu lại ở mức cao, báo hiệu áp lực trích lập trong các quý tới.",
                    "how_to_read": (
                        "- **Góc Dưới–Trái của bản đồ:** Vừa ít nợ xấu vừa ít nợ nhóm 2 — vùng kiểm soát rủi ro tốt.\n"
                        "- **Góc Trên–Trái:** Nợ xấu hiện tại chưa cao nhưng Nợ nhóm 2 đã tăng cao — cần theo dõi khả năng chuyển nhóm nợ.\n"
                        "- **Góc Trên–Phải:** Cả nợ xấu lẫn nợ nhóm 2 đều cao hơn trung vị ngành."
                    ),
                    "caveat": "Ký hiệu N/A (Không TM) cho biết khoản mục không được thuyết minh chi tiết trong kỳ báo cáo.",
                },
                key_prefix="p3_b2",
            )

            with st.expander("🔥 Xem thêm: Bảng nhiệt Nợ xấu NPL toàn ngành 27 NH × 8 quý gần nhất", expanded=False):
                if not ratios_all.empty:
                    r8 = ratios_all.copy()
                    r8["period"] = r8["fiscal_year"].astype(str) + "Q" + r8["fiscal_quarter"].astype(str)
                    last8 = sorted(r8["period"].unique())[-8:]
                    r8 = r8[r8["period"].isin(last8)]
                    piv_npl = r8.pivot_table(index="ticker", columns="period", values="npl_ratio", aggfunc="last") * 100.0
                    piv_npl = piv_npl.reindex(columns=last8).sort_values(last8[-1], ascending=True)
                    fig_hm = go.Figure(
                        go.Heatmap(
                            z=piv_npl.values,
                            x=last8,
                            y=piv_npl.index.tolist(),
                            colorscale=[[0.0, "#ECFDF5"], [0.35, "#FEF3C7"], [0.65, "#FCA5A5"], [1.0, "#B91C1C"]],
                            zmin=0.5,
                            zmax=5.0,
                            colorbar=dict(title="NPL%", thickness=12),
                            hovertemplate="NH: %{y}<br>Kỳ: %{x}<br>NPL: %{z:.2f}%<extra></extra>",
                        )
                    )
                    apply_plotly_layout(fig_hm, height=430, margin=dict(l=48, r=10, t=20, b=36), show_legend=False)
                    fig_hm.update_yaxes(tickfont=dict(size=9))
                    st.plotly_chart(fig_hm, use_container_width=True, key="p3_npl_heatmap")

            with st.expander("📄 Xem thêm: Bảng tra cứu đầy đủ 27 Thuyết minh PDF (Q3/2026) kèm số trang & file gốc", expanded=False):
                if not pdf_all.empty:
                    tr_df = pd.DataFrame(
                        {
                            "Mã": pdf_all["ticker"],
                            "Trạng thái": [format_pdf_status_badge(s, p) for s, p in zip(pdf_all["effective_dq_status"], pdf_all["effective_period"])],
                            "Nợ N2 (%)": pdf_all["effective_group_2_ratio_pct"].round(2),
                            "NPL PDF (%)": pdf_all["effective_npl_pdf_ratio_pct"].round(2),
                            "Lệch DB (%)": pdf_all["loan_diff_pct"].round(2),
                            "Lãi dự thu (%)": pdf_all["effective_accrued_interest_to_assets_pct"].round(2),
                            "TPDN": [format_pdf_na(v, "%", sp) for v, sp in zip(pdf_all["effective_corp_bond_to_loans_pct"], pdf_all["corp_bond_source_period"])],
                            "BĐS": [format_pdf_na(v, "%", sp) for v, sp in zip(pdf_all["effective_re_lending_ratio_pct"], pdf_all["re_lending_source_period"])],
                            "Trang": [_extract_pdf_page_num(c) for c in pdf_all["citations_json"]],
                            "PDF gốc": pdf_all["source_pdf_url"],
                            "Offline": ["✓ Có sẵn" if resolve_local_pdf_path(t, "BCTC_Q3") else "—" for t in pdf_all["ticker"]],
                        }
                    )
                    st.dataframe(
                        tr_df,
                        use_container_width=True,
                        height=320,
                        hide_index=True,
                        column_config={"PDF gốc": st.column_config.LinkColumn("Mở PDF", display_text="📄 Mở")},
                    )

        _render_tab_risk_frag()

    # ==================================================================
    # TAB 3C — MULTI-QUARTER HISTORY & REBASED PRICE PERFORMANCE
    # ==================================================================
    with tab_hist:
        hc1, hc2 = st.columns([0.50, 0.50], gap="medium")

        with hc1:
            @st.fragment
            def _render_hist_frag() -> None:
                def _draw_history() -> None:
                    metric_map = {
                        "ROE — Sinh lời vốn chủ (%)": "roe_pct",
                        "NIM — Biên lãi ròng (%)": "nim_pct",
                        "CIR — Chi phí / Thu nhập (%)": "cost_to_income_ratio",
                        "CASA — Tỷ lệ vốn rẻ (%)": "casa_ratio",
                        "NPL — Tỷ lệ nợ xấu (%)": "npl_pct",
                        "LLR — Bao phủ nợ xấu (%)": "llr_pct",
                        "Định giá P/B (lần)": "pb_ratio",
                        "Tăng trưởng tín dụng YoY (%)": "loan_growth_yoy_pct",
                    }
                    pick_m_lbl = st.selectbox("Chọn chỉ tiêu so sánh xuyên suốt 8 năm", options=list(metric_map.keys()), key="p3_hist_metric")
                    m_col = metric_map[pick_m_lbl]

                    ratios_all = load_ratios_quarterly(mode)
                    if not ratios_all.empty:
                        df_h = ratios_all.sort_values(["fiscal_year", "fiscal_quarter"]).copy()
                        df_h["period"] = df_h["fiscal_year"].astype(str) + "Q" + df_h["fiscal_quarter"].astype(str)
                        df_h["roe_pct"] = df_h["roe"] * 100.0
                        df_h["nim_pct"] = df_h["net_interest_margin"] * 100.0
                        df_h["npl_pct"] = df_h["npl_ratio"] * 100.0
                        df_h["llr_pct"] = df_h["loan_loss_reserve_to_npls"] * 100.0
                        df_h["loan_growth_yoy_pct"] = df_h["loan_growth_yoy"] * 100.0
                        df_h["cost_to_income_ratio"] = df_h["cost_to_income_ratio"] * 100.0
                        df_h["casa_ratio"] = df_h["casa_ratio"] * 100.0

                        all_p = sorted(df_h["period"].unique())
                        med_s = df_h.groupby("period")[m_col].median().reindex(all_p)
                        med_s.loc[MISSING_QUARTER_2021Q2] = np.nan

                        fig_h = go.Figure()
                        fig_h.add_trace(
                            go.Scatter(
                                x=all_p,
                                y=med_s.values,
                                name="Trung vị 27 NH",
                                mode="lines",
                                line=dict(color="#94A3B8", width=2, dash="dash"),
                                connectgaps=False,
                            )
                        )
                        for idx_tk, tk in enumerate(selected_peers):
                            s_tk = df_h[df_h["ticker"] == tk].set_index("period")[m_col].reindex(all_p)
                            fig_h.add_trace(
                                go.Scatter(
                                    x=all_p,
                                    y=s_tk.values,
                                    name=tk,
                                    mode="lines+markers",
                                    line=dict(color=P3_PALETTE[idx_tk % len(P3_PALETTE)], width=2.4),
                                    marker=dict(size=4),
                                    connectgaps=False,
                                )
                            )
                        if MISSING_QUARTER_2021Q2 in all_p:
                            fig_h.add_vrect(x0="2021Q1", x1="2021Q3", fillcolor="#FEF3C7", opacity=0.4, line_width=0, annotation_text="2021Q2 thiếu 23/27", annotation_font_size=10)
                        apply_plotly_layout(fig_h, height=340, margin=dict(l=46, r=14, t=42, b=46))
                        fig_h.update_xaxes(tickangle=-45, nticks=12)
                        fig_h.update_yaxes(title_text=pick_m_lbl)
                        st.plotly_chart(fig_h, use_container_width=True, key="p3_hist_chart")

                render_chart_card(
                    title="Diễn biến Chỉ tiêu Tài chính 8 năm (2018Q1–2026Q3)",
                    subtitle="So sánh xu hướng dài hạn của các ngân hàng đang chọn với trung vị toàn ngành",
                    render_body_fn=_draw_history,
                    help_parts={
                        "why": "Đặt chuỗi số liệu 8 năm của 2–4 ngân hàng lên cùng một khung thời gian giúp đánh giá tính ổn định của hiệu quả hoạt động qua nhiều chu kỳ.",
                        "how_to_read": "Đường đứt nét xám là trung vị cả 27 ngân hàng. Đường màu duy trì vị trí tốt hơn đường xám nhiều năm thể hiện lợi thế bền vững.",
                        "caveat": "Quý 2021Q2 được ngắt đoạn do thiếu báo cáo tỷ số của 23/27 ngân hàng.",
                    },
                    key_prefix="p3_b3a",
                )

            _render_hist_frag()

        with hc2:
            @st.fragment
            def _render_price_frag() -> None:
                def _draw_rebased_price() -> None:
                    win_labels = {"3M": "3 tháng", "6M": "6 tháng", "YTD": "Từ đầu năm", "1Y": "1 năm", "3Y": "3 năm"}
                    win = st.radio(
                        "Khung thời gian giá",
                        options=["3M", "6M", "YTD", "1Y", "3Y"],
                        format_func=lambda w: win_labels[w],
                        horizontal=True,
                        index=3,
                        key="p3_price_win",
                    )
                    if win == "YTD":
                        rebased_df, stats_out = get_rebased_price_comparison(tuple(selected_peers), window="1Y", mode=mode)
                        if not rebased_df.empty:
                            rebased_df = rebased_df[pd.to_datetime(rebased_df["trading_date"]) >= "2026-01-01"].copy()
                            stats_out = {}
                            for col in [c for c in rebased_df.columns if c != "trading_date"]:
                                s = rebased_df[col].dropna()
                                if not s.empty and float(s.iloc[0]) > 0:
                                    norm = s / float(s.iloc[0]) * 100.0
                                    rebased_df[col] = norm.reindex(rebased_df.index)
                                    dd = (norm / norm.cummax() - 1.0) * 100.0
                                    stats_out[col] = {"cum_return_pct": round(float(norm.iloc[-1] - 100.0), 2), "max_drawdown_pct": round(float(dd.min()), 2)}
                    else:
                        rebased_df, stats_out = get_rebased_price_comparison(tuple(selected_peers), window=win, mode=mode)

                    if not rebased_df.empty:
                        fig_p = go.Figure()
                        if "VNINDEX" in rebased_df.columns:
                            fig_p.add_trace(
                                go.Scatter(
                                    x=rebased_df["trading_date"],
                                    y=rebased_df["VNINDEX"],
                                    name="VN-Index (Mốc 100)",
                                    mode="lines",
                                    line=dict(color="#64748B", width=2, dash="dash"),
                                )
                            )
                        for idx_tk, tk in enumerate(selected_peers):
                            if tk in rebased_df.columns:
                                fig_p.add_trace(
                                    go.Scatter(
                                        x=rebased_df["trading_date"],
                                        y=rebased_df[tk],
                                        name=tk,
                                        mode="lines",
                                        line=dict(color=P3_PALETTE[idx_tk % len(P3_PALETTE)], width=2.4),
                                    )
                                )
                        fig_p.add_hline(y=100, line_dash="dot", line_color="#CBD5E1")
                        apply_plotly_layout(fig_p, height=255, margin=dict(l=46, r=14, t=38, b=32))
                        fig_p.update_yaxes(title_text="Mốc đầu kỳ = 100")
                        st.plotly_chart(fig_p, use_container_width=True, key="p3_rebased_chart")

                        vni_ret = stats_out.get("VNINDEX", {}).get("cum_return_pct", 0.0)
                        per_df = load_periodic_market_summary(mode)
                        rows_p = []
                        for tk in selected_peers:
                            st_t = stats_out.get(tk, {})
                            cum_r = st_t.get("cum_return_pct", np.nan)
                            exc = round(cum_r - vni_ret, 2) if pd.notna(cum_r) else np.nan
                            m_exc = np.nan
                            if not per_df.empty:
                                sub_m = per_df[(per_df["ticker"] == tk) & (per_df["timeframe"] == "M")].sort_values("period_end")
                                if not sub_m.empty and pd.notna(sub_m["excess_return_vs_vnindex"].iloc[-1]):
                                    m_exc = round(float(sub_m["excess_return_vs_vnindex"].iloc[-1]) * 100.0, 2)
                            rows_p.append(
                                {
                                    "Mã": tk,
                                    "Lợi suất": cum_r,
                                    "Vượt VNI": exc,
                                    "Sụt tối đa": st_t.get("max_drawdown_pct", np.nan),
                                    "VNI 1T": m_exc,
                                }
                            )
                        df_p_out = pd.DataFrame(rows_p)
                        st.dataframe(
                            df_p_out,
                            use_container_width=True,
                            height=38 * (len(df_p_out) + 1) + 4,
                            hide_index=True,
                            column_config={
                                "Mã": st.column_config.TextColumn("Mã", width="small"),
                                "Lợi suất": st.column_config.NumberColumn(f"Lợi suất ({win_labels[win]})", format="%+.1f%%"),
                                "Vượt VNI": st.column_config.NumberColumn("vs VN-Index", format="%+.1f%%"),
                                "Sụt tối đa": st.column_config.NumberColumn("Sụt tối đa", format="%.1f%%"),
                                "VNI 1T": st.column_config.NumberColumn("1 tháng vs VNI", format="%+.1f%%"),
                            },
                        )

                render_chart_card(
                    title="Hiệu suất Giá cổ phiếu so với VN-Index (Mốc đầu kỳ = 100)",
                    subtitle="So sánh mức tăng trưởng giá cổ phiếu (đã điều chỉnh) trên cùng vạch xuất phát 100",
                    render_body_fn=_draw_rebased_price,
                    help_parts={
                        "why": "Quy đổi giá cổ phiếu về cùng mốc gốc 100 tại đầu giai đoạn để so sánh trực tiếp tỷ suất sinh lợi với VN-Index bất kể chênh lệch thị giá.",
                        "how_to_read": (
                            "- **Đường màu nằm trên đường đứt xám (VN-Index):** Cổ phiếu tăng trưởng tốt hơn thị trường chung.\n"
                            "- **Cột Sụt tối đa (Max Drawdown):** Mức sụt giảm sâu nhất từ đỉnh xuống đáy trong giai đoạn chọn — mức âm càng nhỏ thể hiện độ biến động rủi ro thấp hơn."
                        ),
                        "caveat": "Giá đã được điều chỉnh đầy đủ cổ tức và chia tách cổ phiếu đến phiên 11/12/2026.",
                    },
                    key_prefix="p3_b3b",
                )

            _render_price_frag()
