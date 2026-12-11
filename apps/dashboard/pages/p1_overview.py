"""P1 · Toàn cảnh Ngành & Diễn biến Phiên (Overview + 1-Master Cross-Filter)."""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from apps.dashboard.components.chart_card import render_chart_card
from apps.dashboard.components.filters import render_active_filter_chips
from apps.dashboard.components.pulse_strip import render_market_pulse_strip
from apps.dashboard.components.theme import (
    COLOR_DOWN,
    COLOR_UP,
    DOMAIN_COLORS,
    TEXT_MUTED,
    TEXT_SECONDARY,
    apply_plotly_layout,
    format_pdf_note_label,
    render_kpi_card,
)
from apps.dashboard.services.query_service import (
    TIER_SEGMENTS,
    get_active_data_mode,
    get_available_quarters,
    get_market_pulse_summary,
    get_quarter_panel,
)


def _render_slicers_and_kpis(df_scope: pd.DataFrame, pulse: dict) -> str:
    quarters = get_available_quarters(get_active_data_mode())
    cur_q = st.session_state.get("global_quarter", quarters[0])
    if cur_q not in quarters:
        cur_q = quarters[0]

    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([1.2, 2.2, 1.5, 1.2], vertical_alignment="bottom")
        with c1:
            chosen_q = st.selectbox("Kỳ BCTC hợp nhất", options=quarters, index=quarters.index(cur_q), key="p1_q_select")
            if chosen_q != st.session_state.get("global_quarter"):
                st.session_state["global_quarter"] = chosen_q
                st.rerun()
        with c2:
            cur_tiers = st.session_state.get("global_tier_filter", TIER_SEGMENTS)
            chosen_tiers = st.multiselect("Phân khúc Ngân hàng", options=TIER_SEGMENTS, default=cur_tiers, key="p1_tier_select")
            if chosen_tiers != cur_tiers:
                st.session_state["global_tier_filter"] = chosen_tiers or TIER_SEGMENTS
                st.rerun()
        with c3:
            st.text_input("Tìm nhanh mã / tên NH (lọc Bảng xếp hạng)", key="p1_search_ticker", placeholder="VD: VCB, TCB, MB...")
        with c4:
            if st.button("⚖️ Sang Sàng lọc →", use_container_width=True, type="primary"):
                st.session_state["active_page"] = "P2"
                st.rerun()

    render_active_filter_chips([("Nhóm phân khúc", "p1_cross_tier")], key_prefix="p1")
    render_market_pulse_strip(pulse, quarter=chosen_q)

    # 6 Industry KPIs
    tot_assets_t = float(df_scope["total_assets"].sum() / 1e12) if not df_scope.empty else 0.0
    prev_assets_t = float(df_scope["yoy_total_assets"].sum() / 1e12) if not df_scope.empty else 0.0
    assets_yoy = ((tot_assets_t / prev_assets_t - 1.0) * 100.0) if prev_assets_t > 0 else None

    tot_npat_t = float(df_scope["net_profit_after_tax"].sum() / 1e12) if not df_scope.empty else 0.0
    prev_npat_t = float(df_scope["yoy_npat"].sum() / 1e12) if not df_scope.empty else 0.0
    npat_yoy = ((tot_npat_t - prev_npat_t) / abs(prev_npat_t) * 100.0) if abs(prev_npat_t) > 1e-6 else None

    med_roe = float(df_scope["roe_pct"].median()) if df_scope["roe_pct"].notna().any() else 0.0
    med_roe_d = float(df_scope["roe_qoq_bps"].median()) if df_scope["roe_qoq_bps"].notna().any() else None

    med_nim = float(df_scope["nim_pct"].median()) if df_scope["nim_pct"].notna().any() else 0.0
    med_nim_d = float(df_scope["nim_qoq_bps"].median()) if df_scope["nim_qoq_bps"].notna().any() else None

    loans_sum = float(df_scope["loans_to_customers"].sum())
    npl_wt = float(df_scope["estimated_npl_amount"].sum() / loans_sum * 100.0) if loans_sum > 0 else 0.0
    med_npl_d = float(df_scope["npl_qoq_bps"].median()) if df_scope["npl_qoq_bps"].notna().any() else None

    med_llr = float(df_scope["llr_pct"].median()) if df_scope["llr_pct"].notna().any() else 0.0
    med_llr_d = float(df_scope["llr_qoq_pct"].median()) if df_scope["llr_qoq_pct"].notna().any() else None

    kcols = st.columns(6)
    with kcols[0]:
        render_kpi_card(
            "Tổng Tài sản Ngành",
            f"{tot_assets_t:,.1f} nghìn tỷ",
            f"{'▲' if (assets_yoy or 0) >= 0 else '▼'} {assets_yoy:+.1f}% YoY" if assets_yoy is not None else "— YoY",
            delta_val=assets_yoy,
            help_text="Tổng quy mô tài sản của các ngân hàng đang lọc; phản ánh thị phần cho vay & đầu tư toàn hệ thống.",
            accent_color=DOMAIN_COLORS["P1"],
        )
    with kcols[1]:
        render_kpi_card(
            "LNST Quý Toàn Ngành",
            f"{tot_npat_t:,.1f} nghìn tỷ",
            f"{'▲' if (npat_yoy or 0) >= 0 else '▼'} {npat_yoy:+.1f}% YoY" if npat_yoy is not None else "— YoY",
            delta_val=npat_yoy,
            alert_text="ÂM YoY" if (npat_yoy is not None and npat_yoy < 0) else None,
            help_text="Lợi nhuận sau thuế thực kiếm trong quý của nhóm ngân hàng đang lọc.",
            accent_color=DOMAIN_COLORS["P1"],
        )
    with kcols[2]:
        render_kpi_card(
            "ROE Trung vị Ngành",
            f"{med_roe:.1f}%",
            f"{'▲' if (med_roe_d or 0) >= 0 else '▼'} {med_roe_d:+.0f} bps QoQ" if med_roe_d is not None else "— QoQ",
            delta_val=med_roe_d,
            alert_text="< 12%" if med_roe < 12.0 else None,
            help_text="Tỷ suất sinh lời trên vốn chủ sở hữu; ngân hàng tốt ở VN thường duy trì > 15%.",
            accent_color=DOMAIN_COLORS["P1"],
        )
    with kcols[3]:
        render_kpi_card(
            "NIM Trung vị Ngành",
            f"{med_nim:.2f}%",
            f"{'▲' if (med_nim_d or 0) >= 0 else '▼'} {med_nim_d:+.0f} bps QoQ" if med_nim_d is not None else "— QoQ",
            delta_val=med_nim_d,
            alert_text="< 2.8%" if med_nim < 2.8 else None,
            help_text="Biên lãi ròng = chênh lệch giữa lãi cho vay và lãi huy động trên tổng tài sản sinh lời.",
            accent_color=DOMAIN_COLORS["P1"],
        )
    with kcols[4]:
        render_kpi_card(
            "NPL TB Có Trọng số",
            f"{npl_wt:.2f}%",
            f"{'▲' if (med_npl_d or 0) >= 0 else '▼'} {med_npl_d:+.0f} bps QoQ" if med_npl_d is not None else "— QoQ",
            delta_val=med_npl_d,
            invert_color=True,
            alert_text="> 2.5%" if npl_wt > 2.5 else None,
            help_text="Tỷ lệ nợ xấu nhóm 3–5 trên tổng dư nợ; tăng cao báo hiệu rủi ro trích lập ăn mòn lợi nhuận.",
            accent_color=DOMAIN_COLORS["P1"],
        )
    with kcols[5]:
        render_kpi_card(
            "LLR Trung vị (Bao phủ)",
            f"{med_llr:.1f}%",
            f"{'▲' if (med_llr_d or 0) >= 0 else '▼'} {med_llr_d:+.1f} đpt QoQ" if med_llr_d is not None else "— QoQ",
            delta_val=med_llr_d,
            alert_text="< 70%" if med_llr < 70.0 else None,
            help_text="Quỹ dự phòng đang có bằng bao nhiêu % số nợ xấu; > 100% nghĩa là đủ tiền đắp hết nợ xấu hiện tại.",
            accent_color=DOMAIN_COLORS["P1"],
        )
    return chosen_q


def _render_q1_1_treemap(df_scope: pd.DataFrame) -> None:
    if df_scope.empty:
        st.info("Không có dữ liệu phù hợp bộ lọc.")
        return
    sub = df_scope.dropna(subset=["total_assets", "roe_pct"]).copy()
    sub["assets_tr"] = sub["total_assets"] / 1e12
    so_pct = float(sub.loc[sub["tier_segment"] == "Quốc doanh", "total_assets"].sum() / max(sub["total_assets"].sum(), 1.0) * 100.0)
    med_roe = float(sub["roe_pct"].median())

    def _body():
        fig = px.treemap(
            sub,
            path=["tier_segment", "ticker"],
            values="assets_tr",
            color="roe_pct",
            color_continuous_scale=["#DC2626", "#FEF3C7", "#0D6E5D"],
            color_continuous_midpoint=med_roe,
            hover_data={"assets_tr": ":.1f", "roe_pct": ":.1f", "pb_ratio": ":.2f"},
        )
        fig.update_traces(
            texttemplate="<b>%{label}</b><br>%{value:,.0f}k tỷ",
            hovertemplate="<b>%{label}</b><br>Tài sản: %{value:,.1f} nghìn tỷ<br>ROE: %{color:.1f}%<extra></extra>",
        )
        apply_plotly_layout(fig, height=285, margin=dict(l=4, r=4, t=8, b=4), show_legend=False)
        fig.update_coloraxes(showscale=False)
        st.plotly_chart(fig, use_container_width=True, key="p1_q1_1_treemap")

    render_chart_card(
        title="Ngân hàng nào nắm thị phần tài sản lớn nhất ngành? (Nghìn tỷ & ROE)",
        subtitle=f"Nhóm Quốc doanh chiếm {so_pct:.1f}% tổng tài sản đang hiển thị · Ô càng xanh ROE càng cao.",
        help_parts={
            "anatomy": (
                "Biểu đồ Treemap biểu diễn đồng thời **2 chiều thông tin** của 27 ngân hàng đang lọc: "
                "**diện tích mỗi ô** tỷ lệ thuận với Tổng tài sản (`nghìn tỷ đồng`), còn **thang màu từ cam → vàng nhạt → xanh** "
                "biểu thị mức sinh lời vốn chủ sở hữu (`ROE %`), chia thành 3 phân khúc: **Quốc doanh**, **TMCP Lớn** và **TMCP Khác**."
            ),
            "how_to_read": (
                "- **Ô lớn + màu xanh đậm:** Ngân hàng quy mô tài sản dẫn đầu đồng thời duy trì hiệu suất sinh lời trên vốn chủ sở hữu cao.\n"
                "- **Ô lớn + màu vàng/cam nhạt:** Quy mô bảng cân đối lớn nhưng ROE đang thấp hơn mặt bằng chung (thường do dự phòng cao hoặc biên lãi mỏng).\n"
                "- **Ô nhỏ + màu xanh đậm:** Ngân hàng quy mô vừa/nhỏ nhưng tối ưu vốn chủ hiệu quả (hoặc đòn bẩy tài sản cao)."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** ROE $\\ge 18\\%$ thuộc nhóm hiệu suất cao; $12\\%\\text{–}18\\%$ là mức trung bình ngành; $< 10\\%$ là vùng sinh lời thấp.\n"
                "- **Lưu ý dễ hiểu sai:** ROE cao không mặc định đồng nghĩa an toàn hơn — vì $\\text{ROE} = \\text{ROA} \\times \\text{Đòn bẩy}$, một ngân hàng vốn mỏng vẫn có thể đẩy ROE lên cao hơn mức sinh lời thực của tài sản."
            ),
            "formula": (
                r"- **Diện tích ô:** $\text{Tổng tài sản cuối kỳ} \div 10^{12}$ (đơn vị: `nghìn tỷ đồng`)." + "\n"
                r"- **Tỷ trọng nhóm Quốc doanh:** $\text{Thị phần SOE} = \frac{\sum_{i \in \text{Quốc doanh}} \text{Assets}_i}{\sum_{\text{scope}} \text{Assets}_j} \times 100\%$." + "\n"
                r"- **Màu sắc (ROE TTM):** $\text{ROE (\%)} = \frac{\sum_{t=0}^{3} \text{LNST}_{q-t}}{\overline{\text{VCSH}}_{4\text{ quý}}} \times 100\%$ (trung vị toàn bảng: ~16%)."
            ),
            "cross_check": (
                "Nhấp vào nhóm **Quốc doanh / TMCP Lớn / TMCP Khác** ở biểu đồ cột kế bên để lọc thu hẹp các biểu đồ bên dưới, "
                "rồi đối chiếu giữa **ROE** tại đây với **P/B** ở trang **Sàng lọc**."
            ),
        },
        render_body_fn=_body,
        key_prefix="q11",
    )


def _render_q1_2_tier_bar_master(df_scope: pd.DataFrame) -> None:
    if df_scope.empty:
        st.info("Không có dữ liệu phân khúc.")
        return

    # Weighted averages per tier segment
    agg_rows = []
    for seg in [s for s in TIER_SEGMENTS if s in df_scope["tier_segment"].unique()]:
        g = df_scope[df_scope["tier_segment"] == seg]
        w = g["loans_to_customers"].fillna(1.0).clip(lower=1.0)
        agg_rows.append(
            {
                "tier_segment": seg,
                "ROE": float(np.average(g["roe_pct"].fillna(0.0), weights=w)),
                "CASA": float(np.average(g["casa_pct"].fillna(0.0), weights=w)),
                "NIM": float(np.average(g["nim_pct"].fillna(0.0), weights=w)),
                "NPL": float(np.average(g["npl_pct"].fillna(0.0), weights=w)),
            }
        )
    tdf = pd.DataFrame(agg_rows)

    def _body():
        # User Note #3: Split into 2 subplots (ROE & CASA vs NIM & NPL) so small % bars aren't squashed!
        fig = make_subplots(
            rows=2,
            cols=1,
            shared_xaxes=True,
            vertical_spacing=0.18,
            subplot_titles=("Sinh lời ROE (%) & Tiền gửi rẻ CASA (%)", "Biên lãi NIM (%) & Nợ xấu NPL (%)"),
        )
        fig.add_trace(
            go.Bar(
                name="ROE %", x=tdf["tier_segment"], y=tdf["ROE"], marker_color="#0F3D5E",
                customdata=tdf["tier_segment"], texttemplate="%{y:.1f}%", textposition="outside",
            ),
            row=1, col=1,
        )
        fig.add_trace(
            go.Bar(
                name="CASA %", x=tdf["tier_segment"], y=tdf["CASA"], marker_color="#0D9488",
                customdata=tdf["tier_segment"], texttemplate="%{y:.1f}%", textposition="outside",
            ),
            row=1, col=1,
        )
        fig.add_trace(
            go.Bar(
                name="NIM %", x=tdf["tier_segment"], y=tdf["NIM"], marker_color="#2563EB",
                customdata=tdf["tier_segment"], texttemplate="%{y:.2f}%", textposition="outside",
            ),
            row=2, col=1,
        )
        fig.add_trace(
            go.Bar(
                name="NPL %", x=tdf["tier_segment"], y=tdf["NPL"], marker_color="#DC2626",
                customdata=tdf["tier_segment"], texttemplate="%{y:.2f}%", textposition="outside",
            ),
            row=2, col=1,
        )
        fig.update_layout(barmode="group")
        fig.update_annotations(font_size=10, font_color=TEXT_SECONDARY)
        apply_plotly_layout(fig, height=295, margin=dict(l=34, r=10, t=52, b=24), show_legend=True)
        fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.09, xanchor="right", x=1.0, font=dict(size=10, color="#0F172A")))
        fig.update_yaxes(rangemode="tozero", row=1, col=1)
        fig.update_yaxes(rangemode="tozero", row=2, col=1)

        # User Note #4: ONLY Master cross-filter chart on P1
        event = st.plotly_chart(fig, use_container_width=True, on_select="rerun", selection_mode="points", key="p1_q1_2_master")
        pts = (event.selection or {}).get("points", []) if hasattr(event, "selection") else []
        sig = tuple(sorted({str(p.get("x") or p.get("customdata") or "") for p in pts if p.get("x") or p.get("customdata")}))
        if sig != st.session_state.get("_p1_q12_sig"):
            st.session_state["_p1_q12_sig"] = sig
            st.session_state["p1_cross_tier"] = sig[0] if sig else None
            st.rerun()

    render_chart_card(
        title="Nhóm Quốc doanh, TMCP Lớn hay TMCP Khác đang dẫn đầu? (%)",
        subtitle="Bộ lọc chính: Tách 2 trục để giữ rõ NIM/NPL · Nhấp vào cột để lọc biểu đồ phân tán & bảng xếp hạng.",
        help_parts={
            "anatomy": (
                "Biểu đồ cột nhóm **2 tầng trục tách biệt** so sánh 4 chỉ số cốt lõi giữa 3 hạng cân **Quốc doanh**, **TMCP Lớn** và **TMCP Khác**: "
                "tầng trên đặt **ROE** và **CASA** (biên độ 10%–35%), tầng dưới đặt **NIM** và **NPL** (biên độ 1%–5%) để các thanh nhỏ không bị ép dẹt."
            ),
            "how_to_read": (
                "- **Tầng trên (ROE & CASA):** Cặp cột càng cao cho thấy nhóm đang tạo lợi nhuận trên vốn tốt và giữ được nguồn tiền gửi không kỳ hạn chi phí thấp.\n"
                "- **Tầng dưới (NIM & NPL):** Quan sát chênh lệch giữa thanh **NIM** (biên lãi ròng) và thanh đỏ **NPL** (tỷ lệ nợ xấu). Khoảng cách `NIM − NPL` rộng hơn phản ánh phần đệm thu nhập lãi bù rủi ro tín dụng tốt hơn.\n"
                "- **Tương tác Master Filter:** Nhấp trực tiếp vào bất kỳ cột nào của 1 phân khúc để lọc các biểu đồ phân tán và bảng xếp hạng phía dưới."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** Phân khúc lành mạnh thường có `CASA > 22%`, `NIM > 3.5%`, `NPL < 2.0%`.\n"
                "- **Lưu ý dễ hiểu sai:** Tất cả giá trị ở đây là **bình quân gia quyền**, không phải trung bình cộng đơn thuần — nên 1 ngân hàng rất lớn trong nhóm (ví dụ VCB, TCB) có ảnh hưởng đáng kể tới chiều cao cột của cả phân khúc."
            ),
            "formula": (
                r"- **ROE, CASA & NIM bình quân nhóm (gia quyền theo quy mô):** $\bar{X}_{\text{nhóm}} = \frac{\sum_{i \in \text{nhóm}} X_i \cdot W_i}{\sum_{i \in \text{nhóm}} W_i}$ (trong đó $W_i$ là VCSH đối với ROE, Tổng tiền gửi đối với CASA, Tổng tài sản đối với NIM)." + "\n"
                r"- **NPL bình quân nhóm (gia quyền theo dư nợ):** $\overline{\text{NPL}}_{\text{nhóm}} = \frac{\sum_{i \in \text{nhóm}} \text{NPL}_i \cdot \text{Loans}_i}{\sum_{i \in \text{nhóm}} \text{Loans}_i}$."
            ),
            "cross_check": (
                "Sau khi nhấp lọc 1 phân khúc ở đây, quan sát độ phân tán nội bộ từng ngân hàng trong nhóm đó "
                "tại biểu đồ phân tán **NIM vs NPL / CASA vs CIR** ngay bên dưới."
            ),
        },
        render_body_fn=_body,
        key_prefix="q12",
    )


def _render_q1_3_session_leaders(df_scope: pd.DataFrame, pulse: dict) -> None:
    sub = df_scope.dropna(subset=["ret_1d_pct"]).sort_values("ret_1d_pct", ascending=True).copy()
    if sub.empty:
        st.info("Thiếu dữ liệu giá phiên gần nhất.")
        return

    bot5 = sub.head(5)
    top5 = sub.tail(5)
    comb = pd.concat([bot5, top5]).drop_duplicates(subset=["ticker"]).sort_values("ret_1d_pct", ascending=True)
    vni_chg = float(pulse.get("vnindex_chg_pct", 0.0))

    def _body():
        colors = [COLOR_UP if v >= 0 else COLOR_DOWN for v in comb["ret_1d_pct"]]
        fig = go.Figure(
            go.Bar(
                x=comb["ret_1d_pct"],
                y=comb["ticker"],
                orientation="h",
                marker_color=colors,
                customdata=np.stack([comb["close_price"].fillna(0), comb["volume_surge_ratio"].fillna(1.0)], axis=1),
                texttemplate="%{x:+.2f}%",
                textposition="outside",
                cliponaxis=False,
                hovertemplate="<b>%{y}</b><br>Thay đổi: %{x:+.2f}%<br>Giá: %{customdata[0]:,.0f} đ<br>Vol/TB20D: ×%{customdata[1]:.2f}<extra></extra>",
            )
        )
        fig.add_vline(x=vni_chg, line_dash="dash", line_color="#64748B", line_width=1.5)
        xmin = float(comb["ret_1d_pct"].min())
        xmax = float(comb["ret_1d_pct"].max())
        apply_plotly_layout(fig, height=285, margin=dict(l=42, r=52, t=12, b=28), show_legend=False)
        fig.update_xaxes(title_text="% Thay đổi phiên T", range=[min(xmin, 0.0) - 2.4, max(xmax, 0.0) + 2.4])
        st.plotly_chart(fig, use_container_width=True, key="p1_q1_3_leaders")

    render_chart_card(
        title="Ngân hàng nào tăng/giảm mạnh nhất phiên mới nhất? (% Phiên T)",
        subtitle=f"Phiên {pulse.get('latest_date_str', '')} · Vạch xám nét đứt là VN-Index ({vni_chg:+.2f}%).",
        help_parts={
            "anatomy": (
                "Biểu đồ thanh ngang sắp xếp **Top 5 ngân hàng tăng mạnh nhất** (thanh xanh hướng phải) và **Bottom 5 ngân hàng giảm mạnh nhất** (thanh đỏ hướng trái) "
                "trong phiên giao dịch gần nhất. Vạch dọc xám nét đứt đánh dấu mức biến động của chỉ số chung **VN-Index** cùng phiên."
            ),
            "how_to_read": (
                "- **Vượt phải vạch VN-Index:** Cổ phiếu tăng khỏe hơn thị trường chung trong phiên (Relative Strength dương).\n"
                "- **Rê chuột vào từng thanh:** Tooltip hiển thị đồng thời **Giá đóng cửa** và **Hệ số khối lượng `Vol / TB20D`** — giúp phân biệt biến động có thanh khoản dòng tiền đi kèm hay chỉ là giao dịch mỏng cuối phiên."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** Biên độ trần sàn sàn HOSE là $\\pm 7\\%$ (HNX $\\pm 10\\%$, UPCoM $\\pm 15\\%$). Hệ số $\\text{Vol/TB20D} > 1.5\\times$ thường ghi nhận dòng tiền tham gia rõ rệt.\n"
                "- **Lưu ý dễ hiểu sai:** Biến động 1 phiên đơn lẻ chịu nhiễu mạnh từ đáo hạn phái sinh, cơ cấu ETF hoặc ngày giao dịch không hưởng quyền cổ tức; không phản ánh xu hướng trung hạn nếu đứng riêng lẻ."
            ),
            "formula": (
                r"- **Tỷ suất sinh lời phiên T:** $R_{1\text{D}} = \left(\frac{\text{Close}_T}{\text{Close}_{T-1}} - 1\right) \times 100\%$." + "\n"
                r"- **Đột biến thanh khoản (tooltip):** $\text{Vol Ratio}_{20\text{D}} = \frac{\text{Volume}_T}{\frac{1}{20}\sum_{k=1}^{20}\text{Volume}_{T-k}}$."
            ),
            "cross_check": (
                "Kiểm tra xem biến động phiên T có đi kèm tin tức/cổ tức tại trang **Tin tức** hay nối dài xu hướng Tuần/Tháng tại mục **Thị trường**."
            ),
        },
        render_body_fn=_body,
        key_prefix="q13",
    )


@st.fragment
def _render_q1_4_fragment(df_detail: pd.DataFrame) -> None:
    def _body():
        mode = st.segmented_control(
            "Góc nhìn",
            options=["NIM vs NPL (Rủi ro–Biên lãi)", "CASA vs CIR (Vốn rẻ–Chi phí)"],
            default="NIM vs NPL (Rủi ro–Biên lãi)",
            key="p1_q14_bookmark",
            label_visibility="collapsed",
        )
        if df_detail.empty:
            st.info("Không có ngân hàng nào khớp bộ lọc hiện tại.")
            return

        is_nim = (mode or "").startswith("NIM")
        if is_nim:
            sub = df_detail.dropna(subset=["npl_pct", "nim_pct"]).copy()
            x_col, y_col, size_col = "npl_pct", "nim_pct", "loans_to_customers"
            x_lbl, y_lbl = "Nợ xấu NPL (% — Đảo chiều: Phải = Thấp)", "Biên lãi ròng NIM (%)"
        else:
            sub = df_detail.dropna(subset=["cir_pct", "casa_pct"]).copy()
            x_col, y_col, size_col = "cir_pct", "casa_pct", "total_assets"
            x_lbl, y_lbl = "Chi phí/Thu nhập CIR (% — Đảo chiều: Phải = Gọn)", "Tiền gửi không kỳ hạn CASA (%)"

        sub["bubble_sz"] = (sub[size_col].fillna(1e13) / 1e12).clip(lower=10.0)
        med_x = float(sub[x_col].median())
        med_y = float(sub[y_col].median())

        fig = px.scatter(
            sub,
            x=x_col,
            y=y_col,
            size="bubble_sz",
            color="tier_segment",
            text="ticker",
            labels={"tier_segment": ""},
            color_discrete_map={"Quốc doanh": "#0F3D5E", "TMCP Lớn": "#0D6E5D", "TMCP Khác": "#D97706"},
            size_max=28,
            hover_data={x_col: ":.2f", y_col: ":.2f", "roe_pct": ":.1f", "bubble_sz": False},
        )
        fig.update_traces(textposition="top center", textfont=dict(size=9))
        fig.add_vline(x=med_x, line_dash="dash", line_color="#94A3B8", line_width=1)
        fig.add_hline(y=med_y, line_dash="dash", line_color="#94A3B8", line_width=1)
        # Reverse bad X axis so Top-Right = Best consistently!
        fig.update_xaxes(autorange="reversed", title_text=x_lbl)
        y_min, y_max = float(sub[y_col].min()), float(sub[y_col].max())
        y_pad = max((y_max - y_min) * 0.18, 0.5)
        fig.update_yaxes(title_text=y_lbl, range=[y_min - y_pad * 0.4, y_max + y_pad])
        apply_plotly_layout(fig, height=300, margin=dict(l=42, r=14, t=34, b=34), show_legend=True)
        st.plotly_chart(fig, use_container_width=True, key=f"p1_q14_scatter_{'nim' if is_nim else 'casa'}")

    render_chart_card(
        title="Ngân hàng nào vừa sinh lời dày vừa an toàn (hoặc vận hành gọn nhất)?",
        subtitle="Trục xấu đảo chiều sang trái: Góc Trên–Phải đại diện cho nhóm hiệu quả–rủi ro cân bằng nhất.",
        help_parts={
            "anatomy": (
                "Biểu đồ phân tán 2 góc nhìn chuyển đổi bằng tab: **(1) NIM vs NPL** (đối chiếu biên lãi thuần với tỷ lệ nợ xấu) và "
                "**(2) CASA vs CIR** (đối chiếu tiền gửi không kỳ hạn với chi phí hoạt động). "
                "**Trục X luôn được đảo chiều** (NPL và CIR nhỏ hơn nằm bên phải) để cùng 1 quy tắc đọc trên cả 2 tab."
            ),
            "how_to_read": (
                "- **Góc Trên–Phải:** Vùng cân bằng tích cực nhất — biên lãi cao + nợ xấu thấp (tab 1) hoặc vốn rẻ CASA dồi dào + bộ máy gọn CIR thấp (tab 2).\n"
                "- **Góc Trên–Trái (tab 1):** NIM rất cao nhưng NPL cũng cao — phản ánh mô hình chấp nhận rủi ro cho vay cao (tài chính tiêu dùng, tín chấp) để đổi lấy lãi suất đầu ra cao.\n"
                "- **Góc Dưới–Phải:** An toàn/vận hành chuẩn nhưng biên sinh lời đang thấp."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** `NIM > 3.5%` & `NPL < 2.0%`; `CASA > 25%` & `CIR < 35%`.\n"
                "- **Lưu ý dễ hiểu sai:** Trong BCTC hợp nhất có công ty tài chính tiêu dùng (như FE Credit, HD Saison, Mcredit), cả **NIM lẫn NPL hợp nhất đều có xu hướng cao hơn** ngân hàng thuần bán lẻ/doanh nghiệp; nên đối chiếu thêm công ty mẹ tại **Chi tiết Ngân hàng**."
            ),
            "formula": (
                r"- **NIM TTM (%):** $\text{NIM} = \frac{\text{Thu nhập lãi thuần 4 quý}}{\text{Tài sản sinh lãi bình quân}} \times 100\%$." + "\n"
                r"- **NPL (%):** $\text{NPL} = \frac{\text{Nợ nhóm 3 + 4 + 5}}{\text{Tổng dư nợ cho vay KH}} \times 100\%$." + "\n"
                r"- **CASA (%):** $\text{CASA} = \frac{\text{TG không kỳ hạn + ký quỹ}}{\text{Tổng tiền gửi KH}} \times 100\%$; **CIR (%):** $\text{CIR} = \frac{\text{Chi phí HĐ}}{\text{TOI}} \times 100\%$."
            ),
            "cross_check": (
                "Ghi nhận các mã ở góc **Trên–Phải**, sau đó kiểm tra xem định giá **P/B** của chúng đang chiết khấu hay đắt tại trang **Sàng lọc**."
            ),
        },
        render_body_fn=_body,
        key_prefix="q14",
    )


def _render_q1_5_ranking_table(df_detail: pd.DataFrame) -> None:
    search = str(st.session_state.get("p1_search_ticker", "")).strip().upper()
    sub = df_detail.copy()
    if search:
        sub = sub[
            sub["ticker"].str.upper().str.contains(search, na=False)
            | sub["short_name"].astype(str).str.upper().str.contains(search, na=False)
        ]

    def _body():
        if sub.empty:
            st.info("Không tìm thấy ngân hàng khớp từ khóa / bộ lọc.")
            return

        ep_series = sub["effective_period"] if "effective_period" in sub.columns else pd.Series([None] * len(sub), index=sub.index)
        dq_series = sub["effective_dq_status"].fillna(sub["dq_status"])
        tm_labels = [
            format_pdf_note_label(dq_v, ep_v)
            for dq_v, ep_v in zip(dq_series.tolist(), ep_series.tolist())
        ]

        disp = pd.DataFrame(
            {
                "Mã": sub["ticker"],
                "Nhóm": sub["tier_segment"],
                "Giá (đ)": sub["close_price"].round(0),
                "% 1D": sub["ret_1d_pct"].round(2),
                "P/B": sub["pb_ratio"].round(2),
                "ROE": sub["roe_pct"].round(1),
                "NIM": sub["nim_pct"].round(2),
                "NPL": sub["npl_pct"].round(2),
                "LLR": sub["llr_pct"].round(1),
                "CASA": sub["casa_pct"].round(1),
                "Thuyết minh": tm_labels,
            }
        ).reset_index(drop=True)

        sel = st.dataframe(
            disp,
            use_container_width=True,
            height=265,
            hide_index=True,
            selection_mode="single-row",
            on_select="rerun",
            key="p1_q15_table",
            column_config={
                "Mã": st.column_config.TextColumn(width=52),
                "Nhóm": st.column_config.TextColumn(width=82),
                "Giá (đ)": st.column_config.NumberColumn(format="%,.0f", width=62),
                "% 1D": st.column_config.NumberColumn(format="%+.2f%%", width=58),
                "P/B": st.column_config.NumberColumn(format="%.2fx", width=50),
                "ROE": st.column_config.NumberColumn(format="%.1f%%", width=50),
                "NIM": st.column_config.NumberColumn(format="%.2f%%", width=50),
                "NPL": st.column_config.NumberColumn(format="%.2f%%", width=50),
                "LLR": st.column_config.NumberColumn(format="%.1f%%", width=54),
                "CASA": st.column_config.NumberColumn(format="%.1f%%", width=54),
                "Thuyết minh": st.column_config.TextColumn(width=118),
            },
        )
        sel_rows = sel.selection.get("rows", []) if hasattr(sel, "selection") else []
        if sel_rows:
            chosen_tk = str(disp.iloc[sel_rows[0]]["Mã"])
            b1, b2 = st.columns(2)
            with b1:
                if st.button(f"🔍 Xem Chi tiết ({chosen_tk}) →", type="primary", use_container_width=True, key="p1_goto_p6"):
                    st.session_state["previous_page"] = "P1"
                    st.session_state["drilldown_ticker"] = chosen_tk
                    st.session_state["active_page"] = "P6"
                    st.rerun()
            with b2:
                if st.button(f"⚖️ Mở Sàng lọc (Focus {chosen_tk})", use_container_width=True, key="p1_goto_p2"):
                    st.session_state["active_page"] = "P2"
                    st.rerun()
        else:
            st.caption("👆 Tích chọn 1 dòng ngân hàng trong bảng để mở nhanh **Chi tiết Ngân hàng**.")

    render_chart_card(
        title=f"Bảng xếp hạng Toàn cảnh {len(sub)} Ngân hàng (Chọn 1 dòng để xem chi tiết)",
        subtitle="Sắp xếp mặc định theo ROE giảm dần · Có trạng thái dữ liệu Thuyết minh PDF.",
        help_parts={
            "anatomy": (
                "Bảng tổng hợp **11 cột chỉ số cốt lõi** cho toàn bộ các ngân hàng thuộc phạm vi lọc: "
                "**Thị trường** (`Giá`, `% 1D`, `P/B`), **Sinh lời & Vốn rẻ** (`ROE`, `NIM`, `CASA`), "
                "**Chất lượng tài sản** (`NPL`, `LLR`) và **Thuyết minh** (cho biết nguồn/kỳ dữ liệu chi tiết PDF như Nợ nhóm 2, Trái phiếu DN, Dư nợ BĐS)."
            ),
            "how_to_read": (
                "- Bấm trực tiếp vào tiêu đề cột để sắp xếp lại toàn bảng (ví dụ sắp `P/B` tăng dần hoặc `ROE` giảm dần).\n"
                "- **Giải thích cột `Thuyết minh`:**\n"
                "  - `✓ Q3/2026`: Đã đối chiếu thuyết minh PDF quý hiện tại.\n"
                "  - `✓ Q3/2026 (NH Mẹ)`: Dữ liệu thuyết minh trích từ báo cáo riêng lẻ Ngân hàng mẹ (theo chuẩn công bố của ngân hàng đó).\n"
                "  - `6T/2026 (Soát xét)`: Dùng dữ liệu bán niên soát xét do Q3 chưa công bố chi tiết các khoản mục thuyết minh.\n"
                "  - `Chưa có TM` / `Đang rà soát`: Hệ thống không sử dụng các mục thuyết minh chưa khớp, giữ trống (`Chưa thuyết minh`) thay vì ước lượng."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** Nhóm cân bằng thường hội tụ đồng thời `ROE > 15%`, `P/B < 1.5x`, `NPL < 2.0%`, `LLR > 80%`.\n"
                "- **Lưu ý dễ hiểu sai:** `Chưa có TM` hoặc `6T/2026 (Soát xét)` **không phải đánh giá tiêu cực về ngân hàng**, mà chỉ là trạng thái độ phủ tài liệu PDF tại kỳ quý hiện tại (một số ngân hàng chỉ công bố chi tiết trái phiếu/BĐS ở kỳ bán niên hoặc cuối năm)."
            ),
            "formula": (
                r"- **P/B:** $\text{P/B} = \frac{\text{Giá đóng cửa} \times \text{Số CP lưu hành}}{\text{Vốn chủ sở hữu quý gần nhất}}$." + "\n"
                r"- **LLR (Bao phủ nợ xấu):** $\text{LLR (\%)} = \frac{\text{Dự phòng rủi ro tín dụng}}{\text{Nợ xấu (Nhóm 3+4+5)}} \times 100\%$." + "\n"
                r"- **Sắp xếp mặc định:** Giảm dần theo $\text{ROE TTM (\%)} $."
            ),
            "cross_check": (
                "Tích chọn 1 dòng ngân hàng bất kỳ rồi bấm nút **🔍 Xem Chi tiết** ngay dưới bảng để xem đầy đủ thuyết minh PDF và bằng chứng đối chiếu."
            ),
        },
        render_body_fn=_body,
        key_prefix="q15",
    )


def render_p1() -> None:
    mode = get_active_data_mode()
    cur_q = st.session_state.get("global_quarter", "2026Q3")
    df_all = get_quarter_panel(cur_q, mode)
    tiers = st.session_state.get("global_tier_filter", TIER_SEGMENTS)
    df_scope = df_all[df_all["tier_segment"].isin(tiers)].copy() if not df_all.empty else df_all

    pulse = get_market_pulse_summary(mode)
    _render_slicers_and_kpis(df_scope, pulse)

    # 1-way Master (Q1.2) -> Detail (Q1.4 & Q1.5)
    cross_tier: Optional[str] = st.session_state.get("p1_cross_tier")
    df_detail = df_scope[df_scope["tier_segment"] == cross_tier].copy() if cross_tier else df_scope

    # Row 1: 3 balanced cards
    c1, c2, c3 = st.columns([0.34, 0.33, 0.33])
    with c1:
        _render_q1_1_treemap(df_scope)
    with c2:
        _render_q1_2_tier_bar_master(df_scope)
    with c3:
        _render_q1_3_session_leaders(df_scope, pulse)

    # Row 2: 2 balanced cards (Q1.4 Bookmark + Q1.5 Table)
    b1, b2 = st.columns([0.41, 0.59])
    with b1:
        _render_q1_4_fragment(df_detail)
    with b2:
        _render_q1_5_ranking_table(df_detail)
