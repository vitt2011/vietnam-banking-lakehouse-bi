"""Page 5 — Kiểm chứng Độ nhạy Vĩ mô (2-Tier Matrix & Deep Lag Audit)."""

from __future__ import annotations

from typing import List

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from apps.dashboard.components.chart_card import render_chart_card
from apps.dashboard.components.theme import (
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    apply_plotly_layout,
    render_static_metric,
)
from apps.dashboard.services.lab_engine import (
    MACRO_X_OPTIONS,
    TARGET_GROUP_OPTIONS,
    run_macro_lag_experiment,
    run_macro_sensitivity_matrix,
)
from apps.dashboard.services.query_service import (
    get_active_data_mode,
    load_dim_bank,
    load_macro_daily,
    load_ohlcv_daily,
)


@st.cache_data(ttl=3600, show_spinner=False)
def _cached_macro_matrix(
    mode: str,
    window: str,
    freq: str,
    lead_only: bool,
    include_vnindex: bool,
) -> dict:
    return run_macro_sensitivity_matrix(
        load_macro_daily(mode),
        load_ohlcv_daily(mode),
        load_dim_bank(mode),
        window=window,
        freq=freq,
        lead_only=lead_only,
        include_vnindex=include_vnindex,
    )


@st.fragment
def _render_exp_a(mode: str) -> None:
    st.markdown(
        '<div class="vn-idea-box">'
        '<b>Kiểm định Độ nhạy Vĩ mô:</b> Quét đồng thời 6 yếu tố vĩ mô trên toàn bộ 27 ngân hàng niêm yết tại <b>Tầng 1</b>; '
        'chọn một ô hoặc ngân hàng bất kỳ để xem chi tiết độ trễ và độ ổn định tại <b>Tầng 2</b>.'
        '</div>',
        unsafe_allow_html=True,
    )
    with st.expander("📐 Hướng dẫn đọc & Phương pháp tính", expanded=False):
        st.markdown(
            r"""
#### Hướng dẫn đọc nhanh
- **Màu ô trên Ma trận:** Ô màu **đỏ** biểu thị yếu tố vĩ mô tăng thì cổ phiếu thường **giảm**; ô **xanh ngọc** biểu thị **cùng chiều tăng**; ô **trắng nhạt** là chưa đủ ý nghĩa thống kê.
- **Ký hiệu sao (`★★` vs `★`):** Chỉ các ô **`★★`** đạt chuẩn kiểm định sau hiệu chỉnh đa độ trễ ($p_{\text{Bonf}} < 0{,}05$); ô **`★`** mới đạt mức tín hiệu yếu ($p_{\text{HAC}} < 0{,}05$).
- **Kiểm tra ở Tầng 2:** Chọn trực tiếp vào một ô bất kỳ để xem phản ứng theo từng độ trễ, kiểm tra xem cả 2 nửa giai đoạn lịch sử có giữ cùng chiều không và tỷ lệ đúng chiều khi có cú sốc lớn có vượt `50%` không.

---

#### 1. Chuẩn hóa dữ liệu trước khi kiểm định
- **Chuyển về mức thay đổi theo kỳ:** Giá cổ phiếu và chỉ số vĩ mô thường có xu hướng chung theo thời gian, dễ tạo tương quan giả nếu so trực tiếp ở mức giá gốc. Hệ thống quy đổi sang phần trăm thay đổi giữa hai phiên/tuần liên tiếp (riêng Lợi suất Trái phiếu Mỹ 10 năm lấy mức chênh lệch điểm phần trăm).
- **Quy đổi cú sốc về độ lệch chuẩn ($Z$-score):** Mỗi yếu tố vĩ mô có biên độ dao động khác nhau (chỉ số USD biến động quanh 0,4%/phiên, trong khi dầu Brent quanh 2%/phiên). Chuẩn hóa về số lần độ lệch chuẩn giúp đặt 6 yếu tố lên cùng một thang đo trên Ma trận.
- **Tách biến động cùng ngày ($k = 0$) khỏi tác động đi trước ($k \ge 1$):** Ký hiệu $k$ là số phiên (hoặc số tuần) yếu tố vĩ mô $X$ xảy ra **trước** phiên giao dịch của cổ phiếu $Y$. $k = 0$ là biến động cùng ngày/tuần; $k = 1$ đo phản ứng của $Y$ ở phiên kế tiếp sau biến động của $X$.

#### 2. Công thức chi tiết từng chỉ số hiển thị
1. **Cú sốc vĩ mô chuẩn hóa ($Z_{X, t-k}$):**
   $$Z_{X, t-k} = \frac{\Delta X_{t-k} - \overline{\Delta X}}{\text{SD}(\Delta X)}$$
   *(Mức $Z = +1$ nghĩa là phiên đó yếu tố $X$ tăng mạnh hơn trung bình đúng 1 độ lệch chuẩn.)*
2. **Hệ số độ nhạy $\beta$ (`%/1 SD`) qua hồi quy OLS có độ trễ $k$:**
   $$\Delta Y_t = \alpha + \beta \cdot Z_{X, t-k} + \varepsilon_t$$
   *(Ví dụ $\beta = -0{,}25\%$ tại độ trễ 1 phiên nghĩa là mỗi khi $X$ tăng mạnh +1 độ lệch chuẩn vào hôm trước, cổ phiếu $Y$ hôm sau giảm trung bình 0,25%.)*
3. **Giá trị $p_{\text{HAC}}$ (Kiểm định Newey–West HAC):**
   - Là xác suất để hệ số $\beta$ quan sát được chỉ xuất hiện do ngẫu nhiên.
   - Chuỗi lợi suất cổ phiếu thường có tự tương quan và cụm biến động (giai đoạn biến động mạnh đi liền nhau), nên sai số chuẩn được tính bằng bộ ước lượng **Newey–West HAC** (trọng số Bartlett với cửa sổ $L = 5$ phiên theo ngày hoặc $L = 2$ tuần theo tuần).
4. **Hiệu chỉnh đa độ trễ $p_{\text{Bonf}}$ (Bonferroni):**
   $$p_{\text{Bonf}} = \min\!\left(1,\; p_{\text{HAC}} \times m\right)$$
   *(Trong đó $m$ là số độ trễ kiểm tra cùng lúc cho một cặp, ví dụ $m = 5$. Thử càng nhiều độ trễ càng dễ gặp 1 độ trễ trúng ngẫu nhiên, nên nhân thêm $m$ để siết ngưỡng kết luận.)*
   - 🟢 **Tín hiệu rõ (`★★`):** $p_{\text{Bonf}} < 0{,}05$.
   - 🟡 **Tín hiệu yếu (`★`):** $p_{\text{HAC}} < 0{,}05$ nhưng $p_{\text{Bonf}} \ge 0{,}05$.
   - ⚪ **Nhiễu (chưa đủ bằng chứng):** $p_{\text{HAC}} \ge 0{,}05$.
5. **Tỷ lệ đúng chiều khi có cú sốc & Độ bền qua 2 nửa thời gian:**
   - **Tỷ lệ đúng chiều:** Lọc các phiên yếu tố $X$ biến động mạnh ($|Z| \ge 1$), đếm phần trăm số phiên cổ phiếu $Y$ đi đúng chiều với dấu $\beta$. Nếu tỷ lệ này dưới 50%, tín hiệu thực tế rất nhiễu dù $\beta$ trung bình khác 0.
   - **Tương quan trượt ($r$):** Tính hệ số tương quan Pearson trên cửa sổ trượt 60 phiên (hoặc 26 tuần) để kiểm tra quan hệ có ổn định qua các năm hay nhảy qua lại quanh 0.
   - **Chia đôi 2 nửa giai đoạn:** Tách chuỗi lịch sử làm hai nửa bằng nhau và chạy hồi quy riêng cho từng nửa — chỉ nên coi là quy luật đáng tin khi đạt chuẩn `★★` toàn kỳ **và** cả hai nửa giữ cùng dấu $\beta$.
6. **Lưu ý khi quét đồng thời cả Ma trận (Multiple Testing):** Khi kiểm tra cùng lúc 168 cặp ở ngưỡng 5%, xác suất tự nhiên vẫn có thể tạo ra vài ô `★` ngẫu nhiên. Vì vậy cần ưu tiên các ô `★★` đi kèm độ bền 2 nửa giai đoạn.
"""
        )

    dim = load_dim_bank(mode)
    all_tks = sorted(dim["ticker"].astype(str).tolist()) if not dim.empty else ["VCB", "MBB", "TCB"]
    y_keys = list(TARGET_GROUP_OPTIONS.keys()) + all_tks
    x_keys = list(MACRO_X_OPTIONS.keys())

    # Initialize persistent state for 2-way sync between Tier 1 (Matrix/Ranking) and Tier 2 (Deep Audit)
    if "lab_a_x" not in st.session_state or st.session_state["lab_a_x"] not in x_keys:
        st.session_state["lab_a_x"] = "dxy_close"
    if "lab_a_y" not in st.session_state or st.session_state["lab_a_y"] not in y_keys:
        st.session_state["lab_a_y"] = "ALL_27"
    if "lab_a_chart_rev" not in st.session_state:
        st.session_state["lab_a_chart_rev"] = 0

    # Apply any pending click selection BEFORE instantiating selectboxes
    pending = st.session_state.pop("lab_a_pending_pair", None)
    if pending is not None:
        px_col, py_tgt = pending
        if px_col in x_keys:
            st.session_state["lab_a_x"] = px_col
        if py_tgt in y_keys:
            st.session_state["lab_a_y"] = py_tgt

    # Keep Ranking selectbox key in sync before rendering so its key stays static (no ghost remount)
    if st.session_state.get("lab_a_rank_x_pick") != st.session_state["lab_a_x"]:
        st.session_state["lab_a_rank_x_pick"] = st.session_state["lab_a_x"]

    # Shared top control strip (drives BOTH Tier 1 overview and Tier 2 deep audit)
    with st.container(border=True):
        cc1, cc2, cc3 = st.columns([0.23, 0.27, 0.50], vertical_alignment="center")
        with cc1:
            window = st.selectbox(
                "Giai đoạn",
                options=["1Y", "3Y", "5Y", "ALL"],
                format_func=lambda w: {"1Y": "1 năm", "3Y": "3 năm", "5Y": "5 năm", "ALL": "Toàn bộ"}[w],
                index=2,
                key="lab_a_window",
            )
        with cc2:
            freq = st.radio(
                "Tần suất",
                options=["D", "W"],
                format_func=lambda f: "Theo ngày" if f == "D" else "Theo tuần",
                horizontal=True,
                key="lab_a_freq",
            )
        with cc3:
            lead_mode = st.radio(
                "Độ trễ kiểm tra (k — số phiên/tuần X xảy ra trước Y)",
                options=["lead_only", "include_t0"],
                format_func=lambda m: "Chỉ đi trước (k ≥ 1 phiên/tuần)" if m == "lead_only" else "Gồm cả cùng ngày/tuần (k = 0)",
                horizontal=True,
                key="lab_a_lead_mode",
                help="k là số phiên (hoặc số tuần) yếu tố vĩ mô X xảy ra TRƯỚC cổ phiếu Y. Ví dụ k = 0 là biến động cùng ngày/tuần; k = 1 là X phiên trước kéo theo Y phiên sau. Mặc định bỏ k = 0 để tránh nhầm biến động đồng thời với quan hệ đi trước — theo sau.",
            )
    lead_only = lead_mode == "lead_only"

    # =========================================================================
    # TIER 1 — OVERVIEW SCANNER (HEATMAP MATRIX & 27-BANK RANKING)
    # =========================================================================
    st.markdown("#### Tầng 1 · Quét Tổng quan Độ nhạy (Trung bình ngành & 27 Ngân hàng)")

    v_left, v_right = st.columns([0.64, 0.36], vertical_alignment="center")
    with v_left:
        t1_view = st.radio(
            "Chế độ xem Tầng 1",
            options=["matrix", "ranking"],
            format_func=lambda v: "🗺️ Ma trận Độ nhạy (Vĩ mô × 27 NH)" if v == "matrix" else "📊 Xếp hạng 27 NH theo 1 Yếu tố",
            horizontal=True,
            label_visibility="collapsed",
            key="lab_a_t1_view",
        )
    with v_right:
        if t1_view == "matrix":
            include_vni = st.checkbox(
                "Gộp thêm VN-Index (Thị trường chung)",
                value=False,
                key="lab_a_inc_vni",
                help="Mặc định ẩn VN-Index để hệ số beta lớn của thị trường chung không làm loãng thang màu của 6 yếu tố vĩ mô.",
            )
        else:
            include_vni = True

    mat_res = _cached_macro_matrix(mode, window, freq, lead_only, include_vni)
    if not mat_res.get("ok"):
        st.error(mat_res.get("error", "Không thể quét ma trận độ nhạy."))
        return

    scan_df: pd.DataFrame = mat_res["scan_df"]
    x_order: List[str] = mat_res["x_order"]
    y_order: List[str] = mat_res["y_order"]
    tier_by_ticker: dict = mat_res["tier_by_ticker"]
    lags_used: List[int] = mat_res["lags_used"]
    lag_unit = "W" if freq == "W" else "D"
    lag_range_txt = f"{lags_used[0]}{lag_unit} → {lags_used[-1]}{lag_unit}"

    # Compact executive scan summary strip
    n_factors_txt = f"{len(x_order)} yếu tố" + (" (gồm VN-Index)" if include_vni and t1_view == "matrix" else " vĩ mô")
    if t1_view == "matrix":
        st.markdown(
            f'<div class="vn-page-intro">'
            f'🔎 <b>Quét {mat_res["n_total"]} cặp</b> ({n_factors_txt} × {len(y_order)} cột gồm Trung bình 27 NH và từng mã, độ trễ <b>{lag_range_txt}</b>): '
            f'<b>{mat_res["n_strong"]} cặp tín hiệu rõ (★★)</b> '
            f'<i>({mat_res["n_durable_strong"]}/{mat_res["n_strong"]} cặp giữ cùng chiều cả 2 nửa giai đoạn)</i> · '
            f'<b>{mat_res["n_weak"]} cặp tín hiệu yếu (★)</b>. '
            f'<b>Bấm trực tiếp vào một ô trên ma trận</b> để kiểm chứng chi tiết ở Tầng 2 bên dưới.'
            f'</div>',
            unsafe_allow_html=True,
        )
    else:
        cur_x_for_sum = st.session_state["lab_a_x"]
        sub_x = scan_df[scan_df["x_col"] == cur_x_for_sum]
        nx_strong = int((sub_x["verdict_code"] == "STRONG").sum())
        nx_weak = int((sub_x["verdict_code"] == "WEAK").sum())
        st.markdown(
            f'<div class="vn-page-intro">'
            f'📊 Đang xếp hạng <b>27 ngân hàng và Trung bình ngành (TB 27 NH)</b> theo <b>{MACRO_X_OPTIONS[cur_x_for_sum]["label"]}</b> '
            f'(độ trễ <b>{lag_range_txt}</b>): <b>{nx_strong} mã/nhóm đạt tín hiệu rõ (★★)</b>, '
            f'<b>{nx_weak} mã tín hiệu yếu (★)</b>. <b>Bấm vào bất kỳ cột ngân hàng nào</b> để phân tích sâu ở Tầng 2.'
            f'</div>',
            unsafe_allow_html=True,
        )

    sel_x_active = st.session_state["lab_a_x"]
    sel_y_active = st.session_state["lab_a_y"]
    rev = int(st.session_state["lab_a_chart_rev"])

    if t1_view == "matrix":
        def _draw_sensitivity_matrix() -> None:
            # Display rows top-to-bottom in logical x_order (reverse for Plotly y-axis)
            x_rows_plot = list(reversed(x_order))
            y_labels_axis = [MACRO_X_OPTIONS[xc]["short"] for xc in x_rows_plot]
            x_labels_axis = ["TB 27 NH" if yt == "ALL_27" else yt for yt in y_order]

            lookup = {
                (r["x_col"], r["y_target"]): r
                for r in scan_df.to_dict("records")
            }

            n_rows = len(x_rows_plot)
            n_cols = len(y_order)
            z_mat = np.zeros((n_rows, n_cols), dtype=float)

            # Determine balanced symmetric color scale limit from significant cells
            sig_betas = scan_df.loc[scan_df["verdict_code"] != "NOISE", "beta"].abs()
            z_max = float(np.quantile(sig_betas, 0.96)) if len(sig_betas) >= 3 else 0.35
            z_max = max(z_max, 0.30)

            sc_x: List[str] = []
            sc_y: List[str] = []
            sc_text: List[str] = []
            sc_tcolor: List[str] = []
            sc_custom: List[List[object]] = []

            active_ix: int | None = None
            active_iy: int | None = None

            for iy, xc in enumerate(x_rows_plot):
                y_row_lbl = MACRO_X_OPTIONS[xc]["short"]
                for ix, yt in enumerate(y_order):
                    x_col_lbl = x_labels_axis[ix]
                    rec = lookup.get((xc, yt))
                    if xc == sel_x_active and yt == sel_y_active:
                        active_ix, active_iy = ix, iy

                    if rec is None:
                        z_disp = 0.0
                        star = ""
                        tcol = TEXT_PRIMARY
                        cdata = [xc, yt, "N/A", "—", 1.0, 1.0, "—", "Thiếu dữ liệu", 0, MACRO_X_OPTIONS[xc]["label"], x_col_lbl]
                    else:
                        is_sig = rec["verdict_code"] != "NOISE"
                        z_disp = float(rec["beta"]) if is_sig else 0.0
                        star = str(rec["sig_star"])
                        tcol = "#FFFFFF" if (is_sig and abs(z_disp) >= 0.52 * z_max) else TEXT_PRIMARY
                        dur_txt = "Cùng chiều 2 nửa" if rec["same_sign_half"] else "Đổi dấu giữa 2 nửa"
                        cdata = [
                            xc,
                            yt,
                            f"{rec['beta']:+.3f}%",
                            rec["best_lag_label"],
                            f"{rec['p_hac']:.4f}",
                            f"{rec['p_bonf']:.4f}",
                            dur_txt,
                            rec["verdict_short"],
                            f"{rec['n_obs']:,}",
                            rec["x_label"],
                            rec["y_label"],
                        ]

                    z_mat[iy, ix] = z_disp
                    sc_x.append(x_col_lbl)
                    sc_y.append(y_row_lbl)
                    sc_text.append(star)
                    sc_tcolor.append(tcol)
                    sc_custom.append(cdata)

            colorscale = [
                [0.00, "#B91C1C"],
                [0.24, "#F87171"],
                [0.44, "#FEE2E2"],
                [0.495, "#F8FAFC"],
                [0.505, "#F8FAFC"],
                [0.56, "#CCFBF1"],
                [0.76, "#2DD4BF"],
                [1.00, "#0F766E"],
            ]

            fig_m = go.Figure()
            fig_m.add_trace(
                go.Heatmap(
                    z=z_mat,
                    x=x_labels_axis,
                    y=y_labels_axis,
                    zmin=-z_max,
                    zmax=z_max,
                    zmid=0.0,
                    colorscale=colorscale,
                    xgap=2,
                    ygap=2,
                    hoverinfo="skip",
                    colorbar=dict(
                        title=dict(text="β (%/1 SD)", font=dict(size=11)),
                        thickness=12,
                        len=0.86,
                        tickformat="+.2f",
                        tickfont=dict(size=10),
                    ),
                )
            )
            # Transparent cell-center Scatter overlay for crisp stars + reliable 1-click selection
            fig_m.add_trace(
                go.Scatter(
                    x=sc_x,
                    y=sc_y,
                    mode="markers+text",
                    text=sc_text,
                    textposition="middle center",
                    textfont=dict(size=11, color=sc_tcolor),
                    marker=dict(size=24, symbol="square", color="rgba(0,0,0,0)", line=dict(width=0)),
                    selected=dict(marker=dict(opacity=1.0)),
                    unselected=dict(marker=dict(opacity=1.0)),
                    customdata=sc_custom,
                    hovertemplate=(
                        "<b>%{customdata[9]} → %{customdata[10]}</b><br>"
                        "Hệ số β: <b>%{customdata[2]}</b> (độ trễ: %{customdata[3]})<br>"
                        "p_HAC: %{customdata[4]} · p_Bonf: %{customdata[5]}<br>"
                        "Độ bền: %{customdata[6]} · N = %{customdata[8]}<br>"
                        "<i>%{customdata[7]} — Bấm ô này để xem chi tiết bên dưới</i><extra></extra>"
                    ),
                    showlegend=False,
                )
            )

            # Subtle vertical separators & top group labels for TB 27 NH | Tier groups
            group_spans: List[tuple[str, int, int]] = []
            prev_g = None
            g_start = 0
            tier_short = {
                "BENCHMARK": "",
                "STATE_BIG4": "Quốc doanh (3)",
                "TIER1_PRIVATE": "TMCP Lớn (6)",
                "TIER2_MIDCAP": "TMCP Trung bình (9)",
                "TIER3_SMALL": "TMCP Nhỏ (9)",
            }
            for idx, yt in enumerate(y_order):
                g_now = "BENCHMARK" if yt == "ALL_27" else tier_by_ticker.get(yt, "")
                if prev_g is not None and g_now != prev_g:
                    group_spans.append((prev_g, g_start, idx - 1))
                    fig_m.add_vline(x=idx - 0.5, line_width=1.4, line_dash="dot", line_color="rgba(15, 23, 42, 0.30)")
                    g_start = idx
                prev_g = g_now
            if prev_g is not None:
                group_spans.append((prev_g, g_start, len(y_order) - 1))

            for g_code, i0, i1 in group_spans:
                lbl = tier_short.get(g_code, "")
                if lbl:
                    fig_m.add_annotation(
                        x=(i0 + i1) / 2.0,
                        y=1.02,
                        xref="x",
                        yref="paper",
                        text=f"<b>{lbl}</b>",
                        showarrow=False,
                        font=dict(size=10.5, color=TEXT_SECONDARY),
                        yanchor="bottom",
                    )

            # Crisp dark border hugging the currently active (sel_x, sel_y) cell
            if active_ix is not None and active_iy is not None:
                fig_m.add_shape(
                    type="rect",
                    x0=active_ix - 0.48,
                    x1=active_ix + 0.48,
                    y0=active_iy - 0.48,
                    y1=active_iy + 0.48,
                    line=dict(color="#0F172A", width=2.4),
                    fillcolor="rgba(0,0,0,0)",
                    layer="above",
                )

            h_px = 52 * n_rows + 98
            apply_plotly_layout(fig_m, height=h_px, margin=dict(l=126, r=24, t=36, b=56), show_legend=False)
            fig_m.update_xaxes(
                tickangle=-35,
                tickfont=dict(size=10.5),
                showgrid=False,
                zeroline=False,
                fixedrange=True,
                categoryorder="array",
                categoryarray=x_labels_axis,
            )
            fig_m.update_yaxes(
                tickfont=dict(size=11.5),
                showgrid=False,
                zeroline=False,
                fixedrange=True,
                categoryorder="array",
                categoryarray=y_labels_axis,
            )

            ev_mat = st.plotly_chart(
                fig_m,
                use_container_width=True,
                key=f"lab_a_matrix_{window}_{freq}_{lead_mode}_{int(include_vni)}_{rev}",
                on_select="rerun",
                selection_mode="points",
            )
            st.caption(
                "Màu ô: Đỏ đậm = tác động âm (X tăng → giá NH giảm) · Xanh ngọc = tác động dương · Trắng nhạt = nhiễu (p_HAC ≥ 0,05) · "
                "★★ đạt chuẩn khắt khe Bonferroni (p_Bonf < 0,05) · ★ tín hiệu yếu · Khung đen = cặp đang hiển thị ở Tầng 2."
            )

            # Handle 1-click drill-down cleanly
            pts = ev_mat.selection.get("points", []) if ev_mat and getattr(ev_mat, "selection", None) else []
            if pts:
                cd = pts[0].get("customdata")
                if isinstance(cd, (list, tuple)) and len(cd) >= 2:
                    clicked_pair = (str(cd[0]), str(cd[1]))
                    click_sig = ("matrix", clicked_pair[0], clicked_pair[1])
                    if st.session_state.get("lab_a_last_click_sig") != click_sig:
                        st.session_state["lab_a_last_click_sig"] = click_sig
                        st.session_state["lab_a_pending_pair"] = clicked_pair
                        st.rerun()

        render_chart_card(
            title=f"Ma trận Độ nhạy Vĩ mô × 27 Ngân hàng ({window} · {'Theo ngày' if freq == 'D' else 'Theo tuần'} · Độ trễ k: {lag_range_txt})",
            subtitle="Mỗi ô chọn độ trễ k cho tín hiệu mạnh nhất; ô chưa đạt mức tin cậy bị làm nhạt để làm nổi bật tín hiệu thật · TB 27 NH = trung bình toàn ngành",
            render_body_fn=_draw_sensitivity_matrix,
            help_parts={
                "why": "Ma trận tổng hợp kết quả kiểm định của 168 cặp yếu tố vĩ mô và ngân hàng, giúp nhận diện yếu tố có tác động diện rộng và phân biệt với biến động ngẫu nhiên.",
                "how_to_read": (
                    "- **Màu đỏ / xanh ngọc:** Đỏ = yếu tố vĩ mô tăng thì giá cổ phiếu thường giảm; Xanh ngọc = cùng chiều tăng; Ô trắng nhạt = chưa đủ bằng chứng (coi như nhiễu).\n"
                    "- **Dấu `★★` vs `★`:** Ô có hai sao `★★` đã vượt qua bài kiểm tra gắt gao sau khi thử nhiều độ trễ; ô `★` mới đạt mức tín hiệu yếu.\n"
                    "- **Bấm trực tiếp vào một ô bất kỳ:** Khung đen sẽ chuyển sang ô đó và tự chạy 3 biểu đồ kiểm chứng độ ổn định ở Tầng 2 bên dưới."
                ),
                "formula_md": (
                    r"Chuẩn hóa cú sốc: $Z_{X,t-k} = \dfrac{\Delta X_{t-k} - \overline{\Delta X}}{\text{SD}(\Delta X)}$  " + "\n"
                    r"Hồi quy độ trễ: $\Delta Y_t = \alpha + \beta \cdot Z_{X,t-k} + \varepsilon_t$ (sai số chuẩn Newey–West HAC)  " + "\n"
                    r"Hiệu chỉnh đa độ trễ: $p_{\text{Bonf}} = \min(1,\, p_{\text{HAC}} \times m)$ — đạt `★★` khi $p_{\text{Bonf}} < 0{,}05$; đạt `★` khi $p_{\text{HAC}} < 0{,}05$."
                ),
            },
            key_prefix="lab_a_mat_card",
        )
    else:
        def _on_rank_x_change() -> None:
            st.session_state["lab_a_x"] = st.session_state["lab_a_rank_x_pick"]
            st.session_state["lab_a_chart_rev"] = int(st.session_state.get("lab_a_chart_rev", 0)) + 1
            st.session_state["lab_a_last_click_sig"] = None

        def _draw_bank_ranking() -> None:
            # Allow switching X directly inside Ranking view, synced with lab_a_x via static key + callback
            rc1, rc2 = st.columns([0.55, 0.45], vertical_alignment="center")
            with rc1:
                st.selectbox(
                    "Chọn yếu tố (X) để xếp hạng 27 ngân hàng",
                    options=x_keys,
                    format_func=lambda k: MACRO_X_OPTIONS[k]["label"],
                    key="lab_a_rank_x_pick",
                    on_change=_on_rank_x_change,
                )
            with rc2:
                st.caption("Sắp xếp từ tác động âm mạnh nhất (trái) sang dương mạnh nhất (phải). Bấm cột để xem chi tiết Tầng 2.")

            rk_df = scan_df[scan_df["x_col"] == sel_x_active].copy()
            if rk_df.empty:
                st.info("Không có dữ liệu xếp hạng cho yếu tố đã chọn.")
                return
            rk_df = rk_df.sort_values("beta", ascending=True).reset_index(drop=True)

            bar_cols = []
            line_cols = []
            line_w = []
            for r in rk_df.itertuples(index=False):
                if r.verdict_code == "STRONG":
                    bar_cols.append("#0F766E" if r.beta > 0 else "#DC2626")
                elif r.verdict_code == "WEAK":
                    bar_cols.append("#D97706")
                else:
                    bar_cols.append("#CBD5E1")
                if r.y_target == sel_y_active:
                    line_cols.append("#0F172A")
                    line_w.append(2.4)
                else:
                    line_cols.append("rgba(0,0,0,0)")
                    line_w.append(0.0)

            rk_custom = [
                [
                    r.x_col,
                    r.y_target,
                    r.best_lag_label,
                    f"{r.p_hac:.4f}",
                    f"{r.p_bonf:.4f}",
                    "Cùng chiều 2 nửa" if r.same_sign_half else "Đổi dấu 2 nửa",
                    r.verdict_short,
                ]
                for r in rk_df.itertuples(index=False)
            ]

            fig_rk = go.Figure(
                go.Bar(
                    x=rk_df["y_display"],
                    y=rk_df["beta"],
                    marker=dict(color=bar_cols, line=dict(color=line_cols, width=line_w)),
                    text=rk_df["sig_star"],
                    textposition="outside",
                    textfont=dict(size=10.5, color=TEXT_PRIMARY),
                    customdata=rk_custom,
                    hovertemplate=(
                        "<b>%{x}</b><br>"
                        "Hệ số β: <b>%{y:+.3f}%</b> (độ trễ: %{customdata[2]})<br>"
                        "p_HAC: %{customdata[3]} · p_Bonf: %{customdata[4]}<br>"
                        "Độ bền: %{customdata[5]} · %{customdata[6]}<extra></extra>"
                    ),
                )
            )
            fig_rk.add_hline(y=0, line_color="#475569", line_width=1)
            y_lo = min(float(rk_df["beta"].min()), -0.05)
            y_hi = max(float(rk_df["beta"].max()), 0.05)
            pad_y = max(y_hi - y_lo, 0.2) * 0.16
            apply_plotly_layout(fig_rk, height=340, margin=dict(l=48, r=16, t=22, b=54), show_legend=False)
            fig_rk.update_xaxes(tickangle=-35, tickfont=dict(size=10.5))
            fig_rk.update_yaxes(title_text="Hệ số β (% lợi suất khi X tăng +1 SD)", range=[y_lo - pad_y, y_hi + pad_y])

            ev_rk = st.plotly_chart(
                fig_rk,
                use_container_width=True,
                key=f"lab_a_rank_bar_{sel_x_active}_{window}_{freq}_{lead_mode}_{rev}",
                on_select="rerun",
                selection_mode="points",
            )
            st.caption(
                "Màu cột: Đỏ / Xanh ngọc = Tín hiệu rõ (★★, p_Bonf < 0,05) · Vàng cam = Tín hiệu yếu (★) · "
                "Xám nhạt = Nhiễu · Viền đen = mã đang xem ở Tầng 2 · TB 27 NH = trung bình đều toàn ngành."
            )

            pts_rk = ev_rk.selection.get("points", []) if ev_rk and getattr(ev_rk, "selection", None) else []
            if pts_rk:
                cd = pts_rk[0].get("customdata")
                if isinstance(cd, (list, tuple)) and len(cd) >= 2:
                    clicked_pair = (str(cd[0]), str(cd[1]))
                    click_sig = ("ranking", clicked_pair[0], clicked_pair[1])
                    if st.session_state.get("lab_a_last_click_sig") != click_sig:
                        st.session_state["lab_a_last_click_sig"] = click_sig
                        st.session_state["lab_a_pending_pair"] = clicked_pair
                        st.rerun()

            # Clean ranked detail table sorted by |t_stat| descending
            tbl = rk_df.assign(_abs_t=rk_df["t_stat"].abs()).sort_values("_abs_t", ascending=False).copy()
            tier_map_disp = {
                "BENCHMARK": "Trung bình ngành",
                "STATE_BIG4": "Quốc doanh (3 NH)",
                "TIER1_PRIVATE": "TMCP Lớn",
                "TIER2_MIDCAP": "TMCP Trung bình",
                "TIER3_SMALL": "TMCP Nhỏ",
            }
            tbl_show = pd.DataFrame(
                {
                    "Ngân hàng": tbl["y_display"],
                    "Nhóm": tbl["tier_group"].map(tier_map_disp).fillna("—"),
                    "Hệ số β (%)": tbl["beta"],
                    "Độ trễ mạnh nhất": tbl["best_lag_short"],
                    "p_HAC": tbl["p_hac"],
                    "p_Bonf": tbl["p_bonf"],
                    "Bền 2 nửa": tbl["same_sign_half"].map({True: "Cùng chiều", False: "Đổi dấu"}),
                    "Mức tin cậy": tbl["sig_star"].replace({"": "Nhiễu"}) + " " + tbl["verdict_short"].where(tbl["sig_star"] != "", ""),
                }
            )
            tbl_show["Mức tin cậy"] = tbl_show["Mức tin cậy"].str.strip()
            st.dataframe(
                tbl_show,
                use_container_width=True,
                height=310,
                hide_index=True,
                column_config={
                    "Ngân hàng": st.column_config.TextColumn("Ngân hàng", width="small"),
                    "Nhóm": st.column_config.TextColumn("Nhóm", width="medium"),
                    "Hệ số β (%)": st.column_config.NumberColumn("Hệ số β (%)", format="%+.3f", width="small"),
                    "Độ trễ mạnh nhất": st.column_config.TextColumn("Độ trễ", width="small"),
                    "p_HAC": st.column_config.NumberColumn("p_HAC", format="%.4f", width="small"),
                    "p_Bonf": st.column_config.NumberColumn("p_Bonf", format="%.4f", width="small"),
                    "Bền 2 nửa": st.column_config.TextColumn("Độ bền 2 nửa", width="small"),
                    "Mức tin cậy": st.column_config.TextColumn("Mức tin cậy", width="medium"),
                },
            )

        render_chart_card(
            title=f"Xếp hạng Mức độ Nhạy của 27 Ngân hàng theo {MACRO_X_OPTIONS[sel_x_active]['short']}",
            subtitle=f"So sánh trực tiếp mức phản ứng (β) và độ tin cậy giữa từng ngân hàng với mốc Trung bình 27 NH (độ trễ {lag_range_txt})",
            render_body_fn=_draw_bank_ranking,
            help_parts={
                "why": "Xếp hạng 27 ngân hàng theo hệ số độ nhạy (β) đối với yếu tố vĩ mô đang chọn, đối chiếu trực tiếp với trung bình toàn ngành.",
                "how_to_read": (
                    "- **Cột đỏ / xanh ngọc (`★★`):** Tác động rõ rệt ngay cả sau khi lọc nhiễu đa độ trễ.\n"
                    "- **Cột vàng cam (`★`):** Tín hiệu yếu, cần kiểm tra thêm độ ổn định qua 2 nửa giai đoạn ở bảng bên dưới.\n"
                    "- **Bấm trực tiếp vào bất kỳ cột nào** để mở phân tích 3 biểu đồ chuyên sâu ở Tầng 2."
                ),
                "formula_md": (
                    r"Xếp hạng từ trái sang phải theo hệ số độ nhạy $\beta$ (`%` lợi suất cổ phiếu khi $X$ tăng $+1$ độ lệch chuẩn) tại độ trễ $k$ mạnh nhất của từng mã."
                ),
            },
            key_prefix="lab_a_rk_card",
        )

    # =========================================================================
    # TIER 2 — DEEP AUDIT FOR SELECTED PAIR (X -> Y)
    # =========================================================================
    st.markdown("---")
    st.markdown("#### Tầng 2 · Kiểm chứng Chuyên sâu Cặp đang chọn")

    def _fmt_y(k: str) -> str:
        return TARGET_GROUP_OPTIONS.get(k, f"Cổ phiếu {k}")

    def _on_manual_pair_change() -> None:
        st.session_state["lab_a_chart_rev"] = int(st.session_state.get("lab_a_chart_rev", 0)) + 1
        st.session_state["lab_a_last_click_sig"] = None

    with st.container(border=True):
        s1, s2 = st.columns([0.50, 0.50], gap="medium")
        with s1:
            x_col = st.selectbox(
                "Yếu tố nghi ngờ (X)",
                options=x_keys,
                format_func=lambda k: MACRO_X_OPTIONS[k]["label"],
                key="lab_a_x",
                on_change=_on_manual_pair_change,
                help="Gồm 6 yếu tố vĩ mô trên Ma trận Tầng 1 và chỉ số VN-Index.",
            )
        with s2:
            y_target = st.selectbox(
                "Đối tượng chịu tác động (Y)",
                options=y_keys,
                format_func=_fmt_y,
                key="lab_a_y",
                on_change=_on_manual_pair_change,
                help="Chọn Trung bình 27 NH, từng nhóm quy mô hoặc 1 trong 27 cổ phiếu ngân hàng cụ thể.",
            )

    res = run_macro_lag_experiment(
        load_macro_daily(mode),
        load_ohlcv_daily(mode),
        dim,
        x_col=x_col,
        y_target=y_target,
        window=window,
        freq=freq,
        lead_only=lead_only,
    )
    if not res.get("ok"):
        st.error(res.get("error", "Không thể chạy thí nghiệm A."))
        return

    # 1. Verdict Banner + 4 Scannable KPI Cards (Plain takeaway + zero fake arrows)
    vc = res["verdict_code"]
    lag_df: pd.DataFrame = res["lag_df"]
    best = res["best_row"]

    if vc == "STRONG" and res["same_sign_consistent"]:
        action_takeaway = (
            "**Nhận định:** Tín hiệu đạt chuẩn kiểm định đa độ trễ và giữ cùng chiều qua cả 2 nửa giai đoạn. "
            "Phù hợp làm tham chiếu bối cảnh vĩ mô; biên độ tác động trung bình mỗi cú sốc còn nhỏ nên chưa đủ cơ sở giao dịch ngắn hạn."
        )
    elif vc == "STRONG":
        action_takeaway = (
            "**Nhận định:** Kết quả toàn giai đoạn đạt ngưỡng tin cậy nhưng đổi chiều giữa 2 nửa thời gian — "
            "xu hướng tác động không đồng nhất qua các chu kỳ."
        )
    elif vc == "WEAK":
        action_takeaway = (
            "**Nhận định:** Tín hiệu ở mức yếu — sau hiệu chỉnh đa độ trễ, bằng chứng thống kê chưa đủ mạnh "
            "để loại trừ biến động ngẫu nhiên."
        )
    else:
        action_takeaway = (
            "**Nhận định:** Chưa có đủ bằng chứng thống kê cho thấy yếu tố này dẫn dắt giá cổ phiếu ở các độ trễ kiểm tra — "
            "biến động thực tế chủ yếu mang tính ngẫu nhiên."
        )

    banner_fn = st.success if vc == "STRONG" else (st.warning if vc == "WEAK" else st.info)
    banner_fn(f"**{res['verdict_badge']}** — {action_takeaway}\n\n{res['summary_text']}")

    ak1, ak2, ak3, ak4 = st.columns(4)
    render_static_metric(
        ak1,
        "Độ trễ mạnh nhất (k)",
        str(best["lag_label"]),
        f"N = {best['n_obs']:,} quan sát",
        help="Số phiên (hoặc tuần) yếu tố vĩ mô X xảy ra trước cổ phiếu Y cho tín hiệu thống kê rõ nhất trong các độ trễ đã kiểm tra.",
    )
    render_static_metric(
        ak2,
        "Mức tác động (β)",
        f"{best['beta']:+.3f}%",
        "Khi X tăng +1 độ lệch chuẩn",
        help="Mức tăng (+) hoặc giảm (−) trung bình (%) của cổ phiếu Y khi yếu tố X biến động mạnh thêm +1 độ lệch chuẩn ở kỳ đi trước.",
    )
    star_lbl = "★★ Rõ (Bonf < 0,05)" if vc == "STRONG" else ("★ Yếu (HAC < 0,05)" if vc == "WEAK" else "Nhiễu (p ≥ 0,05)")
    render_static_metric(
        ak3,
        "Độ tin cậy (p_Bonf)",
        f"p = {best['p_bonf']:.4f}",
        f"{star_lbl} · p_HAC = {best['p_hac']:.4f}",
        help="Giá trị p sau khi hiệu chỉnh đa độ trễ (p_Bonf = min(1, p_HAC × số độ trễ)). Dưới 0,05 nghĩa là xác suất kết quả do ngẫu nhiên rất thấp.",
    )
    if vc == "STRONG" and res["same_sign_consistent"]:
        dur_short = "✓ Ổn định cả 2 nửa kỳ"
    elif res["same_sign_consistent"]:
        dur_short = "Cùng chiều nhưng chưa mạnh"
    else:
        dur_short = "⚠ Đổi dấu giữa 2 nửa kỳ"
    wr_txt = f"{best['win_rate_pct']:.1f}%" if pd.notna(best["win_rate_pct"]) else "N/A"
    wr_help = (
        "Tỷ lệ số phiên cổ phiếu Y đi đúng chiều với dấu β khi yếu tố X biến động mạnh (từ 1 độ lệch chuẩn trở lên). "
        "Nếu tỷ lệ này dưới 50%, biến động thực tế vẫn rất nhiễu dù độ dốc trung bình khác 0."
    )
    render_static_metric(
        ak4,
        "Đúng chiều khi sốc mạnh",
        wr_txt,
        f"{dur_short} ({best['n_shocks']} cú sốc)",
        help=wr_help,
    )

    if res.get("trimmed_tail_days", 0) > 0:
        st.caption(
            f"**Phạm vi dữ liệu thực tế:** Chuỗi `{res['x_label']}` không có cập nhật mới trong **{res['trimmed_tail_days']} phiên cuối** "
            f"(đến {res['raw_max_date']}); kỳ kiểm định được giới hạn tại ngày dữ liệu cuối cùng **{res['actual_end']}**."
        )

    # 2. Chart 1 (Lag Profile) + Chart 2 (Scatter at Best Lag)
    g1, g2 = st.columns([0.52, 0.48], gap="medium")
    with g1:
        def _draw_lag_profile() -> None:
            bar_colors = [
                ("#0F766E" if r.beta > 0 else "#DC2626") if r.p_bonf < 0.05 else ("#D97706" if r.p_hac < 0.05 else "#94A3B8")
                for r in lag_df.itertuples(index=False)
            ]
            err_arr = (lag_df["ci_high"] - lag_df["beta"]).abs().tolist()
            y_hi = max([float(b) + float(e) for b, e in zip(lag_df["beta"], err_arr)] + [0.05])
            y_lo = min([float(b) - float(e) for b, e in zip(lag_df["beta"], err_arr)] + [-0.05])
            span = max(y_hi - y_lo, 0.2)
            pad = span * 0.14

            fig = go.Figure(
                go.Bar(
                    x=lag_df["lag_label"],
                    y=lag_df["beta"],
                    marker_color=bar_colors,
                    error_y=dict(type="data", array=err_arr, visible=True, color="#334155", thickness=1.5),
                    hovertemplate="<b>%{x}</b><br>Hệ số β: %{y:+.3f}%<br>p_HAC: %{customdata:.4f}<extra></extra>",
                    customdata=lag_df["p_hac"],
                )
            )
            # Place clean 11px value annotations strictly outside error bar caps (zero overlap!)
            for lbl, b, e, pv in zip(lag_df["lag_label"], lag_df["beta"], err_arr, lag_df["p_hac"]):
                y_ann = (float(b) + float(e) + pad * 0.42) if float(b) >= 0 else (float(b) - float(e) - pad * 0.42)
                fig.add_annotation(
                    x=lbl,
                    y=y_ann,
                    text=f"<b>{float(b):+.2f}%</b><br>p={float(pv):.3f}",
                    showarrow=False,
                    font=dict(size=11, color=TEXT_PRIMARY),
                    yanchor="bottom" if float(b) >= 0 else "top",
                )
            fig.add_hline(y=0, line_color="#475569", line_width=1)
            apply_plotly_layout(fig, height=350, margin=dict(l=48, r=16, t=30, b=44), show_legend=False)
            fig.update_yaxes(title_text="Hệ số β (% lợi suất Y khi X tăng +1 SD)", range=[y_lo - pad * 1.45, y_hi + pad * 1.45])
            st.plotly_chart(fig, use_container_width=True, key="lab_a_lag_bar")
            st.caption("Màu cột: Đỏ / Xanh ngọc = Tín hiệu rõ (★★) · Vàng cam = Tín hiệu yếu (★) · Xám = Nhiễu.")

        lag_title_span = (
            f"{lags_used[0]} → {lags_used[-1]} tuần" if freq == "W" else f"{lags_used[0]} → {lags_used[-1]} phiên"
        )
        render_chart_card(
            title=f"Biểu đồ 1 · Phản ứng Giá theo từng Độ trễ ({lag_title_span})",
            subtitle=f"{res['x_label']} → {res['y_label']} ({res['actual_start']} → {res['actual_end']})",
            render_body_fn=_draw_lag_profile,
            help_parts={
                "why": "Xác định xem yếu tố vĩ mô phản ánh vào giá cổ phiếu ngay trong kỳ (k = 0), sau 1 phiên hay kéo dài qua nhiều phiên kế tiếp.",
                "how_to_read": (
                    "- **Chiều cao mỗi cột:** Mức tăng (+) hoặc giảm (−) trung bình (%) của cổ phiếu sau từng khoảng thời gian trễ khi yếu tố vĩ mô tăng mạnh 1 độ lệch chuẩn.\n"
                    "- **Thanh sai số đen dọc trên cột:** Vùng dao động tin cậy 95%. Nếu thanh này cắt ngang qua vạch 0 thì chưa đủ cơ sở khẳng định tác động khác 0.\n"
                    "- **Màu cột đồng bộ Ma trận:** Đỏ / Xanh ngọc = Tín hiệu rõ (★★); Vàng cam = Tín hiệu yếu (★); Xám = Nhiễu."
                ),
                "formula_md": (
                    r"Khoảng tin cậy 95%: $\beta \pm 1{,}96 \times \text{SE}_{\text{HAC}}$  " + "\n"
                    r"Ngưỡng màu: $p_{\text{Bonf}} < 0{,}05$ (Đỏ/Xanh ngọc); $p_{\text{HAC}} < 0{,}05$ (Vàng cam); còn lại Xám."
                ),
            },
            key_prefix="lab_a_c1",
        )

    with g2:
        def _draw_scatter() -> None:
            sc: pd.DataFrame = res["scatter_df"]
            fig_s = go.Figure()
            fig_s.add_trace(
                go.Scatter(
                    x=sc["z_x"],
                    y=sc["y"],
                    mode="markers",
                    name="Quan sát thực tế",
                    marker=dict(size=5, color="#0F3D5E", opacity=0.45),
                    hovertemplate="Ngày: %{customdata}<br>Mức biến động X: %{x:.2f} SD<br>Thay đổi Y: %{y:+.2f}%<extra></extra>",
                    customdata=sc["date"].dt.strftime("%d/%m/%Y"),
                )
            )
            x_line = np.linspace(float(sc["z_x"].quantile(0.01)), float(sc["z_x"].quantile(0.99)), 40)
            y_line = float(sc["y"].mean()) + float(best["beta"]) * x_line
            fig_s.add_trace(
                go.Scatter(
                    x=x_line,
                    y=y_line,
                    mode="lines",
                    name=f"Đường xu hướng hồi quy (β={best['beta']:+.3f}%)",
                    line=dict(color="#DC2626", width=2.4),
                )
            )
            fig_s.add_hline(y=0, line_dash="dot", line_color="#CBD5E1")
            fig_s.add_vline(x=0, line_dash="dot", line_color="#CBD5E1")
            apply_plotly_layout(fig_s, height=350, margin=dict(l=46, r=14, t=28, b=44))
            x_short_lbl = MACRO_X_OPTIONS.get(x_col, {}).get("short", res["x_label"])
            fig_s.update_xaxes(title_text=f"Cú sốc {x_short_lbl} (độ lệch chuẩn · {best['lag_label']})")
            fig_s.update_yaxes(title_text=f"Lợi suất {res['y_label']} (%)")
            st.plotly_chart(fig_s, use_container_width=True, key="lab_a_scatter")

        render_chart_card(
            title=f"Biểu đồ 2 · Phân bố Thực tế tại độ trễ mạnh nhất: {best['lag_label']}",
            subtitle=f"{best['n_obs']:,} phiên · Tương quan r = {best['pearson_r']:+.3f} · Đúng chiều khi có cú sốc: {best['win_rate_pct']:.1f}%",
            render_body_fn=_draw_scatter,
            help_parts={
                "why": "Giá trị trung bình có thể chịu ảnh hưởng từ vài phiên biến động cực đoan. Biểu đồ phân tán hiển thị toàn bộ các phiên thực tế để đánh giá độ chặt của xu hướng hồi quy.",
                "how_to_read": (
                    "- **Trục ngang:** Mức biến động bất thường của yếu tố vĩ mô (tính theo số lần độ lệch chuẩn; vùng từ ±1 trở ra là các phiên có cú sốc mạnh).\n"
                    "- **Trục dọc & đường đỏ:** Lợi suất thực tế của cổ phiếu và đường xu hướng hồi quy (dốc lên = cùng chiều, dốc xuống = ngược chiều).\n"
                    "- **Phân bố điểm dàn trải đều quanh trục ngang:** Mức độ liên hệ yếu, yếu tố vĩ mô ít chi phối giá cổ phiếu."
                ),
                "formula_md": (
                    r"Chuẩn hóa: $Z_{X,t-k} = \dfrac{\Delta X_{t-k} - \overline{\Delta X}}{\text{SD}(\Delta X)}$  " + "\n"
                    r"Hệ số tương quan mẫu: $r = \text{Corr}(Z_{X,t-k},\, \Delta Y_t) \in [-1,\, 1]$"
                ),
            },
            key_prefix="lab_a_c2",
        )

    # 3. Chart 3 — Rolling Correlation & First-half vs Second-half Consistency
    def _draw_robustness() -> None:
        r_df: pd.DataFrame = res["rolling_df"]
        c_roll, c_sub = st.columns([0.53, 0.47], gap="medium")
        with c_roll:
            fig_r = go.Figure()
            fig_r.add_trace(
                go.Scatter(
                    x=r_df["date"],
                    y=r_df["rolling_corr"],
                    mode="lines",
                    name=f"Tương quan trượt {res['roll_win']} kỳ",
                    line=dict(color="#0F3D5E", width=2.0),
                    fill="tozeroy",
                    fillcolor="rgba(15, 61, 94, 0.08)",
                )
            )
            fig_r.add_hline(y=0, line_dash="dash", line_color="#DC2626", line_width=1.2)
            apply_plotly_layout(fig_r, height=250, margin=dict(l=42, r=12, t=20, b=32), show_legend=False)
            fig_r.update_yaxes(title_text="Hệ số tương quan r", range=[-0.8, 0.8])
            st.plotly_chart(fig_r, use_container_width=True, key="lab_a_rolling")
        with c_sub:
            st.markdown("**Đối chiếu độ bền: Nửa đầu vs Nửa sau giai đoạn**")
            if res["same_sign_consistent"] and vc == "STRONG":
                st.success("✓ Tín hiệu đáng tin: Cả hai nửa giai đoạn đều giữ **cùng dấu β**.")
            elif res["same_sign_consistent"]:
                st.info("ℹ️ Hai nửa cùng dấu β, nhưng mức ý nghĩa thống kê chung còn yếu — chưa đủ chắc để coi là quy luật ổn định.")
            else:
                st.warning("⚠ Hai nửa giai đoạn **đổi dấu β** — quan hệ không ổn định bền vững qua các chu kỳ.")
            sub_df_clean = res["sub_periods_df"].copy()
            if not sub_df_clean.empty and "Khoảng ngày" in sub_df_clean.columns:
                def _short_rng(s: str) -> str:
                    parts = [p.strip() for p in str(s).split("→")]
                    if len(parts) == 2 and len(parts[0]) >= 10 and len(parts[1]) >= 10:
                        return f"{parts[0][3:5]}/{parts[0][8:10]}–{parts[1][3:5]}/{parts[1][8:10]}"
                    return str(s)
                sub_df_clean["Nửa kỳ"] = (
                    sub_df_clean["Giai đoạn"].replace({"Nửa đầu giai đoạn": "Nửa đầu", "Nửa sau giai đoạn": "Nửa sau"})
                    + " ("
                    + sub_df_clean["Khoảng ngày"].map(_short_rng)
                    + ")"
                )
                sub_df_clean = sub_df_clean.drop(columns=["Giai đoạn", "Khoảng ngày"])
                cols_ord = ["Nửa kỳ", "Số quan sát", "Beta (%/1 SD)", "Tương quan r", "p-value (HAC)"]
                sub_df_clean = sub_df_clean[[c for c in cols_ord if c in sub_df_clean.columns]]
            sub_df_clean = sub_df_clean.rename(
                columns={
                    "Số quan sát": "N",
                    "Beta (%/1 SD)": "β (%)",
                    "Tương quan r": "r",
                    "p-value (HAC)": "p",
                }
            )
            st.dataframe(
                sub_df_clean,
                use_container_width=True,
                height=38 * (len(sub_df_clean) + 1) + 4,
                hide_index=True,
                column_config={
                    "Nửa kỳ": st.column_config.TextColumn("Giai đoạn", width="medium"),
                    "N": st.column_config.NumberColumn("N", width="small"),
                    "β (%)": st.column_config.NumberColumn("β (%)", format="%+.3f", width="small"),
                    "r": st.column_config.NumberColumn("r", format="%+.2f", width="small"),
                    "p": st.column_config.NumberColumn("p", format="%.3f", width="small"),
                },
            )

    render_chart_card(
        title=f"Biểu đồ 3 · Kiểm tra Độ bền qua Thời gian (Cửa sổ trượt {res['roll_win']} kỳ & Chia đôi giai đoạn)",
        subtitle="Kiểm tra xem mối quan hệ có ổn định xuyên suốt nhiều năm không hay chỉ xuất hiện cục bộ trong một giai đoạn ngắn",
        render_body_fn=_draw_robustness,
        help_parts={
            "why": "Kiểm tra tính lặp lại của mối quan hệ qua nhiều chu kỳ, tránh tình trạng tín hiệu chỉ xuất hiện cục bộ trong một giai đoạn ngắn.",
            "how_to_read": (
                "- **Biểu đồ bên trái:** Đường tương quan trượt giữ ổn định phía trên hoặc phía dưới vạch 0 qua nhiều năm thể hiện quan hệ bền vững; dao động liên tục qua lại quanh 0 cho thấy tín hiệu không ổn định.\n"
                "- **Bảng bên phải:** Chia đôi lịch sử thành Nửa đầu và Nửa sau — quan hệ đáng tin cậy khi đạt chuẩn ★★ và cả hai nửa giữ cùng dấu β."
            ),
            "formula_md": (
                r"Kiểm tra điều kiện ổn định dấu: $\hat{\beta}_{\text{nửa 1}} \cdot \hat{\beta}_{\text{nửa 2}} > 0$ và $p_{\text{Bonf}} < 0{,}05$."
            ),
        },
        key_prefix="lab_a_c3",
    )


def render_page5_interactive_lab() -> None:
    """Render Page 5 — Kiểm chứng Độ nhạy Vĩ mô × 27 Ngân hàng (2-Tier Matrix & Deep Lag Audit)."""
    mode = get_active_data_mode()
    _render_exp_a(mode)
