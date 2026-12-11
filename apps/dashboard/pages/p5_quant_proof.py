"""P5 · Kiểm chứng Định lượng & Mô hình Thực nghiệm (FDR-BH Funnel & Backtest 35Q ngoài mẫu)."""

from __future__ import annotations

from typing import Any, Dict, List

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from apps.dashboard.components.chart_card import render_chart_card
from apps.dashboard.components.theme import (
    COLOR_DOWN,
    COLOR_UP,
    DOMAIN_COLORS,
    apply_plotly_layout,
    render_kpi_card,
)
from apps.dashboard.services.quant_loader import (
    load_comovement,
    load_event_study,
    load_macro_lag,
    load_oos_backtest,
    load_quant_funnel,
)
from apps.dashboard.services.rule_pass_engine import safe_float

MODEL_LABELS = {
    "macro_lag": "1. Vĩ mô Trễ (Lead-Lag)",
    "oos_backtest": "2. Backtest 35 Quý (OOS)",
    "event_comovement": "3. Sự kiện Cổ tức & Đồng vận",
}


def _render_kpis(
    funnel: Dict[str, Any],
    macro_lag: Dict[str, Any],
    backtest: Dict[str, Any],
    event_data: Dict[str, Any],
) -> None:
    fmeta = funnel.get("metadata", {})
    tot_h = int(fmeta.get("total_hypotheses", 0))
    pass_h = int(fmeta.get("passed_count", 0))

    ms = backtest.get("metrics_summary", {})
    m1 = ms.get("p2_rule_pass_1q", {})
    ex_cagr = safe_float(m1.get("excess_cagr_vs_vnfin_pct"))
    sharpe = safe_float(m1.get("sharpe_ratio"))

    ev_rows = event_data.get("windows_summary", [])
    ev_stock_20 = next((r for r in ev_rows if r.get("event_code") == "STOCK" and r.get("window") == "[-10, +20]"), {})
    caar_val = safe_float(ev_stock_20.get("mean_car_pct"))
    caar_q = safe_float(ev_stock_20.get("p_value_fdr_bh"))

    strong = (macro_lag.get("metadata") or {}).get("strongest_significant") or {}
    raw_lbl = str(strong.get("label") or strong.get("variable") or "Không có").replace(" (%)", "")
    if raw_lbl.startswith("Chỉ số "):
        raw_lbl = raw_lbl[len("Chỉ số "):]
    lag_txt = str(strong.get("lag") or "").strip()
    strong_lbl = f"{raw_lbl} ({lag_txt})" if (strong and lag_txt) else (raw_lbl if strong else "Không có đạt")
    strong_t = safe_float(strong.get("t_stat"))
    strong_q = safe_float(strong.get("fdr_q_value"))

    kcols = st.columns(6)
    with kcols[0]:
        render_kpi_card("Giả thuyết Kiểm định", f"{tot_h} giả thuyết", "Gom cả 3 mô hình + OLS", neutral_delta=True, accent_color=DOMAIN_COLORS["P5"])
    with kcols[1]:
        render_kpi_card("Đạt chuẩn (FDR < 10%)", f"{pass_h} / {tot_h} PASSED", f"{tot_h - pass_h} bị bác bỏ (REJECTED)", neutral_delta=True, alert_text="0 đạt" if pass_h == 0 else None, accent_color=DOMAIN_COLORS["P5"])
    with kcols[2]:
        render_kpi_card("Vượt trội Backtest 35Q", f"{ex_cagr:+.2f}%/năm" if ex_cagr is not None else "—", f"Bộ lọc 1Q {m1.get('cagr_pct', 0)}% vs VNFIN", delta_val=ex_cagr, accent_color=DOMAIN_COLORS["P5"])
    with kcols[3]:
        render_kpi_card("Sharpe Ngoài mẫu (1Q)", f"{sharpe:.3f}" if sharpe is not None else "—", f"Max DD: {m1.get('max_drawdown_pct', 0):.1f}%", neutral_delta=True, alert_text="< 0.50" if (sharpe is not None and sharpe < 0.5) else None, accent_color=DOMAIN_COLORS["P5"])
    with kcols[4]:
        render_kpi_card("CAAR Cổ tức CP [-10,+20]", f"{caar_val:+.2f}%" if caar_val is not None else "—", f"FDR q={caar_q:.4f}" if caar_q is not None else "—", delta_val=caar_val, accent_color=DOMAIN_COLORS["P5"])
    with kcols[5]:
        render_kpi_card("Biến Vĩ mô Mạnh nhất", strong_lbl, f"t={strong_t:+.2f} | q={strong_q:.4f}" if strong_t is not None else "Không đạt FDR 10%", neutral_delta=True, accent_color=DOMAIN_COLORS["P5"])


def _render_q5_0_funnel_table(funnel: Dict[str, Any]) -> None:
    hyps = funnel.get("hypotheses", [])

    def _body():
        if not hyps:
            st.warning("Chưa có dữ liệu giả thuyết trong `quant_funnel_summary.json`.")
            return

        disp = pd.DataFrame(
            [
                {
                    "Mã": h["hypothesis_id"],
                    "Nhóm Mô hình": (
                        str(h["model_label"])
                        .replace(" (Q5.1)", "")
                        .replace(" (Q5.2)", "")
                        .replace(" (Q5.3)", "")
                    ),
                    "Phát biểu Giả thuyết": h["statement"],
                    "Thống kê Kiểm định": h["metric_label"],
                    "Raw p": round(float(h["p_value_raw"]), 4),
                    "FDR q": round(float(h["fdr_q_value"]), 4),
                    "Kết luận": "🟢 PASSED" if h["verdict"] == "PASSED" else "🔴 REJECTED",
                    "Ý nghĩa Thực tế": h["practical_takeaway"],
                    "_target": h["target_model"],
                }
                for h in hyps
            ]
        )

        event = st.dataframe(
            disp.drop(columns=["_target"]),
            use_container_width=True,
            height=245,
            hide_index=True,
            selection_mode="single-row",
            on_select="rerun",
            key="p5_q50_funnel",
            column_config={
                "Raw p": st.column_config.NumberColumn(format="%.4f"),
                "FDR q": st.column_config.NumberColumn(format="%.4f"),
            },
        )
        sel_rows = event.selection.get("rows", []) if hasattr(event, "selection") else []
        sig = tuple(sel_rows)
        if sig != st.session_state.get("_p5_q50_sig"):
            st.session_state["_p5_q50_sig"] = sig
            if sel_rows:
                target = str(disp.iloc[sel_rows[0]]["_target"])
                st.session_state["p5_active_model"] = target
                st.session_state["p5_model_switcher"] = target
                st.rerun()

    render_chart_card(
        title=f"Phễu Kiểm chứng {len(hyps)} Giả thuyết Đầu tư: Đạt chuẩn (PASSED) vs Bị bác bỏ (REJECTED)",
        subtitle="Tổng hợp đầy đủ các giả thuyết đạt chuẩn (PASSED) và bị bác bỏ (REJECTED) theo kiểm định đa giả thuyết FDR-BH (q < 0.10) · Nhấp 1 dòng để xem mô hình tương ứng.",
        help_parts={
            "anatomy": (
                "Bảng tổng hợp toàn bộ **các giả thuyết định lượng** chạy trên dữ liệu lịch sử (vĩ mô trễ, backtest 35 quý ngoài mẫu, "
                "định giá hồi quy OLS và phản ứng cổ tức Event Study), hiệu chỉnh sai số đa kiểm định theo phương pháp **Benjamini-Hochberg (`FDR-BH`)**."
            ),
            "how_to_read": (
                "- **Nhãn `🟢 PASSED` (`FDR q < 0.10`):** Giả thuyết có bằng chứng thống kê phân biệt được với nhiễu ngẫu nhiên sau khi đã phạt số lượng phép thử.\n"
                "- **Nhãn `🔴 REJECTED`:** Chưa đủ bằng chứng thống kê ngoài mức ngẫu nhiên khi kiểm định chặt trên mẫu lịch sử.\n"
                "- **Tương tác:** Nhấp 1 dòng trong bảng để chuyển nhanh tới biểu đồ chi tiết của mô hình tương ứng bên dưới."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu thống kê:** `q < 0.05` là ngưỡng bằng chứng chặt; `q < 0.10` là ngưỡng tham khảo thực nghiệm khi kiểm định đồng thời nhiều biến.\n"
                "- **Lưu ý dễ hiểu sai:** Khác với $p$-value đơn lẻ dễ xuất hiện ngẫu nhiên khi thử hàng chục biến cùng lúc (`p-hacking`), `FDR q-value` kiểm soát **tỷ lệ phát hiện sai kỳ vọng** trên toàn bộ họ giả thuyết."
            ),
            "formula": (
                r"- **Hiệu chỉnh Benjamini–Hochberg (trên $m$ giả thuyết sắp xếp theo $p_{(1)} \le \dots \le p_{(m)}$):** "
                r"$q_{(i)} = \min_{k \ge i} \min\!\left(1,\, \frac{m \cdot p_{(k)}}{k}\right)$." + "\n"
                r"- **Điều kiện `PASSED`:** $q < 0.10$ kết hợp đúng dấu kinh tế / hiệu quả vượt chuẩn của mô hình."
            ),
            "cross_check": (
                "Nhấp chọn từng dòng giả thuyết trong bảng này để đối chiếu chi tiết tại **3 mô hình định lượng** ngay bên dưới."
            ),
        },
        render_body_fn=_body,
        key_prefix="q50",
    )


def _render_q5_1_macro_lag(macro_lag: Dict[str, Any]) -> None:
    mat = macro_lag.get("heatmap_matrix", [])
    forest = macro_lag.get("forest_plot", [])
    lag_cols = macro_lag.get("metadata", {}).get("lag_columns", ["1D", "3D", "5D", "1W", "2W", "4W"])

    def _body():
        c_l, c_r = st.columns([0.55, 0.45])
        with c_l:
            y_lbls = [row["label"] for row in mat]
            z_vals, txt_vals = [], []
            for row in mat:
                zr, tr = [], []
                for lg in lag_cols:
                    cell = (row.get("cells") or {}).get(lg)
                    if cell:
                        t_v = float(cell["t_stat"])
                        star = "*" if cell.get("significant_fdr_10pct") else ""
                        zr.append(t_v)
                        tr.append(f"{t_v:+.2f}{star}")
                    else:
                        zr.append(0.0)
                        tr.append("—")
                z_vals.append(zr)
                txt_vals.append(tr)

            fig_h = go.Figure(
                go.Heatmap(
                    z=z_vals,
                    x=lag_cols,
                    y=y_lbls,
                    text=txt_vals,
                    texttemplate="%{text}",
                    colorscale=[[0.0, "#DC2626"], [0.5, "#F8FAFC"], [1.0, "#0D6E5D"]],
                    zmid=0.0,
                    showscale=False,
                    hovertemplate="%{y} | Độ trễ %{x}<br>HAC t-stat: %{text}<extra></extra>",
                )
            )
            apply_plotly_layout(fig_h, height=300, margin=dict(l=145, r=12, t=22, b=30), show_legend=False)
            fig_h.update_xaxes(title_text="Độ trễ thời gian (* = Đạt FDR < 10%)")
            st.plotly_chart(fig_h, use_container_width=True, key="p5_q51_heatmap")

        with c_r:
            if not forest:
                st.info("Chưa có dữ liệu Forest Plot.")
                return
            fdf = pd.DataFrame(forest).sort_values("beta")
            err_plus = (fdf["ci_high_95"] - fdf["beta"]).tolist()
            err_minus = (fdf["beta"] - fdf["ci_low_95"]).tolist()
            colors = [DOMAIN_COLORS["P5"] if s else "#64748B" for s in fdf["significant_fdr_10pct"]]
            fig_f = go.Figure(
                go.Scatter(
                    x=fdf["beta"],
                    y=[f"{r['label']} ({r['best_lag']})" for _, r in fdf.iterrows()],
                    mode="markers",
                    marker=dict(size=9, color=colors),
                    error_x=dict(type="data", symmetric=False, array=err_plus, arrayminus=err_minus, color="#475569", thickness=1.5),
                    hovertemplate="<b>%{y}</b><br>Beta (1 SD shock): %{x:+.3f}%<extra></extra>",
                )
            )
            fig_f.add_vline(x=0.0, line_dash="dash", line_color="#DC2626", line_width=1.3)
            apply_plotly_layout(fig_f, height=300, margin=dict(l=155, r=14, t=22, b=30), show_legend=False)
            fig_f.update_xaxes(title_text="Beta ± 95% CI (% lợi suất NH / 1 SD vĩ mô)")
            st.plotly_chart(fig_f, use_container_width=True, key="p5_q51_forest")

    render_chart_card(
        title="Mô hình 1 · Biến số vĩ mô nào thực sự đi trước giá ngân hàng? (HAC Lead-Lag)",
        subtitle="Ước lượng OLS Newey-West HAC trên chuỗi USD/VND đã làm sạch + 6 biến đối chứng quốc tế & nội địa.",
        help_parts={
            "anatomy": (
                "Khung phân tích gồm **2 biểu đồ song song**: "
                "**Bên trái (Heatmap `t-stat`):** Thử **7 biến vĩ mô** (`USD/VND`, `Lãi suất SBV`, `VNREAL`, `DXY`, `US10Y`, `Giá dầu`, `Vàng`) "
                "tại **6 độ trễ (`1D → 4W`) = 42 cặp kiểm định**; dấu `*` đánh dấu ô đạt `FDR q < 0.10`. "
                "**Bên phải (Forest Plot `Beta ± 95% CI`):** Biểu diễn độ lớn tác động và khoảng tin cậy `95%` tại độ trễ mạnh nhất của từng biến."
            ),
            "how_to_read": (
                "- **Heatmap trái:** Ô xanh đậm (`t > 0`) biểu thị cú sốc dương của biến vĩ mô đi trước lợi suất dương; ô đỏ đậm (`t < 0`) biểu thị tác động ngược chiều; chỉ các ô có `*` vượt qua kiểm soát đa giả thuyết.\n"
                "- **Forest Plot phải:** Nếu thanh sai số `95% CI` **không cắt qua vạch đỏ thẳng đứng tại `0`** thì tác động mới khác `0` về mặt thống kê."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu thống kê:** `FDR q < 0.10` và khoảng tin cậy `95% CI` nằm hoàn toàn một phía của vạch `0`.\n"
                "- **Lưu ý dễ hiểu sai:** Phép kiểm định đo quan hệ **đi trước (predictive lead-lag)** trên lợi suất ngày/tuần có độ biến động lớn — việc một biến `95% CI` cắt qua `0` cho thấy chưa có bằng chứng dự báo tuyến tính ổn định trong mẫu, không phủ nhận tác động đồng thời hay chính sách dài hạn."
            ),
            "formula": (
                r"- **Hồi quy Lead-Lag (với từng cặp biến $X$ và bước trễ $L \in \{1D..4W\}$):** "
                r"$R^{\text{bank}}_{t \to t+L} = \alpha + \beta \cdot z(\Delta X_{t-1}) + \gamma' \cdot \text{Controls}_{t-1} + \varepsilon_t$." + "\n"
                r"- **Sai số chuẩn Newey-West HAC:** Hiệu chỉnh tự tương quan chuỗi (`autocorrelation`) và phương sai thay đổi (`heteroskedasticity`) khi cửa sổ $L > 1\text{ ngày}$, trước khi áp `FDR-BH`."
            ),
            "cross_check": (
                "Đối chiếu biến vĩ mô tại đây với đường đồ thị lịch sử ở **Thị trường (Lãi suất SBV & USD/VND)** và tin tức vĩ mô hàng ngày tại **Tin tức**."
            ),
        },
        render_body_fn=_body,
        key_prefix="q51",
    )


def _render_q5_2_oos_backtest(backtest: Dict[str, Any]) -> None:
    meta = backtest.get("metadata", {})
    ms = backtest.get("metrics_summary", {})
    eq = backtest.get("equity_curves", {})
    dd = backtest.get("drawdown_curves", {})
    ov = backtest.get("pdf_2026_overlay_summary", {})

    def _body():
        st.warning(
            f"⚠️ **Chống Look-Ahead Bias:** Backtest 35Q (`{meta.get('start_date')} → {meta.get('end_date')}`, `{meta.get('n_rebalance_quarters')}` quý) "
            f"**CHỈ** chạy trên 6 tiêu chí định lượng lịch sử với độ trễ công bố **+{meta.get('anti_lookahead_lag_days', 45)} ngày** và phí **{meta.get('tx_cost_bps_per_side', 15)} bps/chiều**. "
            f"Thuyết minh PDF 2026 tách riêng thành lớp thẩm định kỳ hiện tại."
        )
        c_l, c_r = st.columns([0.55, 0.45])
        with c_l:
            dates = eq.get("dates", [])
            fig_eq = go.Figure()
            series_specs = [
                ("p2_rule_pass_1q", f"Bộ lọc Quy tắc (1Q · CAGR {ms.get('p2_rule_pass_1q', {}).get('cagr_pct')}%)", DOMAIN_COLORS["P5"], "solid", 2.5),
                ("p2_rule_pass_2q", f"Bộ lọc Quy tắc (2Q · CAGR {ms.get('p2_rule_pass_2q', {}).get('cagr_pct')}%)", "#0D9488", "solid", 2.0),
                ("naive_low_pb_1q", f"Ngây thơ Chỉ mua P/B thấp ({ms.get('naive_low_pb_1q', {}).get('cagr_pct')}%)", "#D97706", "dot", 1.8),
                ("sector_ew", f"Ngành Equal-Weight ({ms.get('sector_equal_weight', {}).get('cagr_pct')}%)", "#475569", "dash", 1.6),
                ("vnfin", f"Benchmark VNFIN ({ms.get('vnfin_benchmark', {}).get('cagr_pct')}%)", "#94A3B8", "dashdot", 1.5),
            ]
            for key, name, color, dash, width in series_specs:
                if key in eq:
                    fig_eq.add_trace(go.Scatter(x=dates, y=eq[key], mode="lines", name=name, line=dict(color=color, dash=dash, width=width)))
            apply_plotly_layout(fig_eq, height=295, margin=dict(l=42, r=12, t=54, b=28), show_legend=True)
            fig_eq.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0.0, font=dict(size=10)))
            fig_eq.update_yaxes(title_text="NAV (Gốc = 100)")
            st.plotly_chart(fig_eq, use_container_width=True, key="p5_q52_equity")

        with c_r:
            dd_dates = dd.get("dates", [])
            fig_dd = go.Figure()
            if "p2_rule_pass_1q" in dd:
                fig_dd.add_trace(go.Scatter(x=dd_dates, y=dd["p2_rule_pass_1q"], mode="lines", fill="tozeroy", name="DD Bộ lọc 1Q (%)", line=dict(color=DOMAIN_COLORS["P5"], width=1.6)))
            if "vnfin" in dd:
                fig_dd.add_trace(go.Scatter(x=dd_dates, y=dd["vnfin"], mode="lines", name="DD VNFIN (%)", line=dict(color="#94A3B8", dash="dash", width=1.4)))
            apply_plotly_layout(fig_dd, height=160, margin=dict(l=42, r=10, t=16, b=22), show_legend=True)
            fig_dd.update_yaxes(title_text="Drawdown (%)")
            st.plotly_chart(fig_dd, use_container_width=True, key="p5_q52_dd")

            st.caption(
                f"**Lớp Thẩm định PDF 2026 Overlay (chỉ áp cho 2026Q3):** Trong `{len(ov.get('quant_candidates_pass_ge4', []))}` ứng viên định lượng "
                f"(`{', '.join(ov.get('quant_candidates_pass_ge4', []))}`), PDF 2026 cảnh báo `{len(ov.get('flagged_by_2026_pdf_layer', []))}` mã "
                f"(`{', '.join(ov.get('flagged_by_2026_pdf_layer', []))}`) và giữ sạch **`{', '.join(ov.get('cleared_by_2026_pdf_layer', []))}`**."
            )

    nav_p2_1q = eq.get("p2_rule_pass_1q") or []
    end_nav = safe_float(nav_p2_1q[-1]) if nav_p2_1q else None
    cagr_1q = safe_float((ms.get("p2_rule_pass_1q") or {}).get("cagr_pct"))
    cagr_naive = safe_float((ms.get("naive_low_pb_1q") or {}).get("cagr_pct"))
    cagr_vnfin = safe_float((ms.get("vnfin_benchmark") or {}).get("cagr_pct"))
    if end_nav is not None and cagr_1q is not None and cagr_naive is not None and cagr_vnfin is not None:
        read_10s_txt = (
            f"Đường Tím (Bộ lọc 1Q) tăng từ 100 lên {end_nav:.1f} (CAGR {cagr_1q:.2f}%/năm), "
            f"vượt nhóm chỉ mua P/B thấp màu cam ({cagr_naive:.2f}%/năm) và VNFIN ({cagr_vnfin:.2f}%/năm)."
        )
    else:
        read_10s_txt = (
            "So sánh độ dốc tích lũy NAV giữa đường Tím (chiến lược Bộ lọc) với nhóm chỉ mua P/B thấp màu cam "
            "và chỉ số tham chiếu VNFIN qua toàn bộ chu kỳ 35 quý."
        )

    render_chart_card(
        title="Mô hình 2 · Bộ quy tắc lọc hoạt động ra sao trong 35 quý ngoài mẫu (OOS)?",
        subtitle="So sánh Top 5 Rule-Pass (1Q & 2Q) vs Mua P/B thấp đơn thuần vs Ngành Equal-Weight & VNFIN.",
        help_parts={
            "anatomy": (
                "Mô phỏng tái cân bằng ngoài mẫu (**Out-of-Sample Walk-Forward**) qua **35 quý** (`2019Q1 → 2026Q3`): "
                "**Bên trái (`NAV gốc = 100`)** so 5 đường tích lũy vốn: Bộ lọc Rule-Pass giữ `1Q` (tím), `2Q` (xanh ngọc), chiến lược ngây thơ chỉ mua P/B thấp (cam), toàn ngành tỷ trọng đều và chỉ số **VNFIN**. "
                "**Bên phải** theo dõi **Drawdown (%)** (mức sụt giảm từ đỉnh) và kết quả áp dụng lớp lọc Thuyết minh PDF 2026."
            ),
            "how_to_read": (
                f"- **Quỹ đạo tích lũy:** {read_10s_txt}\n"
                "- **Biểu đồ Drawdown (phải):** Phần tô màu nông hơn đường nét đứt VNFIN cho thấy danh mục giữ mức sụt giảm tối đa thấp hơn thị trường chung trong các pha điều chỉnh."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu thực nghiệm:** Một bộ lọc định lượng đáng chú ý khi vừa có **CAGR sau phí** vượt cả `VNFIN` lẫn `Chỉ mua P/B thấp`, vừa duy trì **Win-rate theo quý $\\ge 55\\%$** và **Max Drawdown** thấp hơn hoặc tương đương thị trường.\n"
                "- **Lưu ý dễ hiểu sai:** Backtest đã tính **độ trễ công bố BCTC `+45 ngày`** (chống look-ahead bias) và **phí giao dịch `0.15%/chiều`**, nhưng kết quả quá khứ không đảm bảo hiệu suất lặp lại trong chu kỳ tương lai."
            ),
            "formula": (
                r"- **Tốc độ tăng trưởng kép (CAGR):** $\text{CAGR} = \left(\frac{\text{NAV}_T}{100}\right)^{1/\text{Years}} - 1$ (đã trừ phí $0.15\%$ mỗi chiều tái cân bằng)." + "\n"
                r"- **Drawdown tại ngày $t$:** $\text{DD}_t = \left(\frac{\text{NAV}_t}{\max_{s \le t}\text{NAV}_s} - 1\right) \times 100\%$." + "\n"
                r"- **Điểm thời gian khớp BCTC (Point-in-Time):** Chỉ được sử dụng số liệu quý $q$ sau ngày kết thúc quý $\ge 45\text{ ngày}$."
            ),
            "cross_check": (
                "Áp dụng bộ tiêu chí kiểm chứng này trực tiếp trên quý hiện tại tại trang **⚖️ Sàng lọc** và kiểm tra thêm lớp **Thuyết minh PDF 2026** tại **🏛️ Chi tiết Ngân hàng**."
            ),
        },
        render_body_fn=_body,
        key_prefix="q52",
    )


def _render_q5_3_event_comovement(event_data: Dict[str, Any], comov_data: Dict[str, Any]) -> None:
    curves = event_data.get("car_curves", {})
    rel_days = curves.get("rel_days", [])
    cmeta = comov_data.get("metadata", {})
    ordered = cmeta.get("ordered_tickers", [])
    mat_dict = comov_data.get("matrix", {})

    def _body():
        c_l, c_r = st.columns([0.52, 0.48])
        with c_l:
            fig_ev = go.Figure()
            for code, lbl, color in [("STOCK", "Cổ tức Cổ phiếu", DOMAIN_COLORS["P5"]), ("CASH", "Cổ tức Tiền mặt", "#0D9488")]:
                mean_arr = np.array(curves.get(code, []), dtype=float)
                se_arr = np.array(curves.get(f"{code}_se", [0.0] * len(mean_arr)), dtype=float)
                if len(mean_arr) == len(rel_days) and len(rel_days) > 0:
                    upper = (mean_arr + 1.96 * se_arr).tolist()
                    lower = (mean_arr - 1.96 * se_arr).tolist()
                    fig_ev.add_trace(go.Scatter(x=rel_days + rel_days[::-1], y=upper + lower[::-1], fill="toself", fillcolor="rgba(91,33,182,0.10)" if code == "STOCK" else "rgba(13,148,136,0.10)", line=dict(color="rgba(255,255,255,0)"), showlegend=False, hoverinfo="skip"))
                    fig_ev.add_trace(go.Scatter(x=rel_days, y=mean_arr, mode="lines+markers", name=lbl, line=dict(color=color, width=2.2), marker=dict(size=4)))
            fig_ev.add_hline(y=0.0, line_color="#64748B", line_width=1)
            fig_ev.add_vline(x=0, line_dash="dash", line_color="#DC2626", line_width=1.2)
            apply_plotly_layout(fig_ev, height=295, margin=dict(l=40, r=12, t=22, b=30), show_legend=True)
            fig_ev.update_xaxes(title_text="Ngày tương đối quanh GDKHQ (t=0)")
            fig_ev.update_yaxes(title_text="CAAR ± 1.96 SE (%)")
            st.plotly_chart(fig_ev, use_container_width=True, key="p5_q53_caar")

        with c_r:
            if ordered and mat_dict:
                z_mat = [[float((mat_dict.get(t1) or {}).get(t2, 0.0)) for t2 in ordered] for t1 in ordered]
                fig_co = go.Figure(
                    go.Heatmap(
                        z=z_mat, x=ordered, y=ordered,
                        colorscale=[[0.0, "#F8FAFC"], [0.5, "#C4B5FD"], [1.0, "#4C1D95"]],
                        zmin=0.0, zmax=1.0, showscale=True,
                        hovertemplate="%{y} × %{x}: r = %{z:.2f}<extra></extra>",
                    )
                )
                apply_plotly_layout(fig_co, height=270, margin=dict(l=46, r=10, t=18, b=36), show_legend=False)
                st.plotly_chart(fig_co, use_container_width=True, key="p5_q53_comov")
                top_pairs = ", ".join([f"{p['pair']} ({p['corr']:.2f})" for p in comov_data.get("top_correlated_pairs", [])[:4]])
                st.caption(f"Đồng vận cao nhất: {top_pairs}")

    render_chart_card(
        title="Mô hình 3 · Phản ứng Cổ tức (CAAR ± 1.96 SE) & Ma trận Đồng vận 27 Ngân hàng",
        subtitle="Trái: Lợi suất bất thường cộng dồn [-10D, +20D] quanh ngày GDKHQ · Phải: Tương quan lợi suất ngày 27 NH.",
        help_parts={
            "anatomy": (
                "Cụm gồm **2 phân tích cấu trúc thị trường**: "
                "**Bên trái (`Event Study CAAR`)** đo lợi suất bất thường tích lũy trung bình trong cửa sổ `[-10D, +20D]` quanh ngày **GDKHQ (`t = 0`)** cho cả hai loại cổ tức **Cổ phiếu (`STOCK`)** và **Tiền mặt (`CASH`)** kèm dải tin cậy `± 1.96 SE`. "
                "**Bên phải (`Ma trận Đồng vận 27×27`)** đo tương quan Pearson lợi suất ngày đồng thời giữa toàn bộ 27 cổ phiếu ngân hàng."
            ),
            "how_to_read": (
                "- **CAAR (trái):** Khi cả dải băng mờ (`± 1.96 SE`) tách rời hoàn toàn khỏi đường ngang `0%` mới có ý nghĩa thống kê khác `0`; nếu đường `0%` vẫn nằm trong dải băng mờ, biến động quanh ngày GDKHQ chưa khác biệt thống kê so với thị trường chung.\n"
                "- **Ma trận Đồng vận (phải):** Ô càng tím đậm (`r` tiến gần `1.0`) nghĩa là hai cổ phiếu ngân hàng biến động hàng ngày rất đồng pha."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu đa dạng hóa:** Cặp cổ phiếu có hệ số tương quan $r > 0.65$ di chuyển rất sát nhau — việc nắm đồng thời cả hai ít làm giảm rủi ro biến động danh mục hơn so với chọn các mã có $r$ thấp.\n"
                "- **Lưu ý dễ hiểu sai:** Hệ số tương quan trong ma trận tính trên **lợi suất ngày đồng thời (Lag 0)** trong 365 ngày gần nhất (`~250 phiên`), phản ánh mức đồng vận ngắn–trung hạn hơn là định giá dài hạn."
            ),
            "formula": (
                r"- **Lợi suất bất thường cộng dồn (CAAR):** $\text{AR}_{i,\tau} = R_{i,\tau} - R^{\text{VNIndex}}_{\tau}$, $\text{CAAR}_{t} = \frac{1}{N}\sum_{i=1}^{N}\sum_{\tau=-10}^{t}\text{AR}_{i,\tau}$." + "\n"
                r"- **Hệ số tương quan đồng thời:** $r_{ij} = \frac{\text{Cov}(R_i, R_j)}{\sigma_i \sigma_j}$."
            ),
            "cross_check": (
                "Tham chiếu ma trận tương quan này khi chọn **2–4 ngân hàng** đưa sang trang **⚔️ So sánh** hoặc kiểm tra lịch sử chia cổ tức ở **Thị trường**."
            ),
        },
        render_body_fn=_body,
        key_prefix="q53",
    )


@st.fragment
def _render_active_model_fragment(
    macro_lag: Dict[str, Any],
    backtest: Dict[str, Any],
    event_data: Dict[str, Any],
    comov_data: Dict[str, Any],
) -> None:
    cur_m = st.session_state.get("p5_active_model", "macro_lag")
    if cur_m not in MODEL_LABELS:
        cur_m = "macro_lag"
    if "p5_model_switcher" not in st.session_state or st.session_state["p5_model_switcher"] not in MODEL_LABELS:
        st.session_state["p5_model_switcher"] = cur_m
    elif st.session_state.get("_p5_last_active_model") != cur_m:
        st.session_state["p5_model_switcher"] = cur_m

    chosen_m = st.segmented_control(
        "Chọn Mô hình Chứng minh Chi tiết",
        options=list(MODEL_LABELS.keys()),
        format_func=lambda k: MODEL_LABELS[k],
        key="p5_model_switcher",
    )
    if chosen_m and chosen_m != cur_m:
        st.session_state["p5_active_model"] = chosen_m
        cur_m = chosen_m
    st.session_state["_p5_last_active_model"] = cur_m

    if cur_m == "macro_lag":
        _render_q5_1_macro_lag(macro_lag)
    elif cur_m == "oos_backtest":
        _render_q5_2_oos_backtest(backtest)
    else:
        _render_q5_3_event_comovement(event_data, comov_data)


def render_p5() -> None:
    funnel, err1 = load_quant_funnel()
    macro_lag, err2 = load_macro_lag()
    backtest, err3 = load_oos_backtest()
    event_data, err4 = load_event_study()
    comov_data, err5 = load_comovement()

    errs = [e for e in (err1, err2, err3, err4, err5) if e]
    if errs:
        for e in errs:
            st.warning(e)
        return

    with st.container(border=True):
        c1, c2 = st.columns([2.8, 1.2], vertical_alignment="center")
        with c1:
            gen_ts = str(funnel.get("metadata", {}).get("generated_at", ""))[:19].replace("T", " ")
            st.markdown(f"**Dữ liệu kiểm định:** `runtime/quant_cache/*.json` · Cập nhật: `{gen_ts} UTC` · *Phân tích thực nghiệm lịch sử, không dự báo giá cổ phiếu.*")
        with c2:
            if st.button("← Quay lại Thị trường", use_container_width=True, key="p5_back_p4"):
                st.session_state["active_page"] = "P4"
                st.rerun()

    _render_kpis(funnel, macro_lag, backtest, event_data)
    _render_q5_0_funnel_table(funnel)
    _render_active_model_fragment(macro_lag, backtest, event_data, comov_data)
