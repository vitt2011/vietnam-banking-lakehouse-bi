"""P3 · So sánh Đối đầu 2–4 Ngân hàng (Grouped Bar CAMELS / 2-Bank Radar Lock + Winner Matrix + PDF Risk)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from apps.dashboard.components.chart_card import render_chart_card
from apps.dashboard.components.theme import (
    DOMAIN_COLORS,
    P3_PALETTE,
    TEXT_SECONDARY,
    apply_plotly_layout,
    format_pdf_note_label,
    render_kpi_card,
)
from apps.dashboard.services.query_service import (
    get_active_data_mode,
    get_available_quarters,
    get_multi_quarter_history,
    get_quarter_panel,
    get_rebased_price_comparison,
    load_dim_bank,
    parse_quarter_str,
)
from apps.dashboard.services.rule_pass_engine import safe_float


def _go_to_p6(ticker: str) -> None:
    st.session_state["previous_page"] = "P3"
    st.session_state["drilldown_ticker"] = ticker
    st.session_state["active_page"] = "P6"
    st.rerun()


def _render_slicers(all_tickers: List[str]) -> Tuple[List[str], str, str]:
    quarters = get_available_quarters(get_active_data_mode())
    cur_q = st.session_state.get("global_quarter", quarters[0])
    if cur_q not in quarters:
        cur_q = quarters[0]

    cur_tks = [t for t in st.session_state.get("compare_tickers", ["VCB", "TCB", "MBB"]) if t in all_tickers]
    if not cur_tks:
        cur_tks = [t for t in ["VCB", "TCB", "MBB"] if t in all_tickers]

    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([2.2, 1.0, 1.35, 1.2], vertical_alignment="bottom")
        with c1:
            chosen = st.multiselect(
                "Chọn 2–4 Ngân hàng đối đầu",
                options=all_tickers,
                default=cur_tks[:4],
                max_selections=4,
                key="p3_bank_multiselect",
            )
            if chosen != st.session_state.get("compare_tickers"):
                st.session_state["compare_tickers"] = chosen
        with c2:
            q_sel = st.selectbox("Kỳ BCTC", options=quarters, index=quarters.index(cur_q), key="p3_q_select")
            if q_sel != cur_q:
                st.session_state["global_quarter"] = q_sel
                st.rerun()
        with c3:
            win = st.segmented_control(
                "Cửa sổ Giá",
                options=["3M", "6M", "1Y", "3Y"],
                default=st.session_state.get("p3_price_window", "1Y"),
                key="p3_win_ctrl",
            )
            if win:
                st.session_state["p3_price_window"] = win
        with c4:
            b1, b2 = st.columns(2)
            with b1:
                if st.button("← Sàng lọc", use_container_width=True, help="Quay lại trang Sàng lọc", key="p3_back_p2"):
                    st.session_state["active_page"] = "P2"
                    st.rerun()
            with b2:
                if chosen and st.button(f"🔍 {chosen[0]}", type="primary", use_container_width=True, help=f"Mở Chi tiết Ngân hàng cho {chosen[0]}", key="p3_quick_p6"):
                    _go_to_p6(chosen[0])

    return chosen, q_sel, st.session_state.get("p3_price_window", "1Y")


def _render_winner_kpis(sub_df: pd.DataFrame, pdf_available: bool) -> None:
    kcols = st.columns(4)

    # 1. ROE Winner
    roe_valid = sub_df.dropna(subset=["roe_pct"]).sort_values("roe_pct", ascending=False)
    if not roe_valid.empty:
        w1 = roe_valid.iloc[0]
        gap_bps = (float(w1["roe_pct"]) - float(roe_valid.iloc[1]["roe_pct"])) * 100.0 if len(roe_valid) >= 2 else 0.0
        with kcols[0]:
            render_kpi_card(
                "Dẫn đầu Sinh lời (ROE)",
                f"{w1['ticker']} · {float(w1['roe_pct']):.1f}%",
                f"Hơn mã #2 +{gap_bps:.0f} bps" if len(roe_valid) >= 2 else "—",
                delta_val=gap_bps,
                accent_color=DOMAIN_COLORS["P3"],
                help_text="Ngân hàng tạo ra tỷ suất lợi nhuận trên vốn chủ sở hữu cao nhất trong nhóm đối đầu.",
            )

    # 2. Asset Quality Winner (LLR / NPL ratio)
    aq = sub_df.dropna(subset=["llr_pct", "npl_pct"]).copy()
    if not aq.empty:
        aq["buffer_score"] = aq["llr_pct"] / aq["npl_pct"].clip(lower=0.1)
        w2 = aq.sort_values("buffer_score", ascending=False).iloc[0]
        with kcols[1]:
            render_kpi_card(
                "Vững nhất về Tài sản",
                f"{w2['ticker']} · LLR {float(w2['llr_pct']):.0f}%",
                f"NPL chỉ {float(w2['npl_pct']):.2f}%",
                neutral_delta=True,
                accent_color=DOMAIN_COLORS["P3"],
                help_text="Ngân hàng có tỷ lệ đệm dự phòng trên nợ xấu dày nhất trong nhóm so sánh.",
            )

    # 3. Valuation Winner (lowest OLS residual %)
    val_df = sub_df.dropna(subset=["ols_residual_pct"]).sort_values("ols_residual_pct", ascending=True)
    if not val_df.empty:
        w3 = val_df.iloc[0]
        ols_v = float(w3["ols_residual_pct"])
        with kcols[2]:
            render_kpi_card(
                "Định giá Hấp dẫn nhất (OLS)",
                f"{w3['ticker']} · {float(w3['pb_ratio']):.2f}x",
                f"Lệch OLS: {ols_v:+.1f}%",
                delta_val=ols_v,
                invert_color=True,
                accent_color=DOMAIN_COLORS["P3"],
                help_text="Ngân hàng có mức P/B thấp hơn nhiều nhất so với đường hồi quy P/B–ROE ngành.",
            )

    # 4. Cleanest PDF 2026 Winner
    with kcols[3]:
        if not pdf_available:
            render_kpi_card("Sạch nhất theo PDF 2026", "Từ 2026", "Kỳ lịch sử < 2026", neutral_delta=True, accent_color=DOMAIN_COLORS["P3"])
        else:
            med_tp_default = safe_float(sub_df["effective_corp_bond_to_loans_pct"].median(), 5.0) or 5.0
            clean_candidates = []
            for _, r in sub_df.iterrows():
                dq = str(r.get("effective_dq_status") or r.get("dq_status") or "NO_BCTC")
                if dq == "QUARANTINED":
                    continue
                g2 = safe_float(r.get("effective_group_2_ratio_pct"), 0.0)
                acc = safe_float(r.get("effective_accrued_interest_to_assets_pct"), 0.0)
                tp_raw = safe_float(r.get("effective_corp_bond_to_loans_pct"))
                # Never treat missing TPDN as 0.0% — apply sector median penalty & rank disclosed low-TPDN cleanly
                score = (g2 if g2 is not None else 0.0) + (acc if acc is not None else 0.0) + (tp_raw if tp_raw is not None else med_tp_default)
                clean_candidates.append((tp_raw is None, score, r["ticker"], g2, tp_raw, dq, r.get("effective_period")))
            if clean_candidates:
                clean_candidates.sort(key=lambda x: (x[0], x[1]))
                _, _, tk4, g2_4, tp_4, dq4, ep4 = clean_candidates[0]
                tp_str = f"TPDN: {tp_4:.1f}%" if tp_4 is not None else "TPDN: Chưa TM"
                dq4_lbl = format_pdf_note_label(dq4, ep4)
                render_kpi_card(
                    "Sạch nhất theo PDF 2026",
                    f"{tk4} · N2 {g2_4:.2f}%" if g2_4 is not None else tk4,
                    f"{tp_str} · {dq4_lbl}",
                    neutral_delta=True,
                    accent_color=DOMAIN_COLORS["P3"],
                    help_text="Ngân hàng có tổng phơi nhiễm rủi ro tiềm ẩn (đã công bố đầy đủ) trên Thuyết minh BCTC PDF thấp nhất.",
                )
            else:
                render_kpi_card("Sạch nhất theo PDF 2026", "Đang cập nhật", "Tất cả mã đang rà soát TM", neutral_delta=True, accent_color=DOMAIN_COLORS["P3"])


def _render_q3_1_rebased_price(tickers: List[str], window: str) -> None:
    mode = get_active_data_mode()
    df_px, stats_out = get_rebased_price_comparison(tuple(tickers), window, mode)

    def _body():
        if df_px.empty:
            st.info("Chưa có dữ liệu giá cho giai đoạn này.")
            return
        fig = go.Figure()
        for idx, tk in enumerate(tickers):
            if tk not in df_px.columns:
                continue
            st_info = stats_out.get(tk, {})
            fig.add_trace(
                go.Scatter(
                    x=df_px["trading_date"],
                    y=df_px[tk],
                    mode="lines",
                    name=f"{tk} ({st_info.get('cum_return_pct', 0):+.1f}%)",
                    line=dict(color=P3_PALETTE[idx % len(P3_PALETTE)], width=2.4),
                    hovertemplate=(
                        f"<b>{tk}</b> | %{{x|%d/%m/%Y}}<br>"
                        f"Chỉ số gốc 100: %{{y:.1f}}<br>"
                        f"Lũy kế cả kỳ: {st_info.get('cum_return_pct', 0):+.1f}% · Max DD: {st_info.get('max_drawdown_pct', 0):.1f}%<extra></extra>"
                    ),
                )
            )
        if "VNINDEX" in df_px.columns:
            vni_info = stats_out.get("VNINDEX", {})
            fig.add_trace(
                go.Scatter(
                    x=df_px["trading_date"],
                    y=df_px["VNINDEX"],
                    mode="lines",
                    name=f"VN-Index ({vni_info.get('cum_return_pct', 0):+.1f}%)",
                    line=dict(color="#64748B", width=1.6, dash="dash"),
                )
            )
        fig.add_hline(y=100.0, line_color="#CBD5E1", line_width=1)
        apply_plotly_layout(fig, height=275, margin=dict(l=42, r=14, t=22, b=30), show_legend=True)
        fig.update_yaxes(title_text="Mốc gốc = 100")
        st.plotly_chart(fig, use_container_width=True, key="p3_q31_rebased")

    render_chart_card(
        title="Từ đầu kỳ tới nay, 100 triệu vào ngân hàng nào sinh lời cao nhất? (Rebased = 100)",
        subtitle=f"Cửa sổ {window} · Đường xám nét đứt là VN-Index · Chú giải hiển thị % lũy kế cuối kỳ.",
        help_parts={
            "anatomy": (
                "Biểu đồ đường chuẩn hóa toàn bộ **2–4 ngân hàng đang chọn** và chỉ số **VN-Index** (nét đứt xám) "
                "cùng xuất phát tại **mốc 100** ở ngày đầu tiên của cửa sổ thời gian đang chọn (`1M / 3M / 6M / YTD / 1Y / 3Y`). "
                "Nhờ triệt tiêu sự chênh lệch thị giá tuyệt đối, khoảng cách giữa các đường phản ánh trực tiếp chênh lệch hiệu suất giá."
            ),
            "how_to_read": (
                "- **Đường màu cao nhất ở mép phải:** Mã đạt mức tăng giá lũy kế cao nhất trong khoảng thời gian đã chọn (số `%` lũy kế hiện ngay trong chú giải).\n"
                "- **Vượt trên đường xám VN-Index:** Cổ phiếu tăng mạnh hơn hoặc giảm ít hơn thị trường chung (**Alpha dương** so với VN-Index).\n"
                "- **Độ dốc & Độ biến động:** Quan sát các nhịp sụt sâu ở giữa kỳ để nhận diện mã giữ nhịp ổn định hay biến động biên độ lớn."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** Cổ phiếu vượt VN-Index trên $+5\\%\\text{–}10\\%$ qua khung `6M–1Y` thể hiện sức mạnh giá tương đối rõ rệt.\n"
                "- **Lưu ý dễ hiểu sai:** Đường giá trong kho đã điều chỉnh cho các đợt **chia cổ tức cổ phiếu / phát hành thưởng** (giá điều chỉnh), nhưng chuỗi so sánh giá **không tự cộng cổ tức tiền mặt** vào chỉ số giá thuần."
            ),
            "formula": (
                r"- **Chuỗi Rebased = 100:** $I_t = 100 \times \frac{\text{AdjClose}_t}{\text{AdjClose}_{t_0}}$ (tại ngày đầu kỳ $t_0$: $I_{t_0} = 100$)." + "\n"
                r"- **Lũy kế cuối kỳ (%):** $\text{Return}_{t_0 \to T} = I_T - 100$."
            ),
            "cross_check": (
                "Đối chiếu mã dẫn đầu về giá ở biểu đồ này với **Bảng đối đầu 14 chỉ tiêu** và **Định giá OLS** để kiểm tra xem tăng trưởng giá có đi kèm nền tảng ROE/tài sản tương ứng hay không."
            ),
        },
        render_body_fn=_body,
        key_prefix="q31",
    )


@st.fragment
def _render_q3_2_camels_fragment(sub_df: pd.DataFrame, tickers: List[str]) -> None:
    pillars = [
        ("camels_c", "C · Vốn"),
        ("camels_a", "A · Tài sản"),
        ("camels_m", "M · Quản trị"),
        ("camels_e", "E · Sinh lời"),
        ("camels_l", "L · Thanh khoản"),
        ("camels_s", "S · Nhạy cảm"),
    ]
    can_radar = len(tickers) == 2

    def _body():
        if can_radar:
            bm = st.segmented_control(
                "Dạng biểu đồ CAMELS",
                options=["Grouped Bar (2–4 NH)", "Radar 2 NH"],
                default="Grouped Bar (2–4 NH)",
                key="p3_q32_bm",
                label_visibility="collapsed",
            )
            use_radar = (bm == "Radar 2 NH")
        else:
            st.caption("🔒 Chế độ **Radar 2 NH** chỉ mở khi chọn đúng 2 ngân hàng (tránh chồng chéo đa giác 3–4 lớp).")
            use_radar = False

        fig = go.Figure()
        labels = [lbl for _, lbl in pillars]
        if use_radar:
            for idx, tk in enumerate(tickers):
                row = sub_df[sub_df["ticker"] == tk]
                if row.empty:
                    continue
                vals = [safe_float(row.iloc[0].get(col), 0.0) for col, _ in pillars]
                fig.add_trace(
                    go.Scatterpolar(
                        r=vals + [vals[0]],
                        theta=labels + [labels[0]],
                        fill="toself",
                        opacity=0.38,
                        name=tk,
                        line=dict(color=P3_PALETTE[idx % len(P3_PALETTE)], width=2),
                    )
                )
            fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100], tickfont=dict(size=9))))
            apply_plotly_layout(fig, height=255, margin=dict(l=36, r=36, t=26, b=24), show_legend=True)
        else:
            for idx, tk in enumerate(tickers):
                row = sub_df[sub_df["ticker"] == tk]
                if row.empty:
                    continue
                vals = [safe_float(row.iloc[0].get(col), 0.0) for col, _ in pillars]
                fig.add_trace(
                    go.Bar(
                        name=tk,
                        x=labels,
                        y=vals,
                        marker_color=P3_PALETTE[idx % len(P3_PALETTE)],
                        texttemplate="%{y:.0f}",
                        textposition="outside",
                    )
                )
            fig.update_layout(barmode="group")
            apply_plotly_layout(fig, height=255, margin=dict(l=34, r=12, t=24, b=28), show_legend=True)
            fig.update_yaxes(range=[0, 112], title_text="Phân vị 0–100")

        st.plotly_chart(fig, use_container_width=True, key=f"p3_q32_chart_{'rad' if use_radar else 'bar'}")

    render_chart_card(
        title="Mỗi ngân hàng đang mạnh và yếu ở trụ cột CAMELS nào? (Phân vị 0–100)",
        subtitle="Điểm chuẩn hóa phân vị trong 27 NH trên 6 trụ cột C–A–M–E–L–S.",
        help_parts={
            "anatomy": (
                "Biểu đồ chấm điểm sức khỏe theo khung chuẩn **CAMELS 6 trụ cột**: "
                "**C** (Vốn & đòn bẩy), **A** (Chất lượng tài sản), **M** (Quản trị & hiệu quả chi phí), "
                "**E** (Sinh lời), **L** (Thanh khoản & vốn rẻ), **S** (Độ nhạy rủi ro lãi suất/thị trường). "
                "Mỗi trụ cột quy về thang **phân vị 0–100** so với toàn bộ 27 ngân hàng cùng quý (`Radar` mở tự động khi chọn đúng 2 mã)."
            ),
            "how_to_read": (
                "- **Cột / đỉnh đa giác gần 100:** Ngân hàng nằm trong nhóm đầu ngành ở trụ cột đó.\n"
                "- **Trụ cột thụt sâu `< 25–30` điểm:** Điểm yếu tương đối cần kiểm tra nguyên nhân chi tiết (nợ xấu cao ở A, chi phí vận hành cao ở M, hoặc LDR căng thẳng ở L)."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** Một ngân hàng cân bằng thường duy trì $\\ge 4/6$ trụ cột trên mức trung vị `50` và không có trụ cột nào dưới `25` điểm.\n"
                "- **Lưu ý dễ hiểu sai:** Đây là điểm **xếp hạng tương đối (percentile rank)** trong 27 ngân hàng tại quý đang xem — tức là `80 điểm` phản ánh vị thế đứng trên 80% ngành cùng kỳ, không phải tỷ lệ `%` tuyệt đối."
            ),
            "formula": (
                r"- **Chuẩn hóa từng chỉ số thành phần (đã đảo dấu với chỉ số chi phí/rủi ro như NPL, CIR, LDR):** $p_{i,m} = \text{PercentRank}_{27\text{ NH}}(x_{i,m}) \times 100$." + "\n"
                r"- **Điểm mỗi trụ cột $k \in \{C, A, M, E, L, S\}$:** Trung bình cộng các chỉ số thành phần hợp lệ trong trụ cột $k$ (`NULL-safe`)."
            ),
            "cross_check": (
                "Chuyển xuống biểu đồ **Phong độ 35 quý** bên dưới để xem điểm mạnh/yếu trên CAMELS hiện tại là phong độ dài hạn hay biến động nhất thời."
            ),
        },
        render_body_fn=_body,
        key_prefix="q32",
    )


@st.fragment
def _render_q3_3_trajectory_fragment(tickers: List[str]) -> None:
    mode = get_active_data_mode()
    banks_df, med_df = get_multi_quarter_history(tuple(tickers), mode)
    metric_map = {
        "ROE (%)": ("roe_pct", "%"),
        "NIM (%)": ("nim_pct", "%"),
        "NPL (%)": ("npl_pct", "%"),
        "LLR (%)": ("llr_pct", "%"),
        "P/B (x)": ("pb_ratio", "x"),
    }

    def _body():
        chosen_lbl = st.segmented_control(
            "Chỉ tiêu 35Q",
            options=list(metric_map.keys()),
            default="ROE (%)",
            key="p3_q33_metric",
            label_visibility="collapsed",
        ) or "ROE (%)"
        col_name, unit = metric_map[chosen_lbl]

        if banks_df.empty:
            st.info("Chưa có dữ liệu chuỗi 35 quý.")
            return

        fig = go.Figure()
        if not med_df.empty and col_name in med_df.columns:
            fig.add_trace(
                go.Scatter(
                    x=med_df["quarter_label"],
                    y=med_df[col_name],
                    mode="lines",
                    name="Trung vị Ngành (27 NH)",
                    line=dict(color="#94A3B8", width=1.6, dash="dot"),
                )
            )
        for idx, tk in enumerate(tickers):
            sub_tk = banks_df[banks_df["ticker"] == tk].sort_values(["fiscal_year", "fiscal_quarter"])
            if sub_tk.empty:
                continue
            fig.add_trace(
                go.Scatter(
                    x=sub_tk["quarter_label"],
                    y=sub_tk[col_name],
                    mode="lines+markers",
                    name=tk,
                    line=dict(color=P3_PALETTE[idx % len(P3_PALETTE)], width=2.2),
                    marker=dict(size=4),
                    hovertemplate=f"<b>{tk}</b> | %{{x}}<br>{chosen_lbl}: %{{y:.2f}}{unit}<extra></extra>",
                )
            )
        apply_plotly_layout(fig, height=245, margin=dict(l=42, r=14, t=18, b=32), show_legend=True)
        fig.update_yaxes(title_text=chosen_lbl)
        st.plotly_chart(fig, use_container_width=True, key=f"p3_q33_{col_name}")

    render_chart_card(
        title="Phong độ tài chính 35 quý qua có bền vững hay chỉ đột biến 1 quý? (2018Q1–2026Q3)",
        subtitle="Đường xám chấm bi là Trung vị 27 NH qua từng quý · Chuyển đổi qua lại 5 chỉ tiêu cốt lõi.",
        help_parts={
            "anatomy": (
                "Biểu đồ đường chuỗi thời gian **35 quý liên tiếp (2018Q1–2026Q3)** cho phép chuyển đổi nhanh qua lại giữa **5 chỉ tiêu cốt lõi** "
                "(`ROE`, `NIM`, `NPL`, `LLR`, `P/B`), đặt các ngân hàng đang so sánh cạnh **đường Trung vị ngành (nét chấm xám)**."
            ),
            "how_to_read": (
                "- **Với `ROE`, `NIM`, `LLR` (càng cao càng thuận lợi):** Đường nằm ổn định phía trên đường Trung vị xám qua nhiều chu kỳ lãi suất (2020–2022–2024–2026) thể hiện lợi thế cấu trúc bền vững.\n"
                "- **Với `NPL` (càng thấp càng an toàn):** Đường nằm bền dưới đường Trung vị phản ánh kỷ luật tín dụng chặt chẽ qua các pha biến động kinh tế.\n"
                "- **Với `P/B`:** Cho biết thị trường đang định giá các mã này cao hơn hay thấp hơn mặt bằng chung so với chính quá khứ của chúng."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** Duy trì `NPL` trong vùng $1\\%\\text{–}2\\%$ xuyên suốt giai đoạn 2022–2026 và giữ `LLR` ổn định $\\ge 80\\%$ là dấu hiệu kiểm soát rủi ro tốt.\n"
                "- **Lưu ý dễ hiểu sai:** Đường **LLR tụt nhanh** nhiều quý liên tiếp có thể xuất phát từ hai nguyên nhân rất khác nhau: (1) xử lý/xóa nợ xấu bằng dự phòng (`write-off`), hoặc (2) nợ xấu phát sinh mới tăng nhanh hơn tốc độ trích lập."
            ),
            "formula": (
                r"- **Đường trung vị ngành quý $q$:** $\text{Med}_{q}(X) = \text{Median}_{i=1..27}(X_{i,q})$." + "\n"
                r"- **Chuỗi ROE & NIM:** Tính theo cửa sổ trượt 4 quý (`TTM`) tại từng mốc quý để khử tính mùa vụ."
            ),
            "cross_check": (
                "Lần lượt chuyển qua các tab `ROE` → `NPL` → `LLR` → `P/B` để quan sát xem chênh lệch định giá P/B hiện tại có tương xứng với quỹ đạo vận hành 8 năm hay không."
            ),
        },
        render_body_fn=_body,
        key_prefix="q33",
    )


def _render_q3_4_winner_matrix(sub_df: pd.DataFrame, tickers: List[str]) -> None:
    specs = [
        ("Định giá · P/B (x)", "pb_ratio", "x", False),
        ("Định giá · P/E (x)", "pe_ratio", "x", False),
        ("Định giá · Chênh lệch OLS (%)", "ols_residual_pct", "%", False),
        ("Sinh lời · ROE (%)", "roe_pct", "%", True),
        ("Sinh lời · ROA (%)", "roa_pct", "%", True),
        ("Sinh lời · NIM (%)", "nim_pct", "%", True),
        ("Hiệu quả · Chi phí/Thu nhập CIR (%)", "cir_pct", "%", False),
        ("Vốn rẻ · CASA (%)", "casa_pct", "%", True),
        ("Tài sản · Nợ xấu NPL (%)", "npl_pct", "%", False),
        ("Tài sản · Bao phủ LLR (%)", "llr_pct", "%", True),
        ("An toàn · Hệ số CAR (%)", "car_pct", "%", True),
        ("Thanh khoản · LDR giản đơn (%)", "ldr_pct", "%", False),
        ("Tăng trưởng · Tín dụng YoY (%)", "loan_growth_yoy", "%_dec", True),
        ("Tổng hợp · Điểm CAMELS (0–100)", "camels_composite", "", True),
    ]

    by_tk = {str(r["ticker"]): r for _, r in sub_df.iterrows()}
    win_counts = {tk: 0 for tk in tickers}
    table_rows = []
    winner_cells: List[Tuple[int, str]] = []

    for r_idx, (label, col, fmt, higher_better) in enumerate(specs):
        row_out: Dict[str, Any] = {"Chỉ tiêu": label}
        vals: Dict[str, Optional[float]] = {}
        for tk in tickers:
            rec = by_tk.get(tk)
            v = safe_float(rec.get(col)) if rec is not None else None
            if fmt == "%_dec" and v is not None:
                v = v * 100.0
            vals[tk] = v
            if v is None:
                row_out[tk] = "—"
            elif fmt == "x":
                row_out[tk] = f"{v:.2f}x"
            elif fmt in ("%", "%_dec"):
                row_out[tk] = f"{v:+.1f}%" if col == "ols_residual_pct" else f"{v:.2f}%"
            else:
                row_out[tk] = f"{v:.1f}"

        valid_pairs = [(tk, v) for tk, v in vals.items() if v is not None]
        if valid_pairs:
            win_tk, _ = (max if higher_better else min)(valid_pairs, key=lambda item: item[1])
            row_out["Winner"] = f"🏆 {win_tk}"
            win_counts[win_tk] += 1
            winner_cells.append((r_idx, win_tk))
        else:
            row_out["Winner"] = "—"
        table_rows.append(row_out)

    mat_df = pd.DataFrame(table_rows)

    def _style_winners(df: pd.DataFrame) -> pd.DataFrame:
        styles = pd.DataFrame("", index=df.index, columns=df.columns)
        for r_i, w_tk in winner_cells:
            if w_tk in styles.columns:
                styles.at[r_i, w_tk] = "background-color: #DCFCE7; color: #14532D; font-weight: 700;"
        styles["Winner"] = "font-weight: 700; color: #2C3E94;"
        return styles

    def _body():
        st.dataframe(mat_df.style.apply(_style_winners, axis=None), use_container_width=True, height=285, hide_index=True)
        score_str = " · ".join([f"**{tk}**: {win_counts[tk]}" for tk in tickers])
        st.caption(f"Tổng dòng dẫn đầu (14 chỉ tiêu): {score_str}")

    render_chart_card(
        title="Bảng đối đầu trực diện: Mã nào thắng ở nhiều chỉ tiêu nhất? (Tô xanh ô Thắng)",
        subtitle="Tự động đảo chiều đúng bản chất cho OLS Diff, CIR, NPL, LDR (thấp hơn = thắng).",
        help_parts={
            "anatomy": (
                "Bảng chấm đối đầu trực tiếp trên **14 chỉ tiêu tài chính & định giá cốt lõi** thuộc 6 nhóm: "
                "Định giá (`P/B`, `P/E`, `OLS Diff`), Sinh lời (`ROE`, `ROA`, `NIM`), Hiệu quả (`CIR`), "
                "Vốn rẻ (`CASA`), Chất lượng tài sản (`NPL`, `LLR`, `CAR`) và Thanh khoản/Tăng trưởng (`LDR`, `Loan Growth`, `CAMELS`). "
                "Ô nền xanh lá đánh dấu mã dẫn đầu ở từng dòng."
            ),
            "how_to_read": (
                "- Nhìn cột **Winner** và dòng tổng đếm ở chân bảng để thấy ngân hàng thắng ở nhiều chỉ tiêu nhất.\n"
                "- **Chú ý các chỉ tiêu đảo chiều:** Với `P/B`, `P/E`, `OLS Diff`, `CIR`, `NPL` và `LDR`, **giá trị thấp hơn** là bên thắng."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** Đánh giá cân bằng không chỉ dựa vào tổng số ô thắng (ví dụ thắng 9/14 nhưng thua sâu ở `NPL` hoặc `LLR` vẫn mang rủi ro bảng cân đối).\n"
                "- **Lưu ý dễ hiểu sai:** Cột `CAR` không phải ngân hàng nào cũng công bố theo quý trên BCTC công khai (giá trị `—` bị bỏ qua ở phép so dòng đó, chỉ so các mã có số liệu hợp lệ)."
            ),
            "formula": (
                r"- **Quy tắc chọn Winner dòng $r$:** $\arg\max_{tk} x_{tk,r}$ nếu chỉ số hướng dương (`ROE`, `NIM`, `CASA`, `LLR`, `CAR`, `CAMELS`), và $\arg\min_{tk} x_{tk,r}$ nếu chỉ số hướng âm (`P/B`, `P/E`, `OLS Diff`, `CIR`, `NPL`, `LDR`)."
            ),
            "cross_check": (
                "Đối chiếu kết quả BCTC ở bảng này với biểu đồ **Khoản mục Thuyết minh BCTC** ngay bên cạnh để kiểm tra thêm các rủi ro tiềm ẩn ngoài bảng cân đối chính."
            ),
        },
        render_body_fn=_body,
        key_prefix="q34",
    )


def _render_q3_5_pdf_risk_compare(sub_df: pd.DataFrame, tickers: List[str], pdf_available: bool) -> None:
    def _body():
        if not pdf_available:
            st.info("Kỳ đang xem thuộc giai đoạn trước 2026 — dữ liệu Thuyết minh BCTC hiện được trích từ 2026H1/2026Q3.")
            bcols = st.columns(len(tickers))
            for i, tk in enumerate(tickers):
                with bcols[i]:
                    if st.button(f"🔍 Chi tiết {tk}", use_container_width=True, key=f"p3_q35_hist_p6_{tk}"):
                        _go_to_p6(tk)
            return

        risk_cols = [
            ("effective_group_2_ratio_pct", "Nợ nhóm 2 (%)"),
            ("effective_accrued_interest_to_assets_pct", "Lãi dự thu/TTS (%)"),
            ("effective_corp_bond_to_loans_pct", "TPDN/Dư nợ (%)"),
            ("effective_re_lending_ratio_pct", "Cho vay BĐS/Dư nợ (%)"),
        ]
        by_tk = {str(r["ticker"]): r for _, r in sub_df.iterrows()}

        fig = go.Figure()
        max_x = 0.0
        for idx, tk in enumerate(tickers):
            rec = by_tk.get(tk, {})
            y_labels, x_vals, texts, hover_texts = [], [], [], []
            for col, lbl in risk_cols:
                v = safe_float(rec.get(col))
                y_labels.append(lbl)
                x_v = v if v is not None else 0.0
                max_x = max(max_x, x_v)
                x_vals.append(x_v)
                texts.append(f"{v:.2f}%" if v is not None else "—")
                hover_texts.append(f"{v:.2f}%" if v is not None else "Chưa thuyết minh")
            fig.add_trace(
                go.Bar(
                    name=tk,
                    y=y_labels,
                    x=x_vals,
                    orientation="h",
                    marker_color=P3_PALETTE[idx % len(P3_PALETTE)],
                    text=texts,
                    textposition="outside",
                    textfont=dict(size=10),
                    cliponaxis=False,
                    customdata=hover_texts,
                    hovertemplate="<b>%{fullData.name}</b> · %{y}<br>Giá trị: %{customdata}<extra></extra>",
                )
            )
        fig.update_layout(barmode="group", bargap=0.22, bargroupgap=0.08)
        apply_plotly_layout(fig, height=255, margin=dict(l=122, r=48, t=30, b=24), show_legend=True)
        fig.update_xaxes(title_text="% Rủi ro tiềm ẩn (Thanh ngắn = An toàn)", range=[0, max(max_x * 1.32, 5.0)])
        st.plotly_chart(fig, use_container_width=True, key="p3_q35_pdf_bars")

        mini_rows = []
        for tk in tickers:
            rec = by_tk.get(tk, {})
            raw_dq = str(rec.get("effective_dq_status") or rec.get("dq_status") or "NO_BCTC")
            ep = rec.get("effective_period") or "2026Q3"
            aud_raw = str(rec.get("auditor_firm") or "—")
            aud_clean = (
                aud_raw.replace("Công ty Trách nhiệm Hữu hạn ", "TNHH ")
                .replace("Công ty TNHH ", "TNHH ")
                .replace(" Việt Nam", "")
                .replace(" (Việt Nam)", "")
            )
            mini_rows.append(
                {
                    "Mã NH": tk,
                    "Kỳ hiệu lực": str(ep),
                    "Trạng thái TM": format_pdf_note_label(raw_dq, ep),
                    "Kiểm toán 6T": aud_clean[:26],
                }
            )
        st.dataframe(pd.DataFrame(mini_rows), use_container_width=True, height=150, hide_index=True)

        bcols = st.columns(len(tickers))
        for i, tk in enumerate(tickers):
            with bcols[i]:
                if st.button(f"🔍 Chi tiết {tk}", type="primary", use_container_width=True, key=f"p3_q35_goto_p6_{tk}"):
                    _go_to_p6(tk)

    render_chart_card(
        title="Đối chiếu các khoản mục rủi ro từ Thuyết minh BCTC (%)",
        subtitle="Thanh càng ngắn càng an toàn · Mục chưa công bố ký hiệu '—' trên trục (xem chi tiết khi rê chuột); nhấn nút để mở Chi tiết Ngân hàng.",
        help_parts={
            "anatomy": (
                "Biểu đồ thanh ngang so sánh **4 khoản mục tín dụng & trái phiếu tiềm ẩn rủi ro** trích trực tiếp từ file Thuyết minh BCTC PDF 2026: "
                "**Nợ nhóm 2** (nợ cần chú ý, sát ngưỡng nợ xấu), **Lãi dự thu/TTS** (lãi đã hạch toán nhưng chưa thu tiền), "
                "**TPDN/Dư nợ** và **Cho vay BĐS/Dư nợ**. Thanh càng ngắn cho thấy mức phơi nhiễm càng thấp."
            ),
            "how_to_read": (
                "- **Thanh ngắn nhất ở mỗi hàng:** Ngân hàng có tỷ trọng phơi nhiễm thấp hơn ở khoản mục tương ứng.\n"
                "- **Ký hiệu `—` (Chưa thuyết minh):** Ngân hàng không tách mục chi tiết đó trong file PDF kỳ hiện tại — hệ thống giữ nguyên khuyết dữ liệu, **không điền `0%` giả tạo**.\n"
                "- **Bảng `Trạng thái TM` bên dưới:** Hiển thị kỳ hiệu lực của thuyết minh (ví dụ `✓ Q3/2026`, `✓ Q3 (NH Mẹ)` hoặc `6T/2026 (Soát xét)`) và đơn vị kiểm toán."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** `Nợ nhóm 2 < 2.0%`, `Lãi dự thu/TTS < 1.5%`, `TPDN/Dư nợ < 5%`, tổng `TPDN + BĐS < 25%–30%` thuộc ngưỡng thận trọng.\n"
                "- **Lưu ý dễ hiểu sai:** Khi nhãn là `6T/2026 (Soát xét)`, số liệu được lấy từ BCTC bán niên đã kiểm toán soát xét (đã đối chiếu khớp 100%) do thuyết minh Q3 chưa tách đủ hoặc đang rà soát lại."
            ),
            "formula": (
                r"- **Nợ nhóm 2 (%):** $\frac{\text{Dư nợ Nhóm 2}}{\text{Tổng dư nợ cho vay KH}} \times 100\%$; **Lãi dự thu (%):** $\frac{\text{Lãi & phí phải thu}}{\text{Tổng tài sản}} \times 100\%$." + "\n"
                r"- **TPDN (%):** $\frac{\text{Trái phiếu doanh nghiệp}}{\text{Tổng dư nợ}} \times 100\%$; **BĐS (%):** $\frac{\text{Cho vay kinh doanh BĐS}}{\text{Tổng dư nợ}} \times 100\%$."
            ),
            "cross_check": (
                "Nhấp thẳng nút **🔍 Chi tiết** bên dưới từng mã để đọc số trang trích xuất PDF, công văn giải trình LNST và đối chiếu số dư nợ DB vs PDF."
            ),
        },
        render_body_fn=_body,
        key_prefix="q35",
    )


def render_p3() -> None:
    mode = get_active_data_mode()
    dim = load_dim_bank(mode)
    all_tickers = sorted(dim["ticker"].tolist()) if not dim.empty else ["VCB", "TCB", "MBB"]

    tickers, cur_q, window = _render_slicers(all_tickers)
    if len(tickers) < 2:
        st.info("Vui lòng chọn từ **2 đến 4 ngân hàng** ở thanh bên trên để bắt đầu so sánh đối đầu.")
        return

    yr, _ = parse_quarter_str(cur_q)
    pdf_available = yr >= 2026
    panel = get_quarter_panel(cur_q, mode)
    sub_df = panel[panel["ticker"].isin(tickers)].copy() if not panel.empty else pd.DataFrame()
    if sub_df.empty:
        st.warning(f"Chưa có dữ liệu kỳ {cur_q} cho nhóm ngân hàng đang chọn.")
        return

    _render_winner_kpis(sub_df, pdf_available)

    r1_l, r1_r = st.columns([0.50, 0.50])
    with r1_l:
        _render_q3_1_rebased_price(tickers, window)
    with r1_r:
        _render_q3_2_camels_fragment(sub_df, tickers)

    _render_q3_3_trajectory_fragment(tickers)

    r3_l, r3_r = st.columns([0.52, 0.48])
    with r3_l:
        _render_q3_4_winner_matrix(sub_df, tickers)
    with r3_r:
        _render_q3_5_pdf_risk_compare(sub_df, tickers, pdf_available)
