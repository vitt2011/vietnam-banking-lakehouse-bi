"""Page 2 — Toàn cảnh 27 Ngân hàng & Mạng lưới Sở hữu (2 Tabs)."""

from __future__ import annotations

import html
import math
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from apps.dashboard.components.chart_card import render_chart_card
from apps.dashboard.components.header_nav import navigate_to
from apps.dashboard.components.theme import (
    COLOR_DOWN,
    COLOR_UP,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    apply_plotly_layout,
    compute_smart_scatter_positions,
)
from apps.dashboard.services.bi_rules import (
    MISSING_QUARTER_2021Q2,
    PB_VALUATION_DATE_STR,
    TIER_COLORS,
    TIER_FULL_LABELS,
    TIER_LABELS,
    TIER_ORDER,
    compute_attention_flags,
    map_tier_label,
)
from apps.dashboard.services.query_service import (
    get_active_data_mode,
    get_available_quarters,
    get_quarter_panel,
    load_dim_bank,
    load_financials_quarterly,
    load_pdf_financial_notes,
    load_ratios_quarterly,
    load_shareholders,
    load_subsidiaries,
)


def _hex_to_rgba(hex_c: str, alpha: float = 0.12) -> str:
    h = hex_c.lstrip("#")
    if len(h) != 6:
        return f"rgba(30, 58, 95, {alpha})"
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def _render_kpi_with_sparkline(
    title: str,
    value_str: str,
    sub_str: str,
    spark_y: List[float],
    spark_x: List[str],
    accent: str,
    key: str,
) -> None:
    with st.container(border=True):
        st.markdown(
            f'<div style="border-top:3.5px solid {accent};padding-top:6px;">'
            f'<div style="font-size:0.81rem;font-weight:600;color:{TEXT_SECONDARY};">{html.escape(title)}</div>'
            f'<div class="vn-kpi-val" style="font-size:1.42rem;font-weight:800;color:{TEXT_PRIMARY};margin:4px 0 2px 0;">{html.escape(value_str)}</div>'
            f'<div style="font-size:0.79rem;color:{TEXT_MUTED};margin-bottom:4px;">{html.escape(sub_str)}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        if spark_y:
            fig = go.Figure(
                go.Scatter(
                    x=spark_x,
                    y=spark_y,
                    mode="lines+markers",
                    line=dict(color=accent, width=2.2),
                    marker=dict(size=4.5, color=accent),
                    fill="tozeroy",
                    fillcolor=_hex_to_rgba(accent, 0.10),
                    connectgaps=False,
                    hovertemplate="%{x}: %{y:.2f}<extra></extra>",
                )
            )
            fig.update_layout(
                height=56,
                margin=dict(l=2, r=2, t=4, b=2),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
                xaxis=dict(visible=False),
                yaxis=dict(visible=False),
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False}, key=key)


def _render_tab_financial_overview(mode: str) -> None:
    quarters = get_available_quarters(mode)
    default_q = "2026Q3" if "2026Q3" in quarters else quarters[0]

    c_q, c_chk, c_note = st.columns([0.9, 1.35, 1.75], vertical_alignment="center")
    with c_q:
        sel_q = st.selectbox(
            "Kỳ BCTC quan sát",
            options=quarters,
            index=quarters.index(st.session_state.get("global_quarter", default_q))
            if st.session_state.get("global_quarter", default_q) in quarters
            else 0,
            key="p2_quarter_select",
        )
        st.session_state["global_quarter"] = sel_q
    with c_chk:
        verified_only_pdf = st.checkbox(
            "Chỉ tính trung vị & cờ rủi ro trên 21 NH đối khớp PDF hoàn toàn",
            value=False,
            key="p2_pdf_verified_only",
            help="Mặc định đã loại OCB (dùng số bán niên 6T) và TCB (phạm vi NH mẹ). Tích ô này để loại thêm 4 mã có lưu ý đối soát (ACB, MBB, VAB, VPB).",
        )
    with c_note:
        if sel_q == MISSING_QUARTER_2021Q2:
            st.warning("⚠️ Kỳ 2021Q2 chỉ có 4/27 NH có tỷ số trong kho dữ liệu.")
        else:
            st.caption(
                f"Phạm vi: **27 ngân hàng niêm yết** · Dùng **Trung vị** kèm số lượng mẫu (n/27 NH) · "
                f"Mốc giá P/B 2026Q3: **{PB_VALUATION_DATE_STR}**."
            )

    fs_all = load_financials_quarterly(mode)
    rat_all = load_ratios_quarterly(mode)
    pdf_all = load_pdf_financial_notes(mode)
    panel = get_quarter_panel(sel_q, mode)

    if panel.empty or fs_all.empty:
        st.warning("Chưa có dữ liệu cho kỳ đã chọn.")
        return

    yr, qtr = int(sel_q[:4]), int(sel_q[-1])
    flags_df, flag_meta = compute_attention_flags(panel, rat_all, fs_all, pdf_all, sel_q, verified_only_pdf=verified_only_pdf)

    # Aggregate 8-quarter history for KPI sparklines
    fs_q = (
        fs_all.groupby(["fiscal_year", "fiscal_quarter"], sort=True)
        .agg(
            total_loans_trn=("loans_to_customers", lambda s: float(s.sum()) / 1e12),
            total_pbt_trn=("net_profit_before_tax", lambda s: float(s.sum()) / 1e12),
            total_toi_trn=("total_operating_income", lambda s: float(s.sum()) / 1e12),
            n_fs=("ticker", "nunique"),
        )
        .reset_index()
    )
    fs_q["period"] = fs_q["fiscal_year"].astype(str) + "Q" + fs_q["fiscal_quarter"].astype(str)

    rat_q = (
        rat_all.groupby(["fiscal_year", "fiscal_quarter"], sort=True)
        .agg(
            med_roe=("roe", lambda s: float(s.median() * 100.0)),
            med_nim=("net_interest_margin", lambda s: float(s.median() * 100.0)),
            med_npl=("npl_ratio", lambda s: float(s.median() * 100.0)),
            med_llr=("loan_loss_reserve_to_npls", lambda s: float(s.median() * 100.0)),
            n_rat=("ticker", "nunique"),
        )
        .reset_index()
    )
    rat_q["period"] = rat_q["fiscal_year"].astype(str) + "Q" + rat_q["fiscal_quarter"].astype(str)
    # Enforce gap at 2021Q2 (only 4/27 banks) so sparklines/lines never interpolate across it
    full_periods = fs_q[["fiscal_year", "fiscal_quarter", "period"]].merge(rat_q, on=["fiscal_year", "fiscal_quarter", "period"], how="left")
    for mc in ["med_roe", "med_nim", "med_npl", "med_llr"]:
        full_periods.loc[full_periods["period"] == MISSING_QUARTER_2021Q2, mc] = np.nan

    # Current & YoY summary values for 1-line dynamic takeaway
    cur_fs_row = fs_q[fs_q["period"] == sel_q]
    yoy_period = f"{yr - 1}Q{qtr}"
    yoy_fs_row = fs_q[fs_q["period"] == yoy_period]

    tot_loans = float(cur_fs_row["total_loans_trn"].iloc[0]) if not cur_fs_row.empty else np.nan
    tot_pbt = float(cur_fs_row["total_pbt_trn"].iloc[0]) if not cur_fs_row.empty else np.nan
    yoy_pbt = float(yoy_fs_row["total_pbt_trn"].iloc[0]) if not yoy_fs_row.empty else np.nan
    pbt_yoy_pct = ((tot_pbt - yoy_pbt) / abs(yoy_pbt) * 100.0) if (pd.notna(tot_pbt) and pd.notna(yoy_pbt) and abs(yoy_pbt) > 0.1) else np.nan

    n_rat_cur = int(panel["roe_pct"].notna().sum())
    med_roe = float(panel["roe_pct"].median()) if n_rat_cur else np.nan
    med_npl = float(panel["npl_pct"].median()) if panel["npl_pct"].notna().any() else np.nan
    med_llr = float(panel["llr_pct"].median()) if panel["llr_pct"].notna().any() else np.nan
    n_ge2 = flag_meta.get("n_banks_ge2_flags", 0)

    pbt_dir = f"tăng **{pbt_yoy_pct:+.1f}%**" if (pd.notna(pbt_yoy_pct) and pbt_yoy_pct >= 0) else (f"giảm **{pbt_yoy_pct:.1f}%**" if pd.notna(pbt_yoy_pct) else "chưa đủ kỳ so sánh")
    st.info(
        f"**Tóm tắt {sel_q} (27 ngân hàng niêm yết):** Tổng lợi nhuận trước thuế đạt **{tot_pbt:,.1f} nghìn tỷ** ({pbt_dir} so cùng kỳ); "
        f"ROE trung vị **{med_roe:.2f}%** ({n_rat_cur}/27 NH); nợ xấu (NPL) trung vị **{med_npl:.2f}%** · bao phủ dự phòng (LLR) **{med_llr:.0f}%**; "
        f"có **{n_ge2}/27 ngân hàng** bật từ **2 tín hiệu chú ý** trở lên."
    )

    # 4 KPI Cards with 8-quarter sparklines up to selected quarter
    up_to = full_periods[
        (full_periods["fiscal_year"] < yr)
        | ((full_periods["fiscal_year"] == yr) & (full_periods["fiscal_quarter"] <= qtr))
    ].tail(8)
    fs_up8 = fs_q[
        (fs_q["fiscal_year"] < yr)
        | ((fs_q["fiscal_year"] == yr) & (fs_q["fiscal_quarter"] <= qtr))
    ].tail(8)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        _render_kpi_with_sparkline(
            "Tổng dư nợ cho vay (27 NH)",
            f"{tot_loans:,.0f} nghìn tỷ",
            f"Nguồn BCTC đủ {int(cur_fs_row['n_fs'].iloc[0]) if not cur_fs_row.empty else 0}/27 NH",
            fs_up8["total_loans_trn"].tolist(),
            fs_up8["period"].tolist(),
            "#0F3D5E",
            "p2_sp_loans",
        )
    with k2:
        _render_kpi_with_sparkline(
            f"Tổng LN trước thuế {sel_q} (27 NH)",
            f"{tot_pbt:,.1f} nghìn tỷ",
            f"So cùng kỳ {yoy_period}: {pbt_yoy_pct:+.1f}%" if pd.notna(pbt_yoy_pct) else "Kỳ đầu lịch sử",
            fs_up8["total_pbt_trn"].tolist(),
            fs_up8["period"].tolist(),
            "#0D9488",
            "p2_sp_pbt",
        )
    with k3:
        _render_kpi_with_sparkline(
            f"ROE trung vị ({n_rat_cur}/27 NH)",
            f"{med_roe:.2f}%" if pd.notna(med_roe) else "—",
            f"Biên lãi ròng (NIM) trung vị: {panel['nim_pct'].median():.2f}%",
            up_to["med_roe"].tolist(),
            up_to["period"].tolist(),
            "#1D4ED8",
            "p2_sp_roe",
        )
    with k4:
        _render_kpi_with_sparkline(
            f"NPL & LLR trung vị ({int(panel['npl_pct'].notna().sum())}/27 NH)",
            f"{med_npl:.2f}% · {med_llr:.0f}%",
            "Nợ xấu (NPL) · Bộ đệm dự phòng (LLR)",
            up_to["med_npl"].tolist(),
            up_to["period"].tolist(),
            "#D97706",
            "p2_sp_npl",
        )

    # Row 2: P/B - ROE Valuation Map (Left) + 8-Year Industry Cycle (Right)
    col_left, col_right = st.columns([0.52, 0.48], gap="medium")

    with col_left:
        @st.fragment
        def _render_pb_roe_card_frag() -> None:
            def _draw_pb_roe() -> None:
                df_v = panel.dropna(subset=["roe_pct", "pb_ratio", "total_assets"]).copy()
                if df_v.empty:
                    st.info("Thiếu dữ liệu P/B – ROE cho kỳ này.")
                    return
                med_x = float(df_v["roe_pct"].median())
                med_y = float(df_v["pb_ratio"].median())

                df_v = df_v.sort_values("total_assets", ascending=False).reset_index(drop=True)
                df_v["_tpos"] = compute_smart_scatter_positions(df_v["roe_pct"].tolist(), df_v["pb_ratio"].tolist())

                fig = go.Figure()
                for tg in TIER_ORDER:
                    sub = df_v[df_v["tier_group"] == tg].reset_index(drop=True)
                    if sub.empty:
                        continue
                    sizes = np.clip(np.sqrt(sub["total_assets"].fillna(1e14) / 1e12) * 0.85, 9, 27)
                    fig.add_trace(
                        go.Scatter(
                            x=sub["roe_pct"],
                            y=sub["pb_ratio"],
                            mode="markers+text",
                            name=TIER_LABELS[tg],
                            text=sub["ticker"],
                            textposition=sub["_tpos"].tolist(),
                            textfont=dict(size=10, color=TEXT_PRIMARY),
                            marker=dict(
                                size=sizes,
                                color=TIER_COLORS[tg],
                                opacity=0.84,
                                line=dict(width=1.2, color="#FFFFFF"),
                            ),
                            customdata=np.stack(
                                [
                                    sub["ticker"],
                                    sub["short_name"],
                                    sub["npl_pct"].fillna(-1),
                                    sub["llr_pct"].fillna(-1),
                                    (sub["total_assets"] / 1e12).round(0),
                                ],
                                axis=-1,
                            ),
                            hovertemplate=(
                                "<b>%{customdata[0]} — %{customdata[1]}</b><br>"
                                "ROE (TTM): %{x:.2f}% | P/B: %{y:.2f}x<br>"
                                "Tổng tài sản: %{customdata[4]:,.0f} nghìn tỷ<br>"
                                "NPL: %{customdata[2]:.2f}% | LLR: %{customdata[3]:.0f}%<extra></extra>"
                            ),
                        )
                    )

                fig.add_vline(x=med_x, line_dash="dash", line_color="#64748B", line_width=1.2)
                fig.add_hline(y=med_y, line_dash="dash", line_color="#64748B", line_width=1.2)
                x_min, x_max = float(df_v["roe_pct"].min()), float(df_v["roe_pct"].max())
                y_min, y_max = float(df_v["pb_ratio"].min()), float(df_v["pb_ratio"].max())
                y_pad = max(0.25, (y_max - y_min) * 0.18)
                fig.add_annotation(x=x_max, y=y_max + y_pad * 0.72, text="ROE cao · P/B cao", showarrow=False, font=dict(size=11, color="#0F766E"), xanchor="right")
                fig.add_annotation(x=x_max, y=max(0.25, y_min - y_pad * 0.45), text="ROE cao · P/B thấp", showarrow=False, font=dict(size=11, color="#1D4ED8"), xanchor="right")
                fig.add_annotation(x=x_min, y=max(0.25, y_min - y_pad * 0.45), text="ROE thấp · P/B thấp", showarrow=False, font=dict(size=11, color="#475569"), xanchor="left")

                apply_plotly_layout(fig, height=415, margin=dict(l=52, r=20, t=48, b=44))
                fig.update_xaxes(title_text="Sinh lời vốn chủ ROE (4 quý gần nhất, %)")
                fig.update_yaxes(title_text="Định giá P/B (lần)", range=[max(0.15, y_min - y_pad * 0.90), y_max + y_pad * 1.45])

                ev = st.plotly_chart(fig, use_container_width=True, on_select="rerun", selection_mode="points", key="p2_pb_roe_chart")
                pts = (ev or {}).get("selection", {}).get("points", []) if isinstance(ev, dict) else []
                if pts:
                    cd = pts[0].get("customdata")
                    if cd and len(cd) > 0:
                        clicked_tk = str(cd[0]).upper()
                        if st.button(f"🏛️ Mở Chi tiết Ngân hàng {clicked_tk} →", type="primary", key="p2_jump_from_scatter"):
                            navigate_to("P4", clicked_tk)
                            st.rerun(scope="app")

            render_chart_card(
                title=f"Bản đồ Định vị P/B – ROE ({sel_q}, {len(panel)} NH)",
                subtitle="Kích thước vòng tròn = Quy mô tổng tài sản · Bấm trực tiếp vào 1 ngân hàng để mở hồ sơ chi tiết",
                render_body_fn=_draw_pb_roe,
                metric_keys=["PB", "ROE"],
                help_parts={
                    "why": "Đặt toàn bộ 27 ngân hàng lên cùng mặt phẳng ROE – P/B để phân biệt nhóm sinh lời cao định giá hợp lý với nhóm định giá cao hoặc đang suy yếu hiệu quả.",
                    "how_to_read": (
                        "Hai đường đứt cắt tại mức trung vị của 27 ngân hàng, chia bản đồ thành 4 góc phần tư:\n"
                        "- **Góc Dưới–Phải (ROE cao, P/B thấp):** Sinh lời vượt trung vị trong khi mức định giá còn thấp.\n"
                        "- **Góc Trên–Phải (ROE cao, P/B cao):** Nhóm dẫn đầu hiệu quả và được định giá cao (VD: VCB).\n"
                        "- **Góc Dưới–Trái (ROE thấp, P/B thấp):** Định giá thấp đi kèm hiệu quả sinh lời dưới trung vị.\n"
                        "*Nhấn trực tiếp vào một chấm tròn để mở nhanh hồ sơ chi tiết của ngân hàng đó.*"
                    ),
                    "caveat": f"Mức P/B quý 2026Q3 chốt theo giá ngày {PB_VALUATION_DATE_STR}. Nhóm Quốc doanh niêm yết gồm 3 ngân hàng (BID, VCB, CTG).",
                },
                key_prefix="p2_pbroe",
            )

        _render_pb_roe_card_frag()

    with col_right:
        @st.fragment
        def _render_cycle_card_frag() -> None:
            def _draw_cycle() -> None:
                cycle_mode = st.radio(
                    "Chế độ chu kỳ ngành (2018Q1–2026Q3)",
                    options=["(A) Thu nhập, Lợi nhuận & Biên lãi (NIM)", "(B) Nợ xấu (NPL) & Bao phủ dự phòng (LLR)"],
                    horizontal=True,
                    key="p2_cycle_mode",
                )
                merged_c = fs_q.merge(
                    full_periods[["period", "med_nim", "med_npl", "med_llr", "n_rat"]],
                    on="period",
                    how="left",
                )
                fig = make_subplots(specs=[[{"secondary_y": True}]])
                if cycle_mode.startswith("(A)"):
                    fig.add_trace(
                        go.Bar(x=merged_c["period"], y=merged_c["total_toi_trn"], name="Tổng thu nhập (nghìn tỷ)", marker_color="#CBD5E1", opacity=0.75),
                        secondary_y=False,
                    )
                    fig.add_trace(
                        go.Bar(x=merged_c["period"], y=merged_c["total_pbt_trn"], name="Tổng LN trước thuế (nghìn tỷ)", marker_color="#0F3D5E"),
                        secondary_y=False,
                    )
                    fig.add_trace(
                        go.Scatter(
                            x=merged_c["period"],
                            y=merged_c["med_nim"],
                            name="Biên lãi NIM trung vị (%)",
                            mode="lines+markers",
                            line=dict(color="#D97706", width=2.4),
                            marker=dict(size=4),
                            connectgaps=False,
                        ),
                        secondary_y=True,
                    )
                    fig.update_yaxes(title_text="Nghìn tỷ VND", secondary_y=False)
                    fig.update_yaxes(title_text="NIM (%)", secondary_y=True, showgrid=False, tickformat=".2f", tick0=2.6, dtick=0.2)
                else:
                    fig.add_trace(
                        go.Scatter(
                            x=merged_c["period"],
                            y=merged_c["med_npl"],
                            name="NPL trung vị (%)",
                            mode="lines+markers",
                            line=dict(color="#DC2626", width=2.4),
                            marker=dict(size=5),
                            connectgaps=False,
                        ),
                        secondary_y=False,
                    )
                    fig.add_trace(
                        go.Scatter(
                            x=merged_c["period"],
                            y=merged_c["med_llr"],
                            name="LLR trung vị (%)",
                            mode="lines+markers",
                            line=dict(color="#0D9488", width=2.4),
                            marker=dict(size=5),
                            connectgaps=False,
                        ),
                        secondary_y=True,
                    )
                    fig.update_yaxes(title_text="NPL (%)", secondary_y=False, tickformat=".2f")
                    fig.update_yaxes(title_text="LLR (%)", secondary_y=True, showgrid=False, tickformat=".0f")

                if MISSING_QUARTER_2021Q2 in merged_c["period"].values:
                    fig.add_vrect(
                        x0="2021Q1",
                        x1="2021Q3",
                        fillcolor="#FEF3C7",
                        opacity=0.45,
                        line_width=0,
                        annotation_text="2021Q2 khuyết 23/27 NH",
                        annotation_position="inside top left",
                        annotation_font_size=10,
                    )

                apply_plotly_layout(fig, height=348, margin=dict(l=48, r=50, t=48, b=46))
                fig.update_layout(barmode="overlay")
                fig.update_xaxes(tickangle=-45, nticks=14)
                st.plotly_chart(fig, use_container_width=True, key="p2_cycle_chart")

            render_chart_card(
                title="Chu kỳ Sức khỏe 27 Ngân hàng (2018Q1–2026Q3)",
                subtitle="Diễn biến lợi nhuận, biên lãi NIM và chất lượng tài sản toàn ngành giai đoạn 2018–2026",
                render_body_fn=_draw_cycle,
                metric_keys=["NIM", "NPL", "LLR"],
                help_parts={
                    "why": "Đặt kết quả hiện tại vào bối cảnh chu kỳ kinh doanh 8 năm của toàn ngành ngân hàng.",
                    "how_to_read": (
                        "- **Chế độ (A) — Thu nhập & Lợi nhuận:** Cột xanh đậm (lợi nhuận trước thuế) tăng đều kèm đường cam (NIM) ổn định phản ánh hiệu quả hoạt động tích cực.\n"
                        "- **Chế độ (B) — Nợ xấu & Dự phòng:** Đường đỏ (NPL) giảm và đường xanh ngọc (LLR) duy trì ở mức cao thể hiện bộ đệm rủi ro tốt; chiều ngược lại phản ánh áp lực nợ xấu gia tăng."
                    ),
                    "caveat": "Quý 2021Q2 thiếu số liệu tỷ số của 23/27 ngân hàng nên đường chỉ số được ngắt đoạn tại vùng tô vàng.",
                },
                key_prefix="p2_cycle",
            )

        _render_cycle_card_frag()

    # Row 3: Attention Signals Table (Zero composite score)
    def _draw_flags_table() -> None:
        if flags_df.empty:
            st.info("Không có dữ liệu tín hiệu.")
            return
        only_flagged = st.checkbox("Chỉ hiện ngân hàng có ít nhất 1 tín hiệu chú ý", value=True, key="p2_only_flagged")
        show_df = flags_df[flags_df["total_flags"] >= 1].copy() if only_flagged else flags_df.copy()

        st.caption(
            f"**Tiêu chí cảnh báo:** "
            f"Từ BCTC: F1 Nợ xấu NPL > trung vị ({flag_meta.get('median_npl_pct')}%) và tăng ≥ +0,5 điểm % cùng kỳ, hoặc ≥ 3,0% · "
            f"F2 Bao phủ dự phòng LLR < 100% và giảm ≥ 15 điểm % cùng kỳ, hoặc < 50% · F3 Lợi nhuận sau thuế giảm ≥ 10% cùng kỳ. "
            + (
                f"Từ Thuyết minh PDF Q3 (trên {flag_meta.get('n_pdf_sample')} NH hợp lệ, đã loại OCB & TCB): "
                f"F4 Nợ nhóm 2 thuộc nhóm cao nhất ngành (≥ {flag_meta.get('g2_q75_pct')}%) · F5 Lãi dự thu thuộc nhóm cao nhất ngành (≥ {flag_meta.get('ldt_q75_pct')}%)."
                if flag_meta.get("is_pdf_quarter")
                else "Cờ F4 & F5 chỉ áp dụng kỳ 2026Q3."
            )
        )
        disp = pd.DataFrame(
            {
                "Mã": show_df["ticker"],
                "Phân khúc": show_df["tier_group"].apply(map_tier_label),
                "Mức chú ý": show_df["total_flags"].astype(int),
                "F1 · Nợ xấu (BCTC)": show_df["f1_label"],
                "F2 · Đệm dự phòng (BCTC)": show_df["f2_label"],
                "F3 · Lợi nhuận (BCTC)": show_df["f3_label"],
                "F4 · Nợ nhóm 2 (PDF Q3)": show_df["f4_label"],
                "F5 · Lãi dự thu (PDF Q3)": show_df["f5_label"],
            }
        )
        st.dataframe(
            disp,
            use_container_width=True,
            height=340,
            hide_index=True,
            column_config={
                "Mã": st.column_config.TextColumn("Mã", width="small"),
                "Mức chú ý": st.column_config.ProgressColumn("Mức chú ý (Số cờ)", format="%d / 5 cờ", min_value=0, max_value=5),
            },
        )

    render_chart_card(
        title=f"Bảng Ngân hàng Cần chú ý ({sel_q})",
        subtitle="Tổng hợp các ngân hàng có chỉ tiêu biến động mạnh về nợ xấu, dự phòng hoặc lợi nhuận",
        render_body_fn=_draw_flags_table,
        metric_keys=["NPL", "LLR", "GROUP2_RATIO", "ACCRUED_INTEREST_RATIO"],
        help_parts={
            "why": "Tổng hợp nhanh các ngân hàng có dấu hiệu đáng lưu ý về chất lượng tài sản, bộ đệm dự phòng hoặc tăng trưởng lợi nhuận để rà soát có trọng tâm.",
            "how_to_read": (
                "- **Cột Mức chú ý (Số cờ):** Số lượng tiêu chí cảnh báo đang bật; mở Trang 4 để đối chiếu chi tiết theo thuyết minh BCTC.\n"
                "- **F1, F2, F3** tính từ BCTC quý (nợ xấu tăng/cao, bao phủ dự phòng thấp/giảm, lợi nhuận sau thuế giảm ≥ 10%).\n"
                "- **F4, F5** trích từ thuyết minh PDF Q3/2026 (nợ nhóm 2 hoặc lãi dự thu nằm trong nhóm cao nhất ngành)."
            ),
            "caveat": "Các cờ chỉ mang tính cảnh báo rà soát dữ liệu, không phải xếp hạng tín nhiệm. OCB (dữ liệu 6 tháng) và TCB (phạm vi ngân hàng mẹ) được ghi chú tách riêng khỏi ngưỡng Q3.",
        },
        key_prefix="p2_flags",
    )


# ---------------------------------------------------------------------------
# TAB 2.2 — INTERACTIVE CROSS-OWNERSHIP & BANKING ECOSYSTEM NETWORK GRAPH
# ---------------------------------------------------------------------------
EDGE_STYLE_MAP = {
    "bank_cross": ("#EA580C", "Sở hữu chéo NH → NH (trực tiếp)"),
    "state": ("#DC2626", "Cổ đông Nhà nước (NHNN / SCIC / HFIC)"),
    "foreign": ("#0D9488", "Đối tác NH chiến lược ngoại"),
    "conglomerate": ("#7C3AED", "Tập đoàn lớn trong nước"),
    "fund": ("#4F46E5", "Quỹ & Tổ chức đồng sở hữu"),
    "sub": ("#2563EB", "Ngân hàng → Công ty con"),
}


def _build_bipartite_graph_figure(
    edges: List[Tuple[str, str, float, str, str]],
    bank_nodes: List[str],
    entity_nodes: List[Tuple[str, str]],
    title_hint: str,
    focus_bank: str | None = None,
) -> go.Figure:
    """
    Build interactive concentric/bipartite Plotly Network Graph with:
      - Color-coded edges by relationship type (Bank->Bank cross-ownership highlighted in bold orange-red)
      - Directional arrowheads + visible % labels for focused bank (and always for Bank->Bank cross-ownership)
      - Spotlight dimming of unrelated nodes/edges when focus_bank is active
    """
    bank_set = sorted(set(bank_nodes))
    ent_map = {name: cat for name, cat in entity_nodes}
    ent_list = sorted(ent_map.keys())

    # Deterministic circular layout (Banks inner ring, Entities outer ring)
    pos: Dict[str, Tuple[float, float]] = {}
    n_b = max(len(bank_set), 1)
    for i, b in enumerate(bank_set):
        ang = 2 * math.pi * i / n_b + math.pi / 6
        pos[b] = (1.18 * math.cos(ang), 1.18 * math.sin(ang))

    # Place each outer entity near the average angle of its connected banks to minimize edge crossings
    bank_angles = {b: (2 * math.pi * i / n_b + math.pi / 6) for i, b in enumerate(bank_set)}
    ent_pref_ang: List[Tuple[float, str]] = []
    for e in ent_list:
        conn_banks = [src if dst == e else dst for src, dst, _, _, _ in edges if src == e or dst == e]
        angs = [bank_angles[b] for b in conn_banks if b in bank_angles]
        mean_a = math.atan2(sum(math.sin(a) for a in angs), sum(math.cos(a) for a in angs)) if angs else 0.0
        ent_pref_ang.append((mean_a, e))
    ent_pref_ang.sort(key=lambda x: x[0])

    n_e = max(len(ent_pref_ang), 1)
    for i, (_, e) in enumerate(ent_pref_ang):
        ang = 2 * math.pi * i / n_e - math.pi
        r_out = 2.45 if (i % 2 == 0) else 2.88
        pos[e] = (r_out * math.cos(ang), r_out * math.sin(ang))

    # Determine highlighted nodes/edges when a bank is selected
    active_nodes: set[str] = set()
    if focus_bank and focus_bank in pos:
        active_nodes.add(focus_bank)
        for s, d, _, _, _ in edges:
            if s == focus_bank or d == focus_bank:
                active_nodes.add(s)
                active_nodes.add(d)

    fig = go.Figure()
    annotations: List[Dict[str, Any]] = []

    # Group edges into faded vs highlighted by kind so legend stays clean
    faded_x: List[Any] = []
    faded_y: List[Any] = []
    by_kind_hi: Dict[str, Tuple[List[Any], List[Any]]] = {}
    mid_x, mid_y, mid_txt = [], [], []
    label_x, label_y, label_txt, label_col = [], [], [], []

    for src, dst, weight, desc, kind in edges:
        if src not in pos or dst not in pos:
            continue
        x0, y0 = pos[src]
        x1, y1 = pos[dst]
        is_hit = (focus_bank is None) or (src == focus_bank) or (dst == focus_bank)
        edge_col, _ = EDGE_STYLE_MAP.get(kind, ("#64748B", "Liên kết"))

        if not is_hit:
            faded_x.extend([x0, x1, None])
            faded_y.extend([y0, y1, None])
        else:
            xs, ys = by_kind_hi.setdefault(kind, ([], []))
            xs.extend([x0, x1, None])
            ys.extend([y0, y1, None])
            mid_x.append((x0 + x1) / 2.0)
            mid_y.append((y0 + y1) / 2.0)
            mid_txt.append(desc)

            # Show directional arrows & % labels when focused OR always for Bank->Bank cross-ownership
            show_arrow = (focus_bank is not None) or (kind == "bank_cross")
            if show_arrow:
                # Pull arrowhead slightly back from target node center so it stays visible
                dx, dy = x1 - x0, y1 - y0
                dist = math.hypot(dx, dy) or 1.0
                shrink = min(0.24, dist * 0.22)
                tx = x1 - (dx / dist) * shrink
                ty = y1 - (dy / dist) * shrink
                ax_pt = x0 + (dx / dist) * min(0.22, dist * 0.18)
                ay_pt = y0 + (dy / dist) * min(0.22, dist * 0.18)
                annotations.append(
                    dict(
                        x=tx,
                        y=ty,
                        ax=ax_pt,
                        ay=ay_pt,
                        xref="x",
                        yref="y",
                        axref="x",
                        ayref="y",
                        showarrow=True,
                        arrowhead=3,
                        arrowsize=1.15 if kind == "bank_cross" else 0.95,
                        arrowwidth=2.6 if kind == "bank_cross" else 1.8,
                        arrowcolor=edge_col,
                    )
                )
                if weight > 0:
                    label_x.append((x0 + x1) / 2.0)
                    label_y.append((y0 + y1) / 2.0 + (0.09 if kind == "bank_cross" else 0.06))
                    label_txt.append(f"{weight:.1f}%" if weight >= 1.0 else f"{weight:.2f}%")
                    label_col.append(edge_col)

    # 1. Draw faded background edges first
    if faded_x:
        fig.add_trace(
            go.Scatter(
                x=faded_x,
                y=faded_y,
                mode="lines",
                line=dict(width=1.0, color="rgba(148,163,184,0.22)"),
                hoverinfo="none",
                showlegend=False,
            )
        )

    # 2. Draw highlighted edges grouped by relationship kind (bank_cross drawn last so it pops on top)
    kind_order = ["fund", "sub", "conglomerate", "foreign", "state", "bank_cross"]
    for kind in kind_order:
        if kind not in by_kind_hi:
            continue
        xs, ys = by_kind_hi[kind]
        edge_col, edge_lbl = EDGE_STYLE_MAP.get(kind, ("#64748B", "Liên kết"))
        w = 3.4 if kind == "bank_cross" else (2.4 if focus_bank else 1.6)
        fig.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                mode="lines",
                name=edge_lbl,
                line=dict(width=w, color=edge_col),
                hoverinfo="none",
                showlegend=(kind == "bank_cross"),
            )
        )

    # 3. Hover tooltips at edge midpoints + visible % text tags when focused / bank_cross
    if mid_x:
        fig.add_trace(
            go.Scatter(
                x=mid_x,
                y=mid_y,
                mode="markers",
                marker=dict(size=9, color="rgba(0,0,0,0)"),
                text=mid_txt,
                hovertemplate="%{text}<extra></extra>",
                showlegend=False,
            )
        )
    if label_x:
        fig.add_trace(
            go.Scatter(
                x=label_x,
                y=label_y,
                mode="text",
                text=label_txt,
                textfont=dict(size=10, color=label_col, family="Inter, Segoe UI"),
                hoverinfo="none",
                showlegend=False,
            )
        )

    # Degree map for node sizing
    deg: Dict[str, int] = {}
    for s, d, _, _, _ in edges:
        deg[s] = deg.get(s, 0) + 1
        deg[d] = deg.get(d, 0) + 1

    # 4. Plot Bank nodes (clickable via customdata[0] = ticker!)
    if bank_set:
        b_colors = []
        b_sizes = []
        b_opacities = []
        b_lines = []
        for b in bank_set:
            if focus_bank and b == focus_bank:
                b_colors.append("#EA580C")
                b_sizes.append(36)
                b_opacities.append(1.0)
                b_lines.append("#FEF08A")
            elif focus_bank and b in active_nodes:
                b_colors.append("#0F3D5E")
                b_sizes.append(30)
                b_opacities.append(1.0)
                b_lines.append("#FFFFFF")
            elif focus_bank:
                b_colors.append("#94A3B8")
                b_sizes.append(20)
                b_opacities.append(0.28)
                b_lines.append("#E2E8F0")
            else:
                b_colors.append("#0F3D5E")
                b_sizes.append(min(36, 23 + deg.get(b, 1) * 2.1))
                b_opacities.append(1.0)
                b_lines.append("#FFFFFF")

        fig.add_trace(
            go.Scatter(
                x=[pos[b][0] for b in bank_set],
                y=[pos[b][1] for b in bank_set],
                mode="markers+text",
                name="Ngân hàng niêm yết",
                text=bank_set,
                textposition="middle center",
                textfont=dict(size=10, color="#FFFFFF", family="Inter, Segoe UI"),
                marker=dict(
                    size=b_sizes,
                    color=b_colors,
                    opacity=b_opacities,
                    line=dict(width=2.2, color=b_lines),
                ),
                hovertemplate="<b>Ngân hàng %{text}</b><br>Số liên kết: %{customdata[1]}<br><i>(Bấm vào chấm để làm nổi bật)</i><extra></extra>",
                customdata=[[b, deg.get(b, 0)] for b in bank_set],
            )
        )

    # 5. Plot External Entities grouped by category color
    cat_palette = {
        "Nhà nước (NHNN / SCIC / HFIC)": "#DC2626",
        "Đối tác NH chiến lược ngoại": "#0D9488",
        "Tập đoàn lớn trong nước": "#7C3AED",
        "Quỹ & Tổ chức đồng sở hữu": "#4F46E5",
        "Chứng khoán": "#1D4ED8",
        "Bảo hiểm": "#0D9488",
        "Tài chính / Tiêu dùng": "#D97706",
        "Quản lý nợ (AMC)": "#64748B",
        "Công ty con khác": "#475569",
    }
    by_cat: Dict[str, List[str]] = {}
    for e, cat in ent_map.items():
        if e in pos:
            by_cat.setdefault(cat, []).append(e)

    def _short_entity_name(raw_name: str, limit: int = 24) -> str:
        nl = str(raw_name or "").lower()
        alias_map = [
            ("tokyo mitsubishi", "MUFG (Tokyo Mitsubishi)"),
            ("sumitomo mitsui", "SMBC (Sumitomo Mitsui)"),
            ("malayan banking", "Maybank"),
            ("commonwealth bank", "CBA (Commonwealth)"),
            ("keb hana", "KEB Hana Bank"),
            ("mizuho", "Mizuho Bank"),
            ("aozora", "Aozora Bank"),
        ]
        for kw, rep in alias_map:
            if kw in nl:
                return rep
        s = " ".join(str(raw_name or "").split()).strip()
        if len(s) <= limit:
            return s
        cut = s[:limit].rsplit(" ", 1)[0].strip()
        return (cut or s[: limit - 1]) + "…"

    crowded_outer = len(ent_list) > 22
    for cat, nodes in by_cat.items():
        if crowded_outer:
            short_lbls = [
                _short_entity_name(n) if (focus_bank and n in active_nodes) else ""
                for n in nodes
            ]
        else:
            short_lbls = [_short_entity_name(n) for n in nodes]
        n_opacities = [1.0 if (not focus_bank or n in active_nodes) else 0.16 for n in nodes]
        n_sizes = [
            min(30, 16 + deg.get(n, 1) * 2.5) if (focus_bank and n in active_nodes) else min(24, 12 + deg.get(n, 1) * 2.0)
            for n in nodes
        ]
        n_tcolors = [TEXT_PRIMARY if (not focus_bank or n in active_nodes) else "rgba(148,163,184,0.30)" for n in nodes]
        # Place outer labels radially outward (so adjacent top/bottom nodes never stack on each other)
        tpos_nodes = []
        for idx_n, n in enumerate(nodes):
            nx_p, ny_p = pos[n]
            if ny_p > 1.2:
                tpos_nodes.append("top right" if nx_p >= 0 else "top left")
            elif ny_p < -1.2:
                tpos_nodes.append("bottom right" if nx_p >= 0 else "bottom left")
            else:
                tpos_nodes.append("middle right" if nx_p >= 0 else "middle left")
        fig.add_trace(
            go.Scatter(
                x=[pos[n][0] for n in nodes],
                y=[pos[n][1] for n in nodes],
                mode="markers+text" if any(short_lbls) else "markers",
                name=cat,
                text=short_lbls if any(short_lbls) else None,
                textposition=tpos_nodes,
                textfont=dict(size=10, color=n_tcolors),
                marker=dict(
                    size=n_sizes,
                    color=cat_palette.get(cat, "#475569"),
                    opacity=n_opacities,
                    line=dict(width=1.4, color="#FFFFFF"),
                ),
                customdata=[[n, deg.get(n, 0)] for n in nodes],
                hovertemplate="<b>%{customdata[0]}</b><br>Phân loại: " + cat + "<br>Số liên kết: %{customdata[1]}<extra></extra>",
            )
        )

    apply_plotly_layout(fig, height=555, margin=dict(l=14, r=14, t=12, b=72))
    fig.update_xaxes(visible=False, range=[-3.5, 3.5])
    fig.update_yaxes(visible=False, range=[-3.35, 3.35], scaleanchor="x", scaleratio=1)
    fig.update_layout(
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.02,
            xanchor="center",
            x=0.5,
            font=dict(size=11, color=TEXT_PRIMARY),
            bgcolor="rgba(255,255,255,0.92)",
        ),
        annotations=annotations,
    )
    return fig


@st.fragment
def _render_tab_network(mode: str) -> None:
    sh = load_shareholders()
    sub = load_subsidiaries()

    view_mode = st.radio(
        "Chọn góc nhìn Mạng lưới (tách riêng từng lớp quan hệ cho dễ theo dõi)",
        options=[
            "1. Sở hữu chéo NH–NH, Nhà nước, Đối tác ngoại & Tập đoàn lớn",
            "2. Các Quỹ & Tổ chức nắm chéo nhiều NH",
            "3. Hệ sinh thái 88 Công ty con",
        ],
        horizontal=True,
        key="p2_net_view",
    )

    # Edge tuple: (src, dst, weight_pct, description, edge_kind)
    edges: List[Tuple[str, str, float, str, str]] = []
    bank_nodes: List[str] = []
    entity_nodes: List[Tuple[str, str]] = []
    summary_df = pd.DataFrame()
    chart_title = ""

    if view_mode.startswith("1."):
        show_cong = st.checkbox(
            "Hiện thêm Tập đoàn lớn trong nước (Masan, Gelex, Sovico, Geleximco, T&T, VNPost, DOJI, Viettel)",
            value=True,
            key="p2_net_show_cong",
        )
        chart_title = "Dây cam đậm có mũi tên = Sở hữu chéo trực tiếp giữa Ngân hàng (VCB → EIB 4,5%, VCB → MBB 4,3%)"
        if not sh.empty:
            s = sh.copy()
            s["nl"] = s["shareholder_name"].astype(str).str.lower()
            cong_rules = [
                ("masan", "Tập đoàn Masan"),
                ("geleximco", "Tập đoàn Geleximco"),
                ("gelex", "Tập đoàn Gelex"),
                ("sovico", "Tập đoàn Sovico"),
                ("t&t", "Tập đoàn T&T"),
                ("bưu điện việt nam", "VNPost (Bưu điện VN)"),
                ("doji", "Tập đoàn DOJI"),
                ("viettel", "Viettel"),
            ]
            for r in s.itertuples(index=False):
                name = str(r.shareholder_name).strip()
                nl = str(r.nl)
                pct = float(r.ownership_pct) if pd.notna(r.ownership_pct) else 0.0
                tk = str(r.ticker).upper()
                if pct < 1.0:
                    continue
                if "ngoại thương việt nam" in nl and tk != "VCB":
                    # Direct bank-to-bank cross-ownership (VCB -> EIB, MBB)
                    edges.append(("VCB", tk, pct, f"Sở hữu chéo NH → NH: VCB nắm trực tiếp {pct:.2f}% cổ phần {tk}", "bank_cross"))
                    bank_nodes.extend(["VCB", tk])
                    continue
                if "ngân hàng nhà nước" in nl:
                    cat, node_lbl, ek = "Nhà nước (NHNN / SCIC / HFIC)", "NHNN Việt Nam", "state"
                elif "đầu tư và kinh doanh vốn nhà nước" in nl or "scic" in nl:
                    cat, node_lbl, ek = "Nhà nước (NHNN / SCIC / HFIC)", "SCIC", "state"
                elif "đầu tư tài chính nhà nước thành phố hồ chí minh" in nl:
                    cat, node_lbl, ek = "Nhà nước (NHNN / SCIC / HFIC)", "HFIC (TP.HCM)", "state"
                elif any(k in nl for k in ("mitsubishi", "sumitomo", "aozora", "mizuho", "keb hana", "malayan banking", "commonwealth bank")):
                    foreign_alias = [
                        ("tokyo mitsubishi", "MUFG (Tokyo Mitsubishi)"),
                        ("sumitomo mitsui", "SMBC (Sumitomo Mitsui)"),
                        ("malayan banking", "Maybank"),
                        ("commonwealth bank", "CBA (Commonwealth)"),
                        ("keb hana", "KEB Hana Bank"),
                        ("mizuho", "Mizuho Bank"),
                        ("aozora", "Aozora Bank"),
                    ]
                    cat = "Đối tác NH chiến lược ngoại"
                    node_lbl = next((lbl for kw, lbl in foreign_alias if kw in nl), name)
                    ek = "foreign"
                elif show_cong:
                    matched_cong = next((lbl for kw, lbl in cong_rules if kw in nl), None)
                    if not matched_cong:
                        continue
                    cat, node_lbl, ek = "Tập đoàn lớn trong nước", matched_cong, "conglomerate"
                else:
                    continue

                edges.append((node_lbl, tk, pct, f"{node_lbl} → {tk}: {pct:.2f}%", ek))
                bank_nodes.append(tk)
                entity_nodes.append((node_lbl, cat))

            summary_df = pd.DataFrame(
                [
                    {
                        "Bên sở hữu": s_n,
                        "NH": d_n,
                        "Tỷ lệ (%)": round(w, 2),
                        "Loại": {
                            "bank_cross": "NH → NH",
                            "state": "Nhà nước",
                            "foreign": "NH ngoại",
                            "conglomerate": "Tập đoàn",
                        }.get(ek, "Khác"),
                    }
                    for s_n, d_n, w, _, ek in edges
                ]
            ).sort_values(["Loại", "Tỷ lệ (%)"], ascending=[True, False])

    elif view_mode.startswith("2."):
        c_m1, c_m2 = st.columns([1.0, 1.0])
        with c_m1:
            min_banks = st.slider("Số ngân hàng nắm chéo tối thiểu", min_value=2, max_value=6, value=3, key="p2_net_min_b")
        with c_m2:
            min_pct = st.slider("Tỷ lệ sở hữu tối thiểu mỗi mã (%)", min_value=0.0, max_value=2.0, value=0.05, step=0.05, key="p2_net_min_p")

        chart_title = f"Các Quỹ & Tổ chức đồng sở hữu ≥ {min_banks} ngân hàng (tỷ lệ ≥ {min_pct:.2f}%)"
        if not sh.empty:
            s = sh.copy()
            s["nc"] = s["shareholder_name"].astype(str).str.strip().str.lower()
            s = s[~s["nc"].str.contains("công đoàn|nhà nước", na=False)]
            s = s[s["ownership_pct"].fillna(0) >= min_pct]
            grp = s.groupby("nc").agg(
                orig=("shareholder_name", "first"),
                n_banks=("ticker", "nunique"),
                sum_pct=("ownership_pct", "sum"),
                max_pct=("ownership_pct", "max"),
                banks=("ticker", lambda x: ", ".join(sorted(set(x)))),
            )
            multi = grp[grp["n_banks"] >= min_banks].sort_values(["n_banks", "sum_pct"], ascending=False).head(18)
            valid_nc = set(multi.index)
            for r in s[s["nc"].isin(valid_nc)].itertuples(index=False):
                orig = str(multi.loc[r.nc, "orig"])
                pct = float(r.ownership_pct)
                tk = str(r.ticker).upper()
                edges.append((orig, tk, pct, f"{orig} nắm {pct:.2f}% tại {tk}", "fund"))
                bank_nodes.append(tk)
                entity_nodes.append((orig, "Quỹ & Tổ chức đồng sở hữu"))

            summary_df = multi.reset_index(drop=True)[["orig", "n_banks", "sum_pct", "banks"]].rename(
                columns={
                    "orig": "Quỹ / Tổ chức",
                    "n_banks": "Số NH",
                    "sum_pct": "Tổng tỷ trọng (%)",
                    "banks": "Các NH nắm giữ",
                }
            )

    else:
        sub_cat_pick = st.multiselect(
            "Lọc mảng công ty con",
            options=["Chứng khoán", "Bảo hiểm", "Tài chính / Tiêu dùng", "Quản lý nợ (AMC)", "Công ty con khác"],
            default=["Chứng khoán", "Bảo hiểm", "Tài chính / Tiêu dùng"],
            key="p2_sub_cats",
        )
        chart_title = f"Hệ sinh thái Công ty con tài chính của 24/27 Ngân hàng ({len(sub)} công ty)"

        def _classify_sub(name: str) -> str:
            nl = str(name or "").lower()
            if "chứng khoán" in nl:
                return "Chứng khoán"
            if "bảo hiểm" in nl:
                return "Bảo hiểm"
            if "quản lý nợ" in nl or "khai thác tài sản" in nl or "amc" in nl:
                return "Quản lý nợ (AMC)"
            if "tài chính" in nl or "cho thuê" in nl or "quản lý quỹ" in nl:
                return "Tài chính / Tiêu dùng"
            return "Công ty con khác"

        if not sub.empty:
            s2 = sub.copy()
            s2["cat"] = s2["subsidiary_name"].apply(_classify_sub)
            s2 = s2[s2["cat"].isin(sub_cat_pick)] if sub_cat_pick else s2
            for r in s2.itertuples(index=False):
                tk = str(r.ticker).upper()
                cname = str(r.subsidiary_name).strip()
                pct = float(r.ownership_pct) if pd.notna(r.ownership_pct) else 0.0
                edges.append((tk, cname, pct, f"{tk} sở hữu {pct:.1f}% tại {cname}", "sub"))
                bank_nodes.append(tk)
                entity_nodes.append((cname, r.cat))

            summary_df = (
                s2.groupby("ticker")
                .agg(
                    n_sub=("subsidiary_name", "count"),
                    cats=("cat", lambda x: ", ".join(sorted(set(x)))),
                    names=("subsidiary_name", lambda x: " · ".join(list(x)[:2])),
                )
                .reset_index()
                .sort_values("n_sub", ascending=False)
                .rename(columns={"ticker": "NH", "n_sub": "Số cty", "cats": "Mảng", "names": "Tiêu biểu"})
            )

    # Interactive Bank Spotlight control (synced with chart node clicks)
    avail_banks = sorted(set(bank_nodes))
    ALL_OPT = "(Xem toàn bộ mạng lưới)"
    if st.session_state.get("p2_net_focus_pending") in avail_banks:
        st.session_state["p2_net_focus_bank"] = st.session_state.pop("p2_net_focus_pending")
    elif st.session_state.get("p2_net_focus_bank") not in ([ALL_OPT] + avail_banks):
        st.session_state["p2_net_focus_bank"] = ALL_OPT

    fc1, fc2 = st.columns([0.74, 0.26], vertical_alignment="bottom")
    with fc1:
        picked_focus = st.selectbox(
            "Lọc theo ngân hàng (hoặc bấm trực tiếp vào nút trên đồ thị)",
            options=[ALL_OPT] + avail_banks,
            key="p2_net_focus_bank",
        )
    with fc2:
        if picked_focus != ALL_OPT:
            if st.button("🔄 Hiện lại tất cả", key="p2_net_reset_focus", use_container_width=True):
                st.session_state["p2_net_focus_pending"] = None
                st.session_state["p2_net_focus_bank"] = ALL_OPT
                st.rerun()

    focus_bank = None if picked_focus == ALL_OPT else picked_focus

    c_graph, c_tbl = st.columns([0.62, 0.38], gap="medium")
    with c_graph:
        def _draw_net() -> None:
            if not edges:
                st.info("Không có liên kết nào thỏa mãn ngưỡng lọc hiện tại.")
                return
            st.caption(f"📌 {chart_title}")
            fig = _build_bipartite_graph_figure(edges, bank_nodes, entity_nodes, chart_title, focus_bank=focus_bank)
            ev = st.plotly_chart(fig, use_container_width=True, on_select="rerun", selection_mode="points", key="p2_network_plotly")
            pts = (ev or {}).get("selection", {}).get("points", []) if isinstance(ev, dict) else []
            if pts:
                cd = pts[0].get("customdata")
                if isinstance(cd, list) and len(cd) >= 1 and str(cd[0]).upper() in avail_banks:
                    clicked_b = str(cd[0]).upper()
                    if clicked_b != focus_bank:
                        st.session_state["p2_net_focus_pending"] = clicked_b
                        st.rerun()

        render_chart_card(
            title="Đồ thị Mạng lưới Sở hữu chéo & Hệ sinh thái Ngân hàng",
            subtitle="Vòng trong = Ngân hàng niêm yết · Vòng ngoài = Cổ đông lớn / Quỹ / Công ty con · Bấm vào 1 ngân hàng để làm sáng liên kết",
            render_body_fn=_draw_net,
            help_parts={
                "why": "Cấu trúc sở hữu cho biết tổ chức nào đang nắm cổ phần chi phối tại từng ngân hàng (Nhà nước, ngân hàng chiến lược nước ngoài hay tập đoàn lớn), có sở hữu chéo giữa các ngân hàng hay không và ngân hàng có những công ty con tài chính nào đi kèm.",
                "how_to_read": (
                    "- **Mũi tên cam đậm ở Góc nhìn 1:** Thể hiện sở hữu chéo trực tiếp giữa các ngân hàng Việt Nam (**VCB → EIB 4,51%** và **VCB → MBB 4,28%**).\n"
                    "- **Cách tương tác:** Chọn 1 ngân hàng ở ô phía trên hoặc **bấm trực tiếp vào chấm tròn ngân hàng** trên đồ thị — các dây nối, chiều mũi tên và tỷ lệ `%` liên quan sẽ nổi bật, phần còn lại tự mờ đi.\n"
                    "- **Chuyển 3 góc nhìn:** (1) Cổ đông chiến lược & tập đoàn, (2) Các quỹ nắm chéo nhiều ngân hàng, (3) Hệ sinh thái 88 công ty con."
                ),
                "caveat": "Phạm vi hiển thị gồm cổ đông tổ chức, tập đoàn và công ty con từ dữ liệu công bố của các ngân hàng niêm yết.",
            },
            key_prefix="p2_net_card",
        )

    with c_tbl:
        with st.container(border=True):
            if focus_bank:
                st.markdown(f"**🎯 Liên kết sở hữu của: `{focus_bank}`**")
                incoming = [(s, w, ek) for s, d, w, _, ek in edges if d == focus_bank]
                outgoing = [(d, w, ek) for s, d, w, _, ek in edges if s == focus_bank]
                if incoming:
                    st.markdown("**Được sở hữu bởi:**")
                    for s_n, w, _ in sorted(incoming, key=lambda x: -x[1]):
                        st.markdown(f"- **{s_n}** → `{focus_bank}` (**{w:.2f}%**)")
                if outgoing:
                    lbl_out = "**Đang sở hữu trực tiếp / Công ty con:**"
                    st.markdown(lbl_out)
                    for d_n, w, _ in sorted(outgoing, key=lambda x: -x[1]):
                        pct_txt = f" (**{w:.2f}%**)" if w > 0 else ""
                        st.markdown(f"- `{focus_bank}` → **{d_n}**{pct_txt}")
                if st.button(f"🏛️ Mở Chi tiết Ngân hàng {focus_bank} →", type="primary", use_container_width=True, key="p2_net_jump_p4"):
                    navigate_to("P4", focus_bank)
                    st.rerun(scope="app")
                st.divider()

            st.markdown("**📋 Thống kê Mạng lưới & Bảng Liên kết**")
            k1, k2 = st.columns(2)
            from apps.dashboard.components.theme import render_static_metric
            render_static_metric(k1, "Số liên kết", f"{len(edges)}")
            render_static_metric(k2, "Số NH tham gia", f"{len(avail_banks)}/27")
            if not summary_df.empty:
                disp_tbl = summary_df.copy()
                if focus_bank:
                    mask_f = disp_tbl.apply(lambda row: focus_bank in " ".join(row.astype(str)), axis=1)
                    if mask_f.any():
                        disp_tbl = disp_tbl[mask_f]
                net_col_cfg = {}
                if "Tỷ lệ (%)" in disp_tbl.columns:
                    net_col_cfg["Bên sở hữu"] = st.column_config.TextColumn("Bên sở hữu", width="medium")
                    net_col_cfg["NH"] = st.column_config.TextColumn("NH", width="small")
                    net_col_cfg["Tỷ lệ (%)"] = st.column_config.NumberColumn("Tỷ lệ (%)", format="%.2f%%", width="small")
                    net_col_cfg["Loại"] = st.column_config.TextColumn("Loại", width="small")
                elif "Tổng tỷ trọng (%)" in disp_tbl.columns:
                    net_col_cfg["Tổng tỷ trọng (%)"] = st.column_config.NumberColumn("Tổng tỷ trọng", format="%.2f%%", width="small")
                st.dataframe(
                    disp_tbl,
                    use_container_width=True,
                    height=340 if focus_bank else 445,
                    hide_index=True,
                    column_config=net_col_cfg or None,
                )
            else:
                st.caption("Không có dữ liệu bảng.")


def render_page2_overview_network() -> None:
    """Render Page 2 — Toàn cảnh 27 Ngân hàng & Mạng lưới Sở hữu."""
    mode = get_active_data_mode()
    tab1, tab2 = st.tabs(
        [
            "📊 Tab 2.1 · Tổng quan Tài chính & Cảnh báo",
            "🕸️ Tab 2.2 · Đồ thị Mạng lưới Sở hữu chéo & Hệ sinh thái",
        ]
    )
    with tab1:
        _render_tab_financial_overview(mode)
    with tab2:
        _render_tab_network(mode)
