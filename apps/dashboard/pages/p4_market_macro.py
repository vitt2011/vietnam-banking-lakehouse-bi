"""P4 · Động lực Giá, Vĩ mô & Sự kiện Doanh nghiệp (D/W/M Candlesticks, Styler Heatmap Master, Dual-Subplot Macro, Real Disclosures)."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from apps.dashboard.components.chart_card import render_chart_card
from apps.dashboard.components.theme import (
    COLOR_DOWN,
    COLOR_UP,
    DOMAIN_COLORS,
    apply_plotly_layout,
    render_kpi_card,
)
from apps.dashboard.services.query_service import (
    TIER_SEGMENTS,
    get_active_data_mode,
    get_p4_macro_context,
    get_p4_price_series,
    load_bank_momentum_snapshot,
    load_corporate_events,
    load_dim_bank,
    load_disclosures_feed,
    load_macro_daily,
)
from apps.dashboard.services.rule_pass_engine import safe_float


def _render_slicers_and_kpis(
    all_tickers: list[str],
    mom_df: pd.DataFrame,
    macro_df: pd.DataFrame,
    px_df: pd.DataFrame,
) -> tuple[str, str, str]:
    sync_tk = st.session_state.pop("_p4_sync_ticker", None)
    if sync_tk and sync_tk in all_tickers:
        st.session_state["p4_focus_ticker"] = sync_tk
        st.session_state["p4_ticker_select"] = sync_tk

    cur_tk = st.session_state.get("p4_focus_ticker", "TCB")
    if cur_tk not in all_tickers:
        cur_tk = all_tickers[0]
    if "p4_ticker_select" not in st.session_state or st.session_state["p4_ticker_select"] not in all_tickers:
        st.session_state["p4_ticker_select"] = cur_tk
    cur_tf = st.session_state.get("p4_timeframe", "W")
    if cur_tf not in ("D", "W", "M"):
        cur_tf = "W"
    cur_win = st.session_state.get("p4_window", "1Y")
    if cur_win not in ("6M", "1Y", "2Y", "All"):
        cur_win = "1Y"

    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([1.3, 1.4, 1.35, 1.5], vertical_alignment="bottom")
        with c1:
            sel_tk = st.selectbox("Ngân hàng đang soi", options=all_tickers, key="p4_ticker_select")
            if sel_tk != cur_tk:
                st.session_state["p4_focus_ticker"] = sel_tk
                st.rerun()
        with c2:
            tf_labels = {"D": "Ngày (D)", "W": "Tuần (W)", "M": "Tháng (M)"}
            sel_tf = st.segmented_control(
                "Khung thời gian",
                options=["D", "W", "M"],
                default=cur_tf,
                format_func=lambda k: tf_labels[k],
                key="p4_tf_ctrl",
            )
            if sel_tf and sel_tf != cur_tf:
                st.session_state["p4_timeframe"] = sel_tf
                st.rerun()
        with c3:
            sel_win = st.segmented_control(
                "Cửa sổ",
                options=["6M", "1Y", "2Y", "All"],
                default=cur_win,
                key="p4_win_ctrl",
            )
            if sel_win and sel_win != cur_win:
                st.session_state["p4_window"] = sel_win
                st.rerun()
        with c4:
            b1, b2 = st.columns(2)
            with b1:
                if st.button(f"🏛️ Chi tiết {sel_tk}", type="primary", use_container_width=True, key="p4_goto_p6"):
                    st.session_state["previous_page"] = "P4"
                    st.session_state["drilldown_ticker"] = sel_tk
                    st.session_state["active_page"] = "P6"
                    st.rerun()
            with b2:
                if st.button("🔬 Kiểm chứng →", use_container_width=True, key="p4_goto_p5"):
                    st.session_state["active_page"] = "P5"
                    st.rerun()

    # 6 KPIs
    m_row = mom_df[mom_df["ticker"] == sel_tk].iloc[0].to_dict() if (not mom_df.empty and sel_tk in mom_df["ticker"].values) else {}
    last_close = safe_float(px_df["close_price"].iloc[-1]) if not px_df.empty else safe_float(m_row.get("close_price"))
    last_ret = safe_float(px_df["return_pct"].iloc[-1]) if not px_df.empty else None
    ret_pct_val = (last_ret * 100.0) if last_ret is not None else safe_float(m_row.get("ret_1d_pct"))

    rs_3m = safe_float(m_row.get("rs_3m_vs_vnindex_pct"))
    vol_surge = safe_float(m_row.get("volume_surge_ratio"))
    ma_regime = str(m_row.get("ma_regime") or "—")

    m_sorted = macro_df.sort_values("trading_date") if not macro_df.empty else pd.DataFrame()
    sbv_cur = safe_float(m_sorted["sbv_refinancing_rate"].iloc[-1]) if not m_sorted.empty else None
    usd_cur = safe_float(m_sorted["usdvnd_rate"].iloc[-1]) if not m_sorted.empty else None
    m_90 = m_sorted.iloc[max(0, len(m_sorted) - 65)] if not m_sorted.empty else {}
    sbv_prev = safe_float(m_90.get("sbv_refinancing_rate")) if hasattr(m_90, "get") else None
    usd_prev = safe_float(m_90.get("usdvnd_rate")) if hasattr(m_90, "get") else None
    sbv_bps = ((sbv_cur - sbv_prev) * 100.0) if (sbv_cur is not None and sbv_prev is not None) else None
    usd_chg = ((usd_cur / usd_prev - 1.0) * 100.0) if (usd_cur is not None and usd_prev is not None and usd_prev > 0) else None

    kcols = st.columns(6)
    with kcols[0]:
        render_kpi_card(
            f"Giá {sel_tk} ({cur_tf})",
            f"{last_close:,.0f} đ" if last_close is not None else "—",
            f"{ret_pct_val:+.2f}% khung {cur_tf}" if ret_pct_val is not None else "—",
            delta_val=ret_pct_val,
            alert_text="< -5%" if (ret_pct_val is not None and ret_pct_val < -5.0) else None,
            accent_color=DOMAIN_COLORS["P4"],
        )
    with kcols[1]:
        render_kpi_card(
            "Sức mạnh RS (3M)",
            f"{rs_3m:+.1f}%" if rs_3m is not None else "—",
            "Vượt VN-Index" if (rs_3m or 0) >= 0 else "Yếu hơn VN-Index",
            delta_val=rs_3m,
            alert_text="< -8%" if (rs_3m is not None and rs_3m < -8.0) else None,
            accent_color=DOMAIN_COLORS["P4"],
        )
    with kcols[2]:
        render_kpi_card(
            "Đột biến Thanh khoản",
            f"×{vol_surge:.2f}" if vol_surge is not None else "—",
            "So với TB 20 phiên",
            delta_val=(vol_surge - 1.0) if vol_surge is not None else None,
            alert_text="Cạn Vol" if (vol_surge is not None and vol_surge < 0.5) else None,
            accent_color=DOMAIN_COLORS["P4"],
        )
    with kcols[3]:
        render_kpi_card(
            "Xu hướng MA20/50",
            ma_regime.replace(" & ", "/"),
            f"3M: {safe_float(m_row.get('ret_3m_pct'), 0.0):+.1f}%",
            neutral_delta=True,
            alert_text="Dưới MA" if "Dưới" in ma_regime else None,
            accent_color=DOMAIN_COLORS["P4"],
        )
    with kcols[4]:
        render_kpi_card(
            "Lãi suất SBV Refi",
            f"{sbv_cur:.2f}%" if sbv_cur is not None else "—",
            f"{sbv_bps:+.0f} bps (3M)" if sbv_bps is not None else "—",
            neutral_delta=True,
            accent_color=DOMAIN_COLORS["P4"],
        )
    with kcols[5]:
        render_kpi_card(
            "Tỷ giá USD/VND",
            f"{usd_cur:,.0f} đ" if usd_cur is not None else "—",
            f"{usd_chg:+.2f}% (3M)" if usd_chg is not None else "—",
            delta_val=usd_chg,
            invert_color=True,
            alert_text="> +2.5%" if (usd_chg is not None and usd_chg > 2.5) else None,
            accent_color=DOMAIN_COLORS["P4"],
        )

    return sel_tk, cur_tf, cur_win


@st.fragment
def _render_q4_1_candlestick(ticker: str, timeframe: str, window: str, px_df: pd.DataFrame) -> None:
    ev_df = load_corporate_events()

    def _body():
        if px_df.empty:
            st.info("Chưa có dữ liệu nến cho khung thời gian này.")
            return

        fig = make_subplots(
            rows=2,
            cols=1,
            shared_xaxes=True,
            row_heights=[0.70, 0.30],
            vertical_spacing=0.05,
            specs=[[{"secondary_y": False}], [{"secondary_y": True}]],
        )
        fig.add_trace(
            go.Candlestick(
                x=px_df["date"],
                open=px_df["open_price"],
                high=px_df["high_price"],
                low=px_df["low_price"],
                close=px_df["close_price"],
                name=ticker,
                increasing_line_color=COLOR_UP,
                decreasing_line_color=COLOR_DOWN,
            ),
            row=1, col=1,
        )
        if "sma_20" in px_df.columns:
            fig.add_trace(go.Scatter(x=px_df["date"], y=px_df["sma_20"], mode="lines", name="MA20", line=dict(color="#2563EB", width=1.4)), row=1, col=1)
        if "sma_50" in px_df.columns:
            fig.add_trace(go.Scatter(x=px_df["date"], y=px_df["sma_50"], mode="lines", name="MA50", line=dict(color="#F59E0B", width=1.4)), row=1, col=1)

        # Dividend exright markers inside window
        if not ev_df.empty:
            ev_tk = ev_df[(ev_df["ticker"] == ticker)].dropna(subset=["exright_date"]).copy()
            ev_tk["dt"] = pd.to_datetime(ev_tk["exright_date"])
            min_d, max_d = pd.to_datetime(px_df["date"]).min(), pd.to_datetime(px_df["date"]).max()
            ev_tk = ev_tk[(ev_tk["dt"] >= min_d) & (ev_tk["dt"] <= max_d)]
            if not ev_tk.empty:
                px_dates = pd.to_datetime(px_df["date"])
                marker_x, marker_y, marker_txt = [], [], []
                for _, er in ev_tk.iterrows():
                    idx = (px_dates - er["dt"]).abs().idxmin()
                    marker_x.append(px_df.loc[idx, "date"])
                    marker_y.append(float(px_df.loc[idx, "low_price"]) * 0.96)
                    marker_txt.append(str(er.get("event_title") or "GDKHQ"))
                fig.add_trace(
                    go.Scatter(
                        x=marker_x, y=marker_y, mode="markers", name="Ngày GDKHQ",
                        marker=dict(symbol="triangle-up", size=9, color="#7C3AED"),
                        text=marker_txt, hovertemplate="<b>GDKHQ</b><br>%{x|%d/%m/%Y}<br>%{text}<extra></extra>",
                    ),
                    row=1, col=1,
                )

        vol_colors = [COLOR_UP if (r >= 0 if pd.notna(r) else True) else COLOR_DOWN for r in px_df["return_pct"]]
        fig.add_trace(go.Bar(x=px_df["date"], y=px_df["volume"], name="Khối lượng", marker_color=vol_colors, opacity=0.55), row=2, col=1, secondary_y=False)
        if "rs_vs_vnindex" in px_df.columns and px_df["rs_vs_vnindex"].notna().any():
            rs_s = px_df["rs_vs_vnindex"].dropna()
            rs_norm = px_df["rs_vs_vnindex"] / float(rs_s.iloc[0]) * 100.0
            fig.add_trace(go.Scatter(x=px_df["date"], y=rs_norm, mode="lines", name="RS vs VNI (=100)", line=dict(color=DOMAIN_COLORS["P4"], width=1.8)), row=2, col=1, secondary_y=True)

        fig.update_layout(xaxis_rangeslider_visible=False)
        apply_plotly_layout(fig, height=295, margin=dict(l=44, r=34, t=20, b=26), show_legend=True)
        fig.update_yaxes(title_text="Giá (đ)", row=1, col=1)
        fig.update_yaxes(title_text="Vol", row=2, col=1, secondary_y=False)
        fig.update_yaxes(title_text="RS", row=2, col=1, secondary_y=True)
        st.plotly_chart(fig, use_container_width=True, key=f"p4_q41_{ticker}_{timeframe}_{window}")

    render_chart_card(
        title=f"Xu hướng giá & dòng tiền của {ticker} theo khung {timeframe} đang ra sao?",
        subtitle="Nến OHLCV + MA20/MA50 + Mốc GDKHQ (tam giác tím) + Khối lượng & Sức mạnh RS vs VN-Index.",
        help_parts={
            "anatomy": (
                "Biểu đồ kỹ thuật **3 tầng đồng trục thời gian** theo khung nến Ngày (`D`), Tuần (`W`) hoặc Tháng (`M`): "
                "**(1)** Nến OHLCV kèm hai đường trung bình trượt `MA20` / `MA50` và tam giác tím đánh dấu ngày giao dịch không hưởng quyền (`GDKHQ`); "
                "**(2)** Cột khối lượng khớp lệnh kèm đường trung bình 20 kỳ (`Vol MA20`); "
                "**(3)** Đường sức mạnh tương đối (`RS vs VN-Index`)."
            ),
            "how_to_read": (
                "- **Khung trên (Xu hướng giá):** Vị trí giá đóng cửa tương quan với `MA20` và `MA50` phản ánh xu thế ngắn và trung hạn.\n"
                "- **Khung giữa (Dòng tiền):** Cột khối lượng vượt đường `Vol MA20` cho biết phiên bứt phá hoặc nhịp giảm có thanh khoản đi kèm.\n"
                "- **Khung dưới (Relative Strength):** Đường `RS` dốc lên nghĩa là mã đang tăng mạnh hơn (hoặc giảm ít hơn) VN-Index trong giai đoạn quan sát."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** Trên thị trường VN, khối lượng $\\ge 1.5\\times$ bình quân 20 phiên thường phản ánh sự gia tăng rõ rệt của dòng tiền tham gia.\n"
                "- **Lưu ý dễ hiểu sai:** Dữ liệu giá đã **điều chỉnh kỹ thuật** cho cổ tức và phát hành thêm tại các mốc tam giác tím (GDKHQ), nên giá lịch sử có thể thấp hơn giá khớp lệnh thực tế tại thời điểm quá khứ."
            ),
            "formula": (
                r"- **Đường trung bình trượt $N$ kỳ:** $\text{MA}_N(t) = \frac{1}{N}\sum_{k=0}^{N-1}\text{Close}_{t-k}$." + "\n"
                r"- **Sức mạnh tương đối chuẩn hóa:** $\text{RS}_t = 100 \times \frac{\text{Close}^{\text{bank}}_t / \text{Close}^{\text{bank}}_{t_0}}{\text{VNIndex}_t / \text{VNIndex}_{t_0}}$."
            ),
            "cross_check": (
                "Đối chiếu diễn biến kỹ thuật trên khung `W/M` với định giá **P/B vs ROE** ở **Sàng lọc** và bối cảnh **Lãi suất SBV / USD-VND** bên dưới."
            ),
        },
        render_body_fn=_body,
        key_prefix="q41",
    )


def _heatmap_cell_bg(val: object) -> str:
    v = safe_float(val)
    if v is None:
        return ""
    if v >= 10.0:
        return "background-color: #86EFAC; color: #14532D; font-weight: 700;"
    if v >= 3.0:
        return "background-color: #DCFCE7; color: #14532D; font-weight: 600;"
    if v > 0.0:
        return "background-color: #F0FDF4; color: #166534;"
    if v <= -10.0:
        return "background-color: #FCA5A5; color: #7F1D1D; font-weight: 700;"
    if v <= -3.0:
        return "background-color: #FEE2E2; color: #991B1B; font-weight: 600;"
    return "background-color: #FFF1F2; color: #991B1B;"


def _render_q4_2_momentum_styler(mom_df: pd.DataFrame) -> None:
    def _body():
        if mom_df.empty:
            st.info("Chưa có dữ liệu hiệu suất 27 ngân hàng.")
            return

        sub = mom_df.sort_values("ret_1m_pct", ascending=False).reset_index(drop=True)
        disp = pd.DataFrame(
            {
                "Mã": sub["ticker"],
                "Nhóm": sub["tier_segment"],
                "1W %": sub["ret_1w_pct"].round(1),
                "1M %": sub["ret_1m_pct"].round(1),
                "3M %": sub["ret_3m_pct"].round(1),
                "YTD %": sub["ret_ytd_pct"].round(1),
                "Vol/20D": sub["volume_surge_ratio"].round(2),
            }
        )
        heat_cols = ["1W %", "1M %", "3M %", "YTD %"]
        styled = disp.style.map(_heatmap_cell_bg, subset=heat_cols).format(
            {"1W %": "{:+.1f}%", "1M %": "{:+.1f}%", "3M %": "{:+.1f}%", "YTD %": "{:+.1f}%", "Vol/20D": "×{:.2f}"},
            na_rep="—",
        )
        # User Note #1: st.dataframe(selection_mode="single-row") with Styler Heatmap colors for easy clicking!
        event = st.dataframe(
            styled,
            use_container_width=True,
            height=295,
            hide_index=True,
            selection_mode="single-row",
            on_select="rerun",
            key="p4_q42_heatmap_table",
        )
        sel_rows = event.selection.get("rows", []) if hasattr(event, "selection") else []
        sig = tuple(sel_rows)
        if sig != st.session_state.get("_p4_q42_sig"):
            st.session_state["_p4_q42_sig"] = sig
            if sel_rows:
                new_tk = str(disp.iloc[sel_rows[0]]["Mã"])
                st.session_state["p4_focus_ticker"] = new_tk
                st.session_state["_p4_sync_ticker"] = new_tk
                st.rerun()

    render_chart_card(
        title="Bảng nhiệt Hiệu suất 27 Ngân hàng Đa khung (Click dòng để soi)",
        subtitle="Tô màu Heatmap từng ô qua 1 Tuần · 1 Tháng · 3 Tháng · YTD & Vol/20D · Sắp xếp theo 1M giảm dần.",
        help_parts={
            "anatomy": (
                "Bảng ma trận nhiệt tổng hợp biến động giá của toàn bộ **27 ngân hàng** qua **4 khung thời gian** "
                "(`1W`, `1M`, `3M`, `YTD`) kèm hệ số thanh khoản **Vol/20D**, sắp xếp mặc định theo hiệu suất `1M` giảm dần."
            ),
            "how_to_read": (
                "- **Xanh đậm đồng bộ từ `1W` đến `3M`/`YTD`:** Mã đang duy trì nhịp tăng bền qua nhiều khung.\n"
                "- **Khung `3M` đỏ/nhạt nhưng `1W` chuyển xanh kèm `Vol/20D > 1.3x`:** Mã có dấu hiệu dòng tiền quay lại ngắn hạn.\n"
                "- **Nhấp chọn 1 dòng:** Toàn bộ trang Thị trường (biểu đồ nến, vĩ mô và lịch công bố) tự động chuyển sang ngân hàng đó."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** Mức biến động $\\ge +3\\%$ và $\\ge +10\\%$ được tô các cấp độ xanh tăng dần; $\\le -3\\%$ và $\\le -10\\%$ tô các cấp độ đỏ tương ứng.\n"
                "- **Lưu ý dễ hiểu sai:** Phép đo `1W` (`5 phiên`) và `1M` (`~21 phiên`) tính theo số phiên giao dịch thực tế thay vì ngày dương lịch."
            ),
            "formula": (
                r"- **Tỷ suất đa khung ($k \in \{5, 21, 63\}$ phiên hoặc đầu năm YTD):** $R_k = \left(\frac{\text{AdjClose}_T}{\text{AdjClose}_{T-k}} - 1\right) \times 100\%$." + "\n"
                r"- **Vol/20D:** $\frac{\text{Volume}_T}{\overline{\text{Volume}}_{20\text{ phiên}}}$."
            ),
            "cross_check": (
                "Nhấp vào dòng mã biến động nổi bật để kiểm tra tin tức/công bố mới nhất ở khung bên cạnh và ở trang **Tin tức**."
            ),
        },
        render_body_fn=_body,
        key_prefix="q42",
    )


def _render_q4_3_macro_dual_subplot(ticker: str, window: str, macro_ctx: pd.DataFrame) -> None:
    def _body():
        if macro_ctx.empty:
            st.info("Chưa có dữ liệu vĩ mô đồng bộ.")
            return

        fig = make_subplots(
            rows=2,
            cols=1,
            shared_xaxes=True,
            row_heights=[0.54, 0.46],
            vertical_spacing=0.10,
            specs=[[{"secondary_y": False}], [{"secondary_y": True}]],
        )
        fig.add_trace(go.Scatter(x=macro_ctx["trading_date"], y=macro_ctx["bank_idx"], mode="lines", name=f"{ticker} (=100)", line=dict(color=DOMAIN_COLORS["P4"], width=2.3)), row=1, col=1)
        fig.add_trace(go.Scatter(x=macro_ctx["trading_date"], y=macro_ctx["vnfin_idx"], mode="lines", name="VNFIN (=100)", line=dict(color="#0F3D5E", width=1.6)), row=1, col=1)
        fig.add_trace(go.Scatter(x=macro_ctx["trading_date"], y=macro_ctx["vnindex_idx"], mode="lines", name="VN-Index (=100)", line=dict(color="#94A3B8", width=1.4, dash="dash")), row=1, col=1)

        # Bottom subplot: STRICTLY separated axes so SBV % is never crushed against VN-Index
        fig.add_trace(
            go.Scatter(x=macro_ctx["trading_date"], y=macro_ctx["sbv_refinancing_rate"], mode="lines", name="Lãi suất SBV (%)", line=dict(color="#0D6E5D", width=2.2, shape="hv")),
            row=2, col=1, secondary_y=False,
        )
        fig.add_trace(
            go.Scatter(x=macro_ctx["trading_date"], y=macro_ctx["usdvnd_rate"], mode="lines", name="USD/VND", line=dict(color="#BE185D", width=1.8)),
            row=2, col=1, secondary_y=True,
        )
        apply_plotly_layout(fig, height=295, margin=dict(l=42, r=46, t=22, b=28), show_legend=True)
        fig.update_yaxes(title_text="Gốc = 100", row=1, col=1)
        fig.update_yaxes(title_text="SBV (%)", row=2, col=1, secondary_y=False)
        fig.update_yaxes(title_text="USD/VND", row=2, col=1, secondary_y=True)
        st.plotly_chart(fig, use_container_width=True, key=f"p4_q43_macro_{ticker}_{window}")

    render_chart_card(
        title=f"Giá {ticker} biến động ra sao khi lãi suất SBV & tỷ giá USD/VND đổi chiều? (Tách 2 trục)",
        subtitle="Khung trên: Diễn biến Giá NH vs VNFIN & VN-Index (=100) · Khung dưới: SBV (%) vs Tỷ giá USD/VND tách thang đo.",
        help_parts={
            "anatomy": (
                "Biểu đồ **2 tầng đồng trục thời gian** đối chiếu chuyển động giá cổ phiếu với hai biến vĩ mô nội địa trọng yếu của ngành ngân hàng: "
                "tầng trên đặt `{ticker}`, chỉ số ngành **VNFIN** và **VN-Index** quy về cùng gốc `100`; "
                "tầng dưới **tách 2 trục Y riêng biệt** cho **Lãi suất tái cấp vốn NHNN (SBV %)** dạng bậc thang và **Tỷ giá USD/VND**."
            ),
            "how_to_read": (
                "- **So tầng trên với tầng dưới tại các điểm ngoặt:** Quan sát phản ứng đồng pha hoặc độ trễ của nhóm cổ phiếu ngân hàng khi đường bậc thang `SBV (%)` thay đổi hoặc khi `USD/VND` bước vào nhịp tăng nhanh.\n"
                "- **Tách 2 trục tầng dưới:** Giúp quan sát đồng thời độ dốc của tỷ giá (~`24.000–26.000` đ) và các bước nhảy điều hành lãi suất (`4%–6%`) mà không làm biến dạng thang đo."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** Tỷ giá biến động quanh biên $< 2.5\\%\\text{/năm}$ thường gắn với mặt bằng thanh khoản ổn định; biến động nhanh trên $+3\\%$ trong vài tháng hay đi kèm áp lực thanh khoản liên ngân hàng.\n"
                "- **Lưu ý dễ hiểu sai:** Sự trùng hợp trên đồ thị thời gian không đồng nghĩa quan hệ nhân quả — phần kiểm định có độ trễ thống kê nằm ở trang **Kiểm chứng**."
            ),
            "formula": (
                r"- **Chuỗi chỉ số tầng trên:** $I_t = 100 \times \frac{P_t}{P_{t_0}}$ (cửa sổ đang lọc)." + "\n"
                r"- **Chuỗi vĩ mô tầng dưới:** Lãi suất điều hành SBV dạng step (`shape='hv'`) giữ nguyên giá trị giữa các kỳ điều chỉnh; chuỗi USD/VND đã qua khử nhiễu ngày nghỉ."
            ),
            "cross_check": (
                "Mở trang **🔬 Kiểm chứng (Mô hình 1: HAC Lead-Lag)** để xem kiểm định thống kê 42 cặp biến vĩ mô–trễ nào đạt ngưỡng ý nghĩa thực nghiệm (`FDR q < 0.10`)."
            ),
        },
        render_body_fn=_body,
        key_prefix="q43",
    )


@st.fragment
def _render_q4_4_catalysts_fragment(ticker: str) -> None:
    ev_df = load_corporate_events()
    disc_df = load_disclosures_feed()

    def _body():
        bm = st.segmented_control(
            "Dòng sự kiện",
            options=["Lịch Cổ tức & Quyền", "Kho Công bố Thông tin & PDF"],
            default="Lịch Cổ tức & Quyền",
            key="p4_q44_bm",
            label_visibility="collapsed",
        )
        if (bm or "").startswith("Lịch"):
            sub_ev = ev_df[ev_df["ticker"] == ticker].sort_values("exright_date", ascending=False, na_position="last").head(30) if not ev_df.empty else pd.DataFrame()
            if sub_ev.empty:
                st.info(f"Chưa ghi nhận lịch sự kiện doanh nghiệp cho {ticker}.")
                return
            disp_ev = pd.DataFrame(
                {
                    "Ngày GDKHQ": sub_ev["exright_date"],
                    "Loại": sub_ev["event_type"],
                    "Sự kiện": sub_ev["event_title"],
                    "Tiền/CP (đ)": sub_ev["value_per_share"].apply(lambda v: f"{float(v):,.0f}" if pd.notna(v) and float(v) > 0 else "—"),
                    "Tỷ lệ CP": sub_ev["exercise_ratio"].apply(lambda v: f"{float(v):g}" if pd.notna(v) and float(v) > 0 else "—"),
                }
            )
            st.dataframe(disp_ev, use_container_width=True, height=255, hide_index=True)
        else:
            c_tog, c_cnt = st.columns([1.4, 1.0], vertical_alignment="center")
            with c_tog:
                only_pdf = st.checkbox("Chỉ hiện tin có file PDF đính kèm", value=False, key="p4_q44_only_pdf")
            sub_d = disc_df[disc_df["ticker"] == ticker].copy() if not disc_df.empty else pd.DataFrame()
            if only_pdf and not sub_d.empty:
                sub_d = sub_d[sub_d["has_attachment_pdf"] == True]
            sub_d = sub_d.sort_values("full_date", ascending=False).head(40)
            with c_cnt:
                st.caption(f"Hiển thị **{len(sub_d)}** văn bản chính thức ({ticker})")
            if sub_d.empty:
                st.info("Không có văn bản khớp bộ lọc.")
                return
            disp_d = pd.DataFrame(
                {
                    "Ngày": pd.to_datetime(sub_d["full_date"]).dt.strftime("%Y-%m-%d"),
                    "Phân loại": sub_d["category_name"],
                    "Tiêu đề": sub_d["title"],
                    "Link PDF": sub_d["attachment_pdf_url"].fillna(sub_d["source_url"]),
                }
            )
            st.dataframe(
                disp_d,
                use_container_width=True,
                height=225,
                hide_index=True,
                column_config={"Link PDF": st.column_config.LinkColumn("Link PDF", display_text="📄 Mở PDF")},
            )

    render_chart_card(
        title=f"Lịch cổ tức & Kho công bố thông tin BCTC của {ticker}",
        subtitle="Văn bản công bố chính thức từ HOSE/HNX/UPCoM và các ngân hàng.",
        help_parts={
            "anatomy": (
                "Thẻ tích hợp **2 tab dữ liệu sự kiện doanh nghiệp**: "
                "**Tab 1 (`Lịch Cổ tức & Quyền`)** liệt kê các mốc ngày giao dịch không hưởng quyền (`GDKHQ`), tỷ lệ chia tiền mặt/cổ phiếu; "
                "**Tab 2 (`Công bố thông tin & PDF`)** truy xuất các văn bản chính thức từ HOSE/HNX/UPCoM và gắn link mở trực tiếp file PDF gốc."
            ),
            "how_to_read": (
                "- Kiểm tra **Ngày GDKHQ** ở Tab 1 để đối chiếu với các tam giác tím xuất hiện trên biểu đồ nến OHLCV.\n"
                "- Ở Tab 2, có thể bật lọc chỉ xem các văn bản đính kèm PDF (Nghị quyết ĐHĐCĐ, BCTC, giải trình biến động lợi nhuận, thay đổi nhân sự)."
            ),
            "thresholds_caveats": (
                "- **Lưu ý dễ hiểu sai:** Ngày GDKHQ là ngày giá tham chiếu bị **điều chỉnh giảm kỹ thuật** tương ứng phần cổ tức, không phải phiên giảm giá do lực bán; cổ tức cổ phiếu giúp tăng vốn điều lệ nhưng pha loãng số lượng cổ phiếu."
            ),
            "formula": (
                r"- **Chuẩn khớp nối sự kiện:** Tách nhóm `CASH` (cổ tức tiền mặt) và `STOCK` (cổ tức cổ phiếu / thưởng) theo ngày GDKHQ để tính lợi suất bất thường quanh sự kiện."
            ),
            "cross_check": (
                "Đối chiếu tại trang **🔬 Kiểm chứng (Mô hình 3: Event Study)** xem phản ứng giá tích lũy `[-10D, +20D]` quanh ngày GDKHQ của nhóm NH có vượt VN-Index một cách có ý nghĩa thống kê hay không."
            ),
        },
        render_body_fn=_body,
        key_prefix="q44",
    )


def render_p4() -> None:
    mode = get_active_data_mode()
    dim = load_dim_bank(mode)
    all_tickers = sorted(dim["ticker"].tolist()) if not dim.empty else ["TCB"]

    mom_df = load_bank_momentum_snapshot(mode)
    macro_df = load_macro_daily(mode)

    cur_tk = st.session_state.get("p4_focus_ticker", "TCB")
    if cur_tk not in all_tickers:
        cur_tk = all_tickers[0]
    cur_tf = st.session_state.get("p4_timeframe", "W")
    cur_win = st.session_state.get("p4_window", "1Y")

    px_df = get_p4_price_series(cur_tk, cur_tf, cur_win, mode)
    sel_tk, sel_tf, sel_win = _render_slicers_and_kpis(all_tickers, mom_df, macro_df, px_df)
    if sel_tk != cur_tk or sel_tf != cur_tf or sel_win != cur_win:
        px_df = get_p4_price_series(sel_tk, sel_tf, sel_win, mode)

    macro_ctx = get_p4_macro_context(sel_tk, sel_win, mode)

    r1_l, r1_r = st.columns([0.56, 0.44])
    with r1_l:
        _render_q4_1_candlestick(sel_tk, sel_tf, sel_win, px_df)
    with r1_r:
        _render_q4_2_momentum_styler(mom_df)

    r2_l, r2_r = st.columns([0.56, 0.44])
    with r2_l:
        _render_q4_3_macro_dual_subplot(sel_tk, sel_win, macro_ctx)
    with r2_r:
        _render_q4_4_catalysts_fragment(sel_tk)
