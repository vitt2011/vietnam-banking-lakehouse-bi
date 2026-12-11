"""P2 · Sàng lọc Đa tiêu chí & Rule-Pass Scorecard (No subjective weights, NULL-safe & Gordon Dialog)."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from apps.dashboard.components.chart_card import render_chart_card
from apps.dashboard.components.filters import render_active_filter_chips
from apps.dashboard.components.theme import (
    DOMAIN_COLORS,
    apply_plotly_layout,
    format_pdf_note_label,
    render_kpi_card,
)
from apps.dashboard.services.query_service import (
    TIER_SEGMENTS,
    get_active_data_mode,
    get_available_quarters,
    get_pb_history,
    get_quarter_panel,
    parse_quarter_str,
)
from apps.dashboard.services.rule_pass_engine import (
    PRESET_LABELS,
    STRATEGY_PRESETS,
    compute_gordon_sensitivity,
    evaluate_rule_pass,
    safe_float,
)


@st.dialog("🧮 Mô phỏng Độ nhạy Định giá Gordon Growth", width="large")
def _open_gordon_dialog(df_scored: pd.DataFrame) -> None:
    _render_gordon_dialog_body(df_scored)


@st.fragment
def _render_gordon_dialog_body(df_scored: pd.DataFrame) -> None:
    tickers = df_scored["ticker"].tolist() if not df_scored.empty else ["VCB"]
    default_tk = st.session_state.get("p2_gordon_ticker") or (tickers[0] if tickers else "VCB")
    if default_tk not in tickers:
        default_tk = tickers[0]

    c_top, c_help = st.columns([0.80, 0.20], vertical_alignment="top")
    with c_top:
        st.markdown("Kiểm tra $P/B_{fair} = \\frac{ROE - g}{K_e - g}$ theo kỳ vọng chi phí vốn $K_e$ và tăng trưởng dài hạn $g$.")
    with c_help:
        with st.popover("💡 Chi tiết", use_container_width=True):
            t_read, t_math = st.tabs(["📖 Cách đọc & Giải phẫu", "📐 Công thức & Quy ước"])
            with t_read:
                st.markdown(
                    "**1. Mục đích & Giải phẫu mô phỏng**  \n"
                    "Bảng ma trận kiểm tra mức **P/B hợp lý lý thuyết** theo mô hình Gordon Growth trên hai tham số giả định: "
                    "trục tung là **Chi phí vốn kỳ vọng ($K_e$)** và trục hoành là **Tăng trưởng dài hạn bền vững ($g$)**."
                )
                st.markdown(
                    "**2. Cách đọc từng vùng trên ma trận**  \n"
                    "- **Ô xanh (Chiết khấu dương):** Giá thị trường đang thấp hơn $\\text{P/B}_{\\text{fair}}$ ứng với cặp $(K_e, g)$ đó.\n"
                    "- **Ô đỏ/cam (Chiết khấu âm):** Thị trường đang trả P/B cao hơn mức lý thuyết tại cặp tham số tương ứng.\n"
                    "- **Giá trị `N/A`:** Xảy ra khi giả định tăng trưởng vượt hoặc bằng chi phí vốn ($g \\ge K_e$), hoặc $\\text{ROE} \\le g$."
                )
                st.markdown(
                    "**3. Ngưỡng tham chiếu VN & Lưu ý dễ hiểu sai**  \n"
                    "- Với cổ phiếu ngân hàng VN, chi phí vốn $K_e$ thường đặt quanh `13%–15%`; $g$ dài hạn thông thường `5%–7%` (không vượt tăng trưởng GDP danh nghĩa dài hạn).\n"
                    "- **Lưu ý:** Mô hình Gordon giả định ROE giữ ổn định vĩnh viễn nên **rất nhạy khi $K_e - g$ nhỏ**; chỉ dùng như phép kiểm tra độ nhạy giả định định giá."
                )
            with t_math:
                st.markdown(
                    "**1. Công thức & Quy ước tính trong hệ thống**  \n"
                    + r"- **P/B hợp lý Gordon:** $\text{P/B}_{\text{fair}} = \frac{\text{ROE} - g}{K_e - g}$ (với điều kiện $K_e > g$ và $\text{ROE} > g$)." + "\n"
                    + r"- **Biên chênh lệch so với thực tế:** $\text{Diff (\%)} = \left(\frac{\text{P/B}_{\text{hiện tại}}}{\text{P/B}_{\text{fair}}} - 1\right) \times 100\%$."
                )
                st.markdown(
                    "**2. Gợi ý đối chiếu chéo**  \n"
                    "So sánh cặp tham số $(K_e, g)$ tại đây với vị trí **OLS Residual** ở biểu đồ chính P/B vs ROE và biên độ phân vị **P10–P90 lịch sử**."
                )
            st.caption(
                "ℹ️ Nội dung chỉ nhằm giải thích cách đọc dữ liệu và công thức tính trong hệ thống, không phải khuyến nghị đầu tư."
            )

    c1, c2, c3 = st.columns([1.2, 1.4, 1.4])
    with c1:
        tk = st.selectbox("Ngân hàng mô phỏng", options=tickers, index=tickers.index(default_tk), key="gordon_tk_sel")
        st.session_state["p2_gordon_ticker"] = tk
    with c2:
        ke = st.slider("Chi phí vốn kỳ vọng Ke (%)", 10.0, 18.0, float(st.session_state.get("p2_gordon_ke", 14.0)), 0.5, key="gordon_ke_sl")
        st.session_state["p2_gordon_ke"] = ke
    with c3:
        max_g = min(9.0, ke - 1.5)
        cur_g = min(float(st.session_state.get("p2_gordon_g", 6.0)), max_g)
        g_val = st.slider("Tăng trưởng dài hạn g (%)", 3.0, max_g, cur_g, 0.5, key="gordon_g_sl")
        st.session_state["p2_gordon_g"] = g_val

    row = df_scored[df_scored["ticker"] == tk].iloc[0]
    roe_pct = safe_float(row.get("roe_pct"))
    actual_pb = safe_float(row.get("pb_ratio"))
    res = compute_gordon_sensitivity(roe_pct, actual_pb, ke, g_val)

    k1, k2, k3 = st.columns(3)
    with k1:
        pb_str = f"{actual_pb:.2f}x" if actual_pb is not None else "N/A"
        roe_sub = f"ROE hiện tại: {roe_pct:.1f}%" if roe_pct is not None else "Thiếu ROE"
        render_kpi_card(f"P/B Thực ({tk})", pb_str, roe_sub, neutral_delta=True, accent_color=DOMAIN_COLORS["P2"])
    with k2:
        fair_str = f"{res['fair_pb']:.2f}x" if res["fair_pb"] is not None else "N/A"
        render_kpi_card("P/B Gordon Fair", fair_str, res["na_reason"] or f"Ke={ke:.1f}% | g={g_val:.1f}%", neutral_delta=True, accent_color=DOMAIN_COLORS["P2"])
    with k3:
        mos = res["margin_of_safety_pct"]
        render_kpi_card(
            "Biên An toàn",
            f"{mos:+.1f}%" if mos is not None else "N/A",
            "Dương = Rẻ hơn Gordon" if mos is not None else (res["na_reason"] or "N/A"),
            delta_val=mos,
            accent_color=DOMAIN_COLORS["P2"],
        )

    # 5x5 Sensitivity Heatmap
    z_clean = [[v if v is not None else np.nan for v in zr] for zr in res["z_matrix"]]
    fig = go.Figure(
        go.Heatmap(
            z=z_clean,
            x=[f"g={gv:.1f}%" for gv in res["g_grid"]],
            y=[f"Ke={kv:.1f}%" for kv in res["ke_grid"]],
            text=res["text_matrix"],
            texttemplate="%{text}",
            colorscale=[[0.0, "#FEE2E2"], [0.5, "#FEF9C3"], [1.0, "#BBF7D0"]],
            zmid=actual_pb if actual_pb is not None else 1.2,
            showscale=False,
            hovertemplate="Ke=%{y} | g=%{x}<br>P/B Fair: %{text}<extra></extra>",
        )
    )
    apply_plotly_layout(fig, height=270, margin=dict(l=55, r=16, t=16, b=36), show_legend=False)
    st.plotly_chart(fig, use_container_width=True, key="p2_gordon_heatmap")


def _render_strategy_bar(fiscal_year: int) -> None:
    quarters = get_available_quarters(get_active_data_mode())
    cur_q = st.session_state.get("global_quarter", quarters[0])
    if cur_q not in quarters:
        cur_q = quarters[0]

    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([1.05, 2.7, 1.15, 1.15], vertical_alignment="bottom")
        with c1:
            q_sel = st.selectbox("Kỳ BCTC", options=quarters, index=quarters.index(cur_q), key="p2_q_select")
            if q_sel != cur_q:
                st.session_state["global_quarter"] = q_sel
                st.rerun()
        with c2:
            preset_keys = ["value_safe", "growth_quality", "deep_discount"]
            prev_ctrl = st.session_state.get("_p2_prev_preset_ctrl", "value_safe")
            if prev_ctrl not in preset_keys:
                prev_ctrl = "value_safe"
            chosen_preset = st.segmented_control(
                "Chiến lược Sàng lọc 1-Click",
                options=preset_keys,
                default=prev_ctrl,
                format_func=lambda k: PRESET_LABELS[k],
                key="p2_preset_ctrl",
            )
            if chosen_preset and chosen_preset != prev_ctrl:
                st.session_state["_p2_prev_preset_ctrl"] = chosen_preset
                st.session_state["p2_strategy_preset"] = chosen_preset
                st.session_state["p2_thresholds"] = dict(STRATEGY_PRESETS[chosen_preset])
                st.rerun()
            if st.session_state.get("p2_strategy_preset") == "custom":
                st.caption("⚙️ Đang áp dụng: **Ngưỡng Tùy chỉnh** (bấm Preset bên trên để khôi phục mặc định).")
        with c3:
            with st.popover("⚙️ Tùy chỉnh ngưỡng", use_container_width=True):
                th = dict(st.session_state.get("p2_thresholds", STRATEGY_PRESETS["value_safe"]))
                th["max_ols_residual"] = st.slider("R1: OLS Residual <= (%)", -30.0, 20.0, float(th["max_ols_residual"]), 1.0, key="p2_sl_r1")
                th["max_pb"] = st.slider("R2: P/B tối đa (x)", 0.8, 3.0, float(th["max_pb"]), 0.05, key="p2_sl_r2")
                th["min_roe"] = st.slider("R3: ROE tối thiểu (%)", 5.0, 25.0, float(th["min_roe"]), 0.5, key="p2_sl_r3")
                th["min_nim"] = st.slider("R4a: NIM tối thiểu (%)", 1.5, 5.0, float(th["min_nim"]), 0.1, key="p2_sl_r4a")
                th["min_casa"] = st.slider("R4b: hoặc CASA >= (%)", 5.0, 35.0, float(th["min_casa"]), 1.0, key="p2_sl_r4b")
                th["max_npl"] = st.slider("R5a: NPL tối đa (%)", 1.0, 5.0, float(th["max_npl"]), 0.1, key="p2_sl_r5a")
                th["min_llr"] = st.slider("R6: Bao phủ LLR >= (%)", 40.0, 150.0, float(th["min_llr"]), 5.0, key="p2_sl_r6")
                th["max_ldr"] = st.slider("R7a: LDR tối đa (%)", 80.0, 120.0, float(th["max_ldr"]), 1.0, key="p2_sl_r7a")
                if fiscal_year >= 2026:
                    th["max_g2"] = st.slider("R5b (PDF): Nợ nhóm 2 <= (%)", 1.0, 5.0, float(th["max_g2"]), 0.1, key="p2_sl_r5b")
                    th["max_accrued"] = st.slider("R7b (PDF): Lãi dự thu/TTS <= (%)", 0.8, 4.0, float(th["max_accrued"]), 0.1, key="p2_sl_r7b")
                    th["max_risk_expo"] = st.slider("R8 (PDF): TPDN + BĐS <= (%)", 10.0, 50.0, float(th["max_risk_expo"]), 1.0, key="p2_sl_r8")
                if st.button("Áp dụng ngưỡng", type="primary", use_container_width=True, key="p2_apply_custom_thresholds"):
                    st.session_state["p2_thresholds"] = th
                    st.session_state["p2_strategy_preset"] = "custom"
                    st.rerun()
        with c4:
            if st.button("🧮 Mô phỏng Gordon", use_container_width=True, key="p2_open_gordon_btn"):
                st.session_state["_p2_launch_gordon"] = True

    render_active_filter_chips(
        [("Vùng OLS", "p2_cross_quadrant"), ("Mã chọn", "p2_cross_ticker")],
        key_prefix="p2",
    )


def _render_p2_kpis(df_scored: pd.DataFrame, meta: dict) -> None:
    max_r = meta["max_rules"]
    pass_thresh = 6 if max_r == 8 else 5
    qualified = df_scored[df_scored["pass_count"] >= pass_thresh]
    cheap_ols = df_scored[df_scored["ols_residual_pct"].fillna(999.0) <= -10.0]
    med_pb_q = float(qualified["pb_ratio"].median()) if not qualified.empty else np.nan
    med_pb_all = float(df_scored["pb_ratio"].median()) if not df_scored.empty else 1.0
    pb_diff_pct = ((med_pb_q / med_pb_all - 1.0) * 100.0) if (not np.isnan(med_pb_q) and med_pb_all > 0) else None
    r2_val = float(df_scored["ols_r2_quarter"].dropna().iloc[0]) if df_scored["ols_r2_quarter"].notna().any() else 0.0

    kcols = st.columns(6)
    with kcols[0]:
        render_kpi_card(
            f"Ứng viên Đạt >= {pass_thresh}/{max_r}",
            f"{len(qualified)} / {len(df_scored)} NH",
            f"Tỷ lệ đạt: {len(qualified)/max(len(df_scored),1)*100:.0f}%",
            neutral_delta=True,
            alert_text="Ít ứng viên" if len(qualified) < 3 else None,
            help_text="Số ngân hàng đạt đa số tiêu chí theo bộ chiến lược đang chọn.",
            accent_color=DOMAIN_COLORS["P2"],
        )
    with kcols[1]:
        render_kpi_card(
            "NH Rẻ Theo OLS (<= -10%)",
            f"{len(cheap_ols)} / {len(df_scored)} NH",
            f"Chiếm {len(cheap_ols)/max(len(df_scored),1)*100:.0f}% ngành",
            neutral_delta=True,
            help_text="Số ngân hàng có P/B thực tế thấp hơn ít nhất 10% so với đường xu hướng P/B–ROE toàn ngành.",
            accent_color=DOMAIN_COLORS["P2"],
        )
    with kcols[2]:
        render_kpi_card(
            "P/B Trung vị Nhóm Đạt",
            f"{med_pb_q:.2f}x" if not np.isnan(med_pb_q) else "N/A",
            f"{pb_diff_pct:+.1f}% vs Trung vị ngành ({med_pb_all:.2f}x)" if pb_diff_pct is not None else "Không có mã đạt",
            delta_val=pb_diff_pct,
            invert_color=True,
            help_text="Mặt bằng giá P/B của nhóm cổ phiếu đạt chuẩn so với trung vị toàn ngành.",
            accent_color=DOMAIN_COLORS["P2"],
        )
    with kcols[3]:
        render_kpi_card(
            "Độ tin cậy OLS (R²)",
            f"{r2_val:.3f}",
            "Khớp nhóm vận hành chuẩn" if df_scored["is_ols_outlier"].any() else "Toàn mẫu",
            neutral_delta=True,
            alert_text="R² yếu" if r2_val < 0.15 else None,
            help_text="Tỷ lệ biến động P/B được giải thích bởi ROE (đã loại trừ ngoại lệ tái cơ cấu khỏi đường fit).",
            accent_color=DOMAIN_COLORS["P2"],
        )
    with kcols[4]:
        if meta["pdf_available"]:
            g2_vals = df_scored["effective_group_2_ratio_pct"].dropna()
            g2_mean = float(g2_vals.mean()) if not g2_vals.empty else 0.0
            render_kpi_card(
                "Nợ nhóm 2 TB (PDF)",
                f"{g2_mean:.2f}%",
                f"Đo trên {len(g2_vals)}/{len(df_scored)} NH có số",
                delta_val=g2_mean - 2.0,
                invert_color=True,
                alert_text="> 2.5%" if g2_mean > 2.5 else None,
                help_text="Nợ cần chú ý trích từ Thuyết minh PDF — chỉ báo sớm có thể chuyển thành nợ xấu kỳ sau.",
                accent_color=DOMAIN_COLORS["P2"],
            )
        else:
            render_kpi_card("Nợ nhóm 2 (PDF)", "Từ 2026", "Kỳ lịch sử < 2026", neutral_delta=True, accent_color=DOMAIN_COLORS["P2"])
    with kcols[5]:
        if meta["pdf_available"]:
            r8_fail = int((df_scored["rule_r8"] == False).sum())
            render_kpi_card(
                "NH Rủi ro PDF / BĐS-TPDN",
                f"{r8_fail} / {len(df_scored)} NH",
                "Vượt ngưỡng hoặc Quarantine",
                delta_val=float(r8_fail),
                invert_color=True,
                alert_text=f"{r8_fail} NH" if r8_fail >= 8 else None,
                help_text="Số ngân hàng có phơi nhiễm TPDN + BĐS đã công bố vượt ngưỡng hoặc hồ sơ Q3 đang bị cách ly.",
                accent_color=DOMAIN_COLORS["P2"],
            )
        else:
            render_kpi_card("Chế độ Rule Lịch sử", f"{max_r} Tiêu chí", "Không Look-Ahead PDF", neutral_delta=True, accent_color=DOMAIN_COLORS["P2"])


def _render_q2_1_ols_scatter(df_scored: pd.DataFrame) -> None:
    if df_scored.empty:
        return
    slope = float(df_scored["ols_slope_quarter"].dropna().iloc[0]) if df_scored["ols_slope_quarter"].notna().any() else 3.0
    intercept = float(df_scored["ols_intercept_quarter"].dropna().iloc[0]) if df_scored["ols_intercept_quarter"].notna().any() else 0.5
    r2 = float(df_scored["ols_r2_quarter"].dropna().iloc[0]) if df_scored["ols_r2_quarter"].notna().any() else 0.0
    n_in = int((~df_scored["is_ols_outlier"]).sum())

    def _body():
        x_line = np.linspace(max(0.0, float(df_scored["roe"].min()) - 0.01), float(df_scored["roe"].max()) + 0.01, 60)
        y_line = np.clip(intercept + slope * x_line, 0.30, None)

        q_colors = {
            "Rẻ + ROE Khỏe": "#0D6E5D",
            "Đắt + ROE Khỏe": "#475569",
            "Rẻ + ROE Yếu": "#D97706",
            "Đắt + ROE Yếu": "#DC2626",
        }
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=x_line * 100.0, y=y_line, mode="lines", name=f"Đường OLS ({n_in} NH chuẩn)",
                line=dict(color="#0F172A", width=2),
            )
        )
        fig.add_trace(
            go.Scatter(
                x=x_line * 100.0, y=y_line * 0.85, mode="lines", name="-15% Chiết khấu",
                line=dict(color="#0D6E5D", width=1, dash="dash"),
            )
        )
        fig.add_trace(
            go.Scatter(
                x=x_line * 100.0, y=y_line * 1.15, mode="lines", name="+15% Cao",
                line=dict(color="#DC2626", width=1, dash="dot"),
            )
        )

        # Inliers vs Restructuring outliers
        for quad, color in q_colors.items():
            sub_q = df_scored[(df_scored["quadrant"] == quad) & (~df_scored["is_ols_outlier"])]
            if sub_q.empty:
                continue
            fig.add_trace(
                go.Scatter(
                    x=sub_q["roe_pct"],
                    y=sub_q["pb_ratio"],
                    mode="markers+text",
                    name=quad,
                    text=sub_q["ticker"],
                    textposition="top center",
                    textfont=dict(size=9),
                    marker=dict(size=10, color=color, line=dict(width=1, color="#FFFFFF")),
                    customdata=np.stack([sub_q["ticker"], sub_q["quadrant"], sub_q["ols_predicted_pb"], sub_q["ols_residual_pct"], sub_q["score_label"]], axis=1),
                    hovertemplate="<b>%{customdata[0]}</b> (%{customdata[1]})<br>P/B thực: %{y:.2f}x | Fair OLS: %{customdata[2]:.2f}x<br>Chênh lệch: %{customdata[3]:+.1f}% | Đạt: %{customdata[4]}<extra></extra>",
                )
            )

        out_df = df_scored[df_scored["is_ols_outlier"]]
        if not out_df.empty:
            fig.add_trace(
                go.Scatter(
                    x=out_df["roe_pct"],
                    y=out_df["pb_ratio"],
                    mode="markers+text",
                    name="Ngoại lệ (Loại khỏi fit OLS)",
                    text=out_df["ticker"],
                    textposition="top center",
                    textfont=dict(size=9, color="#9333EA"),
                    marker=dict(size=11, symbol="diamond-open", color="#9333EA", line=dict(width=2, color="#9333EA")),
                    customdata=np.stack([out_df["ticker"], out_df["quadrant"], out_df["ols_outlier_reason"].fillna("Ngoại lệ"), out_df["score_label"]], axis=1),
                    hovertemplate="<b>%{customdata[0]} (Ngoại lệ OLS)</b><br>Lý do: %{customdata[2]}<br>P/B: %{y:.2f}x | ROE: %{x:.1f}% | Đạt: %{customdata[3]}<extra></extra>",
                )
            )

        apply_plotly_layout(fig, height=315, margin=dict(l=44, r=14, t=36, b=34), show_legend=True)
        fig.update_xaxes(title_text="ROE (%)")
        pb_max = float(df_scored["pb_ratio"].max()) if not df_scored.empty else 3.0
        pb_min = float(df_scored["pb_ratio"].min()) if not df_scored.empty else 0.4
        fig.update_yaxes(title_text="P/B Thực tế (x)", range=[max(0.0, pb_min - 0.15), pb_max + 0.35])

        event = st.plotly_chart(fig, use_container_width=True, on_select="rerun", selection_mode="points", key="p2_q21_master")
        pts = (event.selection or {}).get("points", []) if hasattr(event, "selection") else []
        picked = []
        for p in pts:
            cd = p.get("customdata")
            if isinstance(cd, (list, tuple)) and len(cd) >= 2:
                picked.append((str(cd[0]), str(cd[1])))
        sig = tuple(sorted(picked))
        if sig != st.session_state.get("_p2_q21_sig"):
            st.session_state["_p2_q21_sig"] = sig
            if len(sig) == 1:
                st.session_state["p2_cross_ticker"] = sig[0][0]
                st.session_state["p2_cross_quadrant"] = None
            elif len(sig) > 1:
                st.session_state["p2_cross_ticker"] = None
                st.session_state["p2_cross_quadrant"] = sig[0][1]
            else:
                st.session_state["p2_cross_ticker"] = None
                st.session_state["p2_cross_quadrant"] = None
            st.rerun()

    render_chart_card(
        title="Ngân hàng nào đang định giá rẻ so với khả năng sinh lời? (P/B vs ROE)",
        subtitle=f"Đường OLS khớp trên {n_in} NH vận hành chuẩn (R²={r2:.3f}); {len(df_scored)-n_in} NH tái cơ cấu/ROE<6% đánh dấu kim cương.",
        help_parts={
            "anatomy": (
                "Biểu đồ phân tán đối chiếu **P/B thực tế** (trục tung) với **ROE TTM** (trục hoành) cho 27 ngân hàng. "
                "**Đường thẳng hồi quy OLS** ước lượng mức P/B kỳ vọng ứng với từng mức ROE trên nhóm vận hành chuẩn (`Inlier`), "
                "còn **vùng màu mờ** là dải tin cậy thống kê; các ngân hàng tái cơ cấu hoặc $\\text{ROE} < 6\\%$ được đánh dấu kim cương (`Outlier`) và loại khỏi bước fit."
            ),
            "how_to_read": (
                "- **Nằm dưới đường OLS + bên phải (`ROE > 15%`, `OLS Diff < 0`):** Cổ phiếu đang giao dịch thấp hơn mức P/B mà khả năng sinh lời hiện tại ngụ ý theo tương quan chéo toàn ngành.\n"
                "- **Nằm trên đường OLS (`OLS Diff > 0`):** Thị trường đang định giá P/B cao hơn đường chuẩn ngành (thường phản ánh kỳ vọng tăng trưởng, chất lượng tài sản hoặc thanh khoản cao hơn).\n"
                "- **Góc Trái–Dưới (`P/B < 1.0x` nhưng `ROE < 10%`):** P/B thấp tương ứng với hiệu suất sinh lời thấp theo chính đường hồi quy."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** Hệ số xác định $R^2 > 0.45$ cho thấy ROE giải thích phần lớn chênh lệch P/B giữa các ngân hàng; vùng chiết khấu thường quan sát quanh `OLS Diff < -10%`.\n"
                "- **Lưu ý dễ hiểu sai:** Hồi quy cross-section bỏ qua chênh lệch rủi ro bảng cân đối (nợ xấu tiềm ẩn, dự phòng LLR, trái phiếu/BĐS). Vì vậy luôn kiểm tra kèm cột **Tài sản** và **Kỳ TM** ở bảng Scorecard kế bên."
            ),
            "formula": (
                r"- **Phương trình OLS (chỉ khớp trên nhóm chuẩn `ROE >= 6%` & không thuộc diện tái cơ cấu):** $\widehat{\text{P/B}}_i = \alpha + \beta \cdot \text{ROE}_i$." + "\n"
                r"- **Độ lệch định giá (`OLS Diff %`):** $\text{OLS Diff}_i = \left(\frac{\text{P/B}_i}{\widehat{\text{P/B}}_i} - 1\right) \times 100\%$." + "\n"
                r"- **Phân tách Outlier:** Loại bỏ khỏi bước ước lượng $\alpha, \beta$ để không làm nghiêng đường chuẩn, nhưng vẫn tính $\text{OLS Diff}$ tham chiếu."
            ),
            "cross_check": (
                "Nhấp chọn 1 điểm trên biểu đồ để lọc bảng **Scorecard** bên cạnh, sau đó kiểm tra định giá lịch sử **35 quý P10–P90** ngay bên dưới."
            ),
        },
        render_body_fn=_body,
        key_prefix="q21",
    )


def _render_q2_2_scorecard(df_detail: pd.DataFrame, meta: dict) -> None:
    def _body():
        if df_detail.empty:
            st.info("Không có ngân hàng nào khớp bộ lọc.")
            return

        disp = pd.DataFrame(
            {
                "Mã NH": df_detail["ticker"],
                "Đạt": df_detail["score_label"],
                "Định giá": df_detail["badge_valuation"],
                "Sinh lời": df_detail["badge_profit"],
                "Tài sản": df_detail["badge_asset"],
                "Thanh khoản & PDF": df_detail["badge_liquidity_pdf"],
                "OLS Diff": df_detail["ols_residual_pct"].round(1),
                "P/B": df_detail["pb_ratio"].round(2),
                "ROE": df_detail["roe_pct"].round(1),
                "NPL": df_detail["npl_pct"].round(2),
                "Nợ N2": df_detail["g2_display"],
                "TPDN+BĐS": df_detail["risk_expo_display"],
                "Kỳ TM": df_detail["dq_display"].map(format_pdf_note_label),
            }
        ).reset_index(drop=True)

        sel = st.dataframe(
            disp,
            use_container_width=True,
            height=265,
            hide_index=True,
            selection_mode="multi-row",
            on_select="rerun",
            key="p2_q22_scorecard",
            column_config={
                "OLS Diff": st.column_config.NumberColumn(format="%+.1f%%"),
                "P/B": st.column_config.NumberColumn(format="%.2fx"),
                "ROE": st.column_config.NumberColumn(format="%.1f%%"),
                "NPL": st.column_config.NumberColumn(format="%.2f%%"),
                "Kỳ TM": st.column_config.TextColumn(width=116),
            },
        )
        sel_rows = sel.selection.get("rows", []) if hasattr(sel, "selection") else []
        chosen_tks = [str(disp.iloc[i]["Mã NH"]) for i in sel_rows]

        b1, b2 = st.columns([1.2, 1.0])
        with b1:
            can_compare = 2 <= len(chosen_tks) <= 4
            if st.button(
                f"⚔️ So sánh {len(chosen_tks)} NH →" if chosen_tks else "⚔️ Chọn 2–4 NH để So sánh",
                disabled=not can_compare,
                type="primary",
                use_container_width=True,
                key="p2_push_p3",
            ):
                st.session_state["compare_tickers"] = chosen_tks
                st.session_state["active_page"] = "P3"
                st.rerun()
        with b2:
            can_360 = len(chosen_tks) == 1
            if st.button(
                f"🔍 Xem Chi tiết ({chosen_tks[0]})" if can_360 else "🔍 Chọn 1 NH Xem Chi tiết",
                disabled=not can_360,
                use_container_width=True,
                key="p2_push_p6",
            ):
                st.session_state["previous_page"] = "P2"
                st.session_state["drilldown_ticker"] = chosen_tks[0]
                st.session_state["active_page"] = "P6"
                st.rerun()

    render_chart_card(
        title="Ngân hàng nào vượt nhiều tiêu chí nhất mà không dính rủi ro ẩn?",
        subtitle=f"Đếm số tiêu chí đạt chuẩn (0–{meta['max_rules']}) · Chỉ tiêu chưa công bố trong Thuyết minh BCTC được ghi nhận 'Chưa thuyết minh'.",
        help_parts={
            "anatomy": (
                "Bảng **Rule-Pass Scorecard** đánh giá minh bạch theo từng tiêu chí nhị phân (**Đạt / Không đạt / Thiếu dữ liệu**) trên **4 trụ cột**: "
                "**Định giá**, **Sinh lời**, **Tài sản** và **Thanh khoản & PDF**. "
                "**Không gắn trọng số chủ quan** — mỗi chỉ tiêu vượt ngưỡng tính là 1 điểm và hiển thị rõ mẫu số khả dụng `k/m`."
            ),
            "how_to_read": (
                "- **Cột `Đạt` (`k/m`):** Ví dụ `6/7` nghĩa là trong 7 tiêu chí có dữ liệu hợp lệ, ngân hàng vượt qua 6 tiêu chí; nếu cột thuyết minh chưa công bố thì mẫu số `m` tự rút xuống (`NULL-safe`) thay vì đánh trượt oan.\n"
                "- **4 cột chấm màu:** `🟢` đạt chuẩn trụ cột, `🟡` đạt một phần hoặc có chỉ số cận biên, `🔴` vi phạm ngưỡng kiểm soát ở trụ cột đó.\n"
                "- **Nhãn `(H1)` ở `TPDN+BĐS` / `Nợ N2`:** Số liệu được bổ sung sạch từ báo cáo bán niên soát xét 6T khi Q3 chưa trình bày mục này."
            ),
            "thresholds_caveats": (
                "- **Bộ ngưỡng chuẩn (có thể chỉnh ở nút ⚙️ phía trên):** `P/B <= ngưỡng`, `OLS Diff <= 0%`, `ROE >= 15%`, `NIM >= 3.2%`, `NPL <= 2.0%`, `LLR >= 80%`, `LDR <= 85%`, `CAR >= 10.5%`.\n"
                "- **Lưu ý dễ hiểu sai:** Một mã đạt `4/4` do bị thiếu thuyết minh PDF có độ tin cậy phủ tiêu chí khác với mã đạt `7/8`; luôn nhìn đồng thời cả tử số lẫn mẫu số và cột `Kỳ TM`."
            ),
            "formula": (
                r"- **Điểm Đạt:** $\text{Pass Score} = \sum_{j \in \text{Valid}} \mathbb{1}\{\text{Rule}_j\text{ đạt}\}$ trên tổng số $m = \lvert \text{Valid} \rvert \le 8$." + "\n"
                r"- **Tỷ trọng TPDN+BĐS:** $\text{Risk Expo (\%)} = \frac{\text{Trái phiếu DN} + \text{Dư nợ BĐS}}{\text{Tổng dư nợ cho vay KH}} \times 100\%$."
            ),
            "cross_check": (
                "Tích chọn **2–4 ngân hàng** ngay trong bảng để bấm **⚔️ So sánh**, hoặc chọn **1 ngân hàng** để mở **Chi tiết Ngân hàng** xem chi tiết từng thuyết minh."
            ),
        },
        render_body_fn=_body,
        key_prefix="q22",
    )


@st.fragment
def _render_q2_3_fragment(df_scored: pd.DataFrame) -> None:
    def _body():
        c_bm, c_tk = st.columns([2.2, 1.0], vertical_alignment="center")
        with c_bm:
            bm = st.segmented_control(
                "Góc nhìn",
                options=["Xếp hạng Độ Rẻ/Đắt OLS 27 NH", "Quỹ đạo P/B 35 Quý & Dải P10–P90"],
                default="Xếp hạng Độ Rẻ/Đắt OLS 27 NH",
                key="p2_q23_bookmark",
                label_visibility="collapsed",
            )
        tickers = df_scored["ticker"].tolist() if not df_scored.empty else ["MBB"]
        default_tk = st.session_state.get("p2_cross_ticker") or (tickers[0] if tickers else "MBB")
        if default_tk not in tickers:
            default_tk = tickers[0]

        if (bm or "").startswith("Xếp hạng"):
            sub = df_scored.dropna(subset=["ols_residual_pct"]).sort_values("ols_residual_pct", ascending=True)
            colors = ["#0D6E5D" if v <= 0 else "#DC2626" for v in sub["ols_residual_pct"]]
            fig = go.Figure(
                go.Bar(
                    x=sub["ticker"], y=sub["ols_residual_pct"], marker_color=colors,
                    texttemplate="%{y:+.0f}%", textposition="outside",
                    hovertemplate="<b>%{x}</b><br>Chênh lệch OLS: %{y:+.1f}%<extra></extra>",
                )
            )
            fig.add_hline(y=0, line_color="#0F172A", line_width=1)
            apply_plotly_layout(fig, height=245, margin=dict(l=38, r=12, t=12, b=30), show_legend=False)
            fig.update_yaxes(title_text="% Lệch OLS")
            st.plotly_chart(fig, use_container_width=True, key="p2_q23_ols_bar")
        else:
            with c_tk:
                tk_hist = st.selectbox("Mã xem lịch sử 35Q", options=tickers, index=tickers.index(default_tk), key="p2_q23_tk", label_visibility="collapsed")
            hdf = get_pb_history(tk_hist, get_active_data_mode())
            if hdf.empty:
                st.info("Chưa có chuỗi P/B lịch sử.")
                return
            fig = go.Figure()
            if "p90" in hdf.columns:
                fig.add_hrect(y0=float(hdf["p10"].iloc[0]), y1=float(hdf["p25"].iloc[0]), fillcolor="#DCFCE7", opacity=0.45, line_width=0, annotation_text="Vùng Rẻ P10–P25", annotation_position="top left")
                fig.add_hrect(y0=float(hdf["p75"].iloc[0]), y1=float(hdf["p90"].iloc[0]), fillcolor="#FEE2E2", opacity=0.35, line_width=0, annotation_text="Vùng Đắt P75–P90", annotation_position="top left")
                fig.add_hline(y=float(hdf["p50"].iloc[0]), line_dash="dash", line_color="#64748B")
            fig.add_trace(
                go.Scatter(
                    x=hdf["quarter_label"], y=hdf["pb_ratio"], mode="lines+markers",
                    name=f"P/B {tk_hist}", line=dict(color="#0D6E5D", width=2.5),
                    hovertemplate="Kỳ %{x}<br>P/B: %{y:.2f}x<extra></extra>",
                )
            )
            apply_plotly_layout(fig, height=245, margin=dict(l=42, r=12, t=14, b=34), show_legend=False)
            fig.update_yaxes(title_text="P/B (x)")
            st.plotly_chart(fig, use_container_width=True, key="p2_q23_pb_hist")

    render_chart_card(
        title="Cổ phiếu đang nằm ở đâu trong chu kỳ định giá lịch sử & mức chiết khấu từng mã?",
        subtitle="Bookmark 1: Xếp hạng đắt/rẻ tương đối 27 NH · Bookmark 2: So với dải lịch sử P10–P90 trong 35 quý.",
        help_parts={
            "anatomy": (
                "Thẻ gồm **2 góc nhìn định giá bổ sung cho nhau**: "
                "**Tab 1 (`Xếp hạng Độ Rẻ/Đắt OLS 27 NH`)** sắp xếp 27 ngân hàng theo phần dư `OLS Diff (%)` tại quý đang chọn; "
                "**Tab 2 (`Quỹ đạo P/B 35 Quý & Dải P10–P90`)** đặt đường P/B theo thời gian của 1 ngân hàng trên nền các dải phân vị lịch sử gần 9 năm của chính ngân hàng đó."
            ),
            "how_to_read": (
                "- **Tab 1:** Thanh màu xanh hướng xuống dưới `0%` là chiết khấu so với đường chuẩn P/B–ROE; thanh đỏ hướng lên trên `0%` là định giá cao hơn đường chuẩn.\n"
                "- **Tab 2:** Khi đường P/B đi vào dải xanh dưới `P25` hoặc chạm `P10`, cổ phiếu đang giao dịch ở vùng định giá thấp hơn $75\\%\\text{–}90\\%$ lịch sử 35 quý của chính nó; ngược lại gần `P75–P90` là vùng định giá cao lịch sử."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** Chiết khấu chéo `OLS Diff < -12%` kèm vị thế lịch sử dưới `P25` cho thấy đồng thuận giữa định giá tương đối và chu kỳ lịch sử.\n"
                "- **Lưu ý dễ hiểu sai:** Dải `P10–P90` phản ánh phân bố trong quá khứ; nếu cấu trúc ROE của ngân hàng dịch chuyển xuống một mặt bằng mới kéo dài (ví dụ suy giảm chất lượng tài sản), mức `P25` cũ có thể không còn đóng vai trò hỗ trợ tương đương."
            ),
            "formula": (
                r"- **Độ lệch OLS (Tab 1):** $\text{OLS Diff}_i = \left(\frac{\text{P/B}_i}{\widehat{\text{P/B}}_i} - 1\right) \times 100\%$." + "\n"
                r"- **Phân vị lịch sử (Tab 2):** $P_q = \text{Quantile}_q(\{\text{P/B}_{t}\}_{t=1}^{35})$ với $q \in \{10, 25, 50, 75, 90\}$ tính trên chuỗi quý của mã được chọn."
            ),
            "cross_check": (
                "Mở hộp thoại **🧮 Mô phỏng Gordon** ở thanh chiến lược phía trên để đối chiếu mức P/B lịch sử với độ nhạy giả định $(K_e, g)$."
            ),
        },
        render_body_fn=_body,
        key_prefix="q23",
    )


def render_p2() -> None:
    mode = get_active_data_mode()
    cur_q = st.session_state.get("global_quarter", "2026Q3")
    yr, _ = parse_quarter_str(cur_q)

    _render_strategy_bar(yr)

    df_all = get_quarter_panel(cur_q, mode)
    tiers = st.session_state.get("global_tier_filter", TIER_SEGMENTS)
    df_scope = df_all[df_all["tier_segment"].isin(tiers)].copy() if not df_all.empty else df_all

    thresholds = st.session_state.get("p2_thresholds", STRATEGY_PRESETS["value_safe"])
    df_scored, meta = evaluate_rule_pass(df_scope, thresholds, yr)

    if meta.get("historical_note"):
        st.info(f"ℹ️ {meta['historical_note']}")

    if st.session_state.pop("_p2_launch_gordon", False):
        _open_gordon_dialog(df_scored)

    _render_p2_kpis(df_scored, meta)

    df_detail = df_scored.copy()
    c_quad: Optional[str] = st.session_state.get("p2_cross_quadrant")
    c_tk: Optional[str] = st.session_state.get("p2_cross_ticker")
    if c_tk:
        df_detail = df_detail[df_detail["ticker"] == c_tk]
    elif c_quad:
        df_detail = df_detail[df_detail["quadrant"] == c_quad]

    r1_l, r1_r = st.columns([0.45, 0.55])
    with r1_l:
        _render_q2_1_ols_scatter(df_scored)
    with r1_r:
        _render_q2_2_scorecard(df_detail, meta)

    _render_q2_3_fragment(df_scored)
