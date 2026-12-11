"""P6 · Chi tiết Ngân hàng & Bằng chứng PDF (Strictly 3 Vertical Domain Columns + 2 Deep Dialogs)."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from apps.dashboard.components.chart_card import render_chart_card
from apps.dashboard.components.header_nav import PAGE_SHORT_LABELS
from apps.dashboard.components.theme import (
    COLOR_DOWN,
    COLOR_UP,
    DOMAIN_COLORS,
    apply_plotly_layout,
    format_pdf_note_label,
    render_kpi_card,
)
from apps.dashboard.services.query_service import (
    get_active_data_mode,
    get_available_quarters,
    get_bank_360_bundle,
    get_quarter_panel,
    load_dim_bank,
    parse_quarter_str,
)
from apps.dashboard.services.rule_pass_engine import STRATEGY_PRESETS, evaluate_rule_pass, safe_float


@st.dialog("📑 Bằng chứng Trang PDF & Đối chiếu DQ Cross-Check", width="large")
def _open_pdf_evidence_dialog(bundle: Dict[str, Any]) -> None:
    pdf = bundle.get("pdf") or {}
    citations = bundle.get("citations") or {}
    tk = bundle["ticker"]
    if not pdf:
        st.info(f"Chưa có dữ liệu thuyết minh PDF cho {tk}.")
        return

    st.markdown(f"### Đối chiếu Dư nợ & Chất lượng Dữ liệu ({tk} · {pdf.get('period_name', '2026Q3')})")
    db_loans = safe_float(pdf.get("db_gross_loans_bn"))
    pdf_loans = safe_float(pdf.get("pdf_loans_sum_bn"))
    diff_pct = safe_float(pdf.get("loan_diff_pct"))

    eff_dq_raw = str(pdf.get("effective_dq_status") or pdf.get("dq_status") or "—")
    eff_dq_lbl = f"{pdf.get('effective_period', '2026H1')} VERIFIED" if eff_dq_raw == "VERIFIED_H1_FALLBACK" else eff_dq_raw
    c1, c2, c3, c4 = st.columns([1.0, 1.05, 0.85, 1.3])
    c1.metric("Dư nợ DB (Tỷ đ)", f"{db_loans:,.1f}" if db_loans is not None else "—")
    c2.metric("Tổng 5 Nhóm PDF (Tỷ đ)", f"{pdf_loans:,.1f}" if pdf_loans is not None else "—")
    c3.metric("Chênh lệch %", f"{diff_pct:.3f}%" if diff_pct is not None else "—")
    c4.metric("Trạng thái Hiệu lực", eff_dq_lbl)

    if pdf.get("dq_status") == "QUARANTINED":
        st.error(
            f"⚠️ Bản Q3 thô bị cách ly (**QUARANTINED**, chênh lệch `{diff_pct:.2f}%` do sai lệch OCR đơn vị ở Nhóm 1). "
            f"Hệ thống tự động giữ minh bạch cảnh báo và hiển thị dữ liệu **{pdf.get('effective_period', '2026H1')}** đã kiểm chứng."
        )
    elif pdf.get("dq_status") == "VERIFIED_BANK_ONLY_SCOPE":
        st.info(
            f"ℹ️ **{tk}** có chênh lệch `{diff_pct:.3f}%` giữa BCTC Ngân hàng Mẹ và Hợp nhất (do hợp nhất dư nợ cho vay margin tại công ty chứng khoán con)."
        )

    car_pdf = safe_float(pdf.get("car_consolidated_pct"))
    car_str = f"{car_pdf:.2f}%" if car_pdf is not None else "Chưa tách trong Q3/6T"
    st.markdown(
        f"**Kiểm toán 6T:** {pdf.get('auditor_firm') or '—'} · "
        f"**Ý kiến:** `{pdf.get('auditor_opinion') or '—'}` · "
        f"**CAR hợp nhất:** {car_str}"
    )
    if pdf.get("emphasis_summary"):
        st.warning(f"Vấn đề nhấn mạnh kiểm toán: {pdf['emphasis_summary']}")

    # Citations table
    cit_rows = []
    label_map = {
        "loan_quality_tt11": "Chất lượng nợ 5 nhóm TT11",
        "accrued_interest": "Lãi & phí phải thu",
        "corporate_bonds": "Trái phiếu doanh nghiệp",
        "real_estate_lending": "Dư nợ Bất động sản",
        "car": "Tỷ lệ an toàn vốn CAR",
        "auditor": "Báo cáo Kiểm toán / Soát xét",
        "explanation": "Công văn giải trình LNST",
    }
    for k, title in label_map.items():
        item = citations.get(k) or {}
        quote = str(item.get("quote") or "").strip()
        page = item.get("page")
        period = item.get("period") or pdf.get("period_name")
        if quote or page:
            cit_rows.append(
                {
                    "Chỉ tiêu": title,
                    "Kỳ": period,
                    "Trang PDF": str(page) if page is not None else "—",
                    "Trích đoạn gốc": quote[:260] + ("..." if len(quote) > 260 else ""),
                }
            )
    if cit_rows:
        st.dataframe(pd.DataFrame(cit_rows), use_container_width=True, height=280, hide_index=True)
    else:
        st.caption("Không có trích đoạn chi tiết bổ sung.")


@st.dialog("👥 Cổ đông lớn, HĐQT, Công ty con & Lịch sử Cổ tức", width="large")
def _open_governance_dialog(bundle: Dict[str, Any]) -> None:
    gov = bundle.get("governance") or {}
    tk = bundle["ticker"]
    t1, t2, t3, t4 = st.tabs([f"Cổ đông ({len(gov.get('shareholders', []))})", f"HĐQT & BĐH ({len(gov.get('officers', []))})", f"Công ty con ({len(gov.get('subsidiaries', []))})", f"Cổ tức & Quyền ({len(gov.get('events', []))})"])

    with t1:
        sh = gov.get("shareholders", pd.DataFrame())
        if sh.empty:
            st.info(f"Chưa có danh sách cổ đông lớn cho {tk}.")
        else:
            st.dataframe(sh[["shareholder_name", "ownership_pct", "quantity", "update_date"]].rename(columns={"shareholder_name": "Cổ đông", "ownership_pct": "Tỷ lệ (%)", "quantity": "Số CP", "update_date": "Cập nhật"}), use_container_width=True, height=300, hide_index=True)
    with t2:
        of = gov.get("officers", pd.DataFrame())
        if of.empty:
            st.info(f"Chưa có danh sách HĐQT cho {tk}.")
        else:
            st.dataframe(of[["officer_name", "position_title", "ownership_pct", "shares_quantity"]].rename(columns={"officer_name": "Họ tên", "position_title": "Chức vụ", "ownership_pct": "Sở hữu (%)", "shares_quantity": "Số CP"}), use_container_width=True, height=300, hide_index=True)
    with t3:
        sb = gov.get("subsidiaries", pd.DataFrame())
        if sb.empty:
            st.info(f"{tk} chưa ghi nhận công ty con trong bảng quản trị.")
        else:
            st.dataframe(sb[["subsidiary_name", "ownership_pct"]].rename(columns={"subsidiary_name": "Công ty con", "ownership_pct": "Tỷ lệ sở hữu (%)"}), use_container_width=True, height=260, hide_index=True)
    with t4:
        ev = gov.get("events", pd.DataFrame())
        if ev.empty:
            st.info(f"Chưa có lịch sử sự kiện cổ tức cho {tk}.")
        else:
            st.dataframe(ev[["exright_date", "event_type", "event_title", "value_per_share", "exercise_ratio"]].head(25).rename(columns={"exright_date": "Ngày GDKHQ", "event_type": "Mã SK", "event_title": "Sự kiện", "value_per_share": "Tiền/CP (đ)", "exercise_ratio": "Tỷ lệ CP"}), use_container_width=True, height=300, hide_index=True)


def _render_top_bar_and_verdict(bundle: Dict[str, Any], all_tickers: List[str], quarters: List[str]) -> None:
    tk = bundle["ticker"]
    cur_q = bundle["quarter"]
    prev_page = st.session_state.get("previous_page", "P0")
    row = bundle["row"]
    pdf = bundle["pdf"]

    with st.container(border=True):
        c1, c2, c3, c4, c5 = st.columns([1.05, 1.45, 0.95, 1.45, 1.45], vertical_alignment="bottom")
        with c1:
            back_lbl = PAGE_SHORT_LABELS.get(prev_page, "Tin tức")
            if st.button(f"← {back_lbl}", use_container_width=True, key="p6_back_btn"):
                st.session_state["active_page"] = prev_page
                st.rerun()
        with c2:
            sel_tk = st.selectbox("Ngân hàng đang soi", options=all_tickers, index=all_tickers.index(tk) if tk in all_tickers else 0, key="p6_bank_select")
            if sel_tk != tk:
                st.session_state["drilldown_ticker"] = sel_tk
                st.rerun()
        with c3:
            sel_q = st.selectbox("Kỳ BCTC", options=quarters, index=quarters.index(cur_q) if cur_q in quarters else 0, key="p6_q_select")
            if sel_q != cur_q:
                st.session_state["global_quarter"] = sel_q
                st.rerun()
        with c4:
            if st.button("📑 Bằng chứng Trang PDF & DQ", use_container_width=True, key="p6_btn_pdf_dialog"):
                st.session_state["_p6_open_pdf_dlg"] = True
        with c5:
            if st.button("👥 Cổ đông, HĐQT & Cổ tức", use_container_width=True, key="p6_btn_gov_dialog"):
                st.session_state["_p6_open_gov_dlg"] = True

        # Verdict Strip + 3 Direct PDF URL Links
        yr, _ = parse_quarter_str(cur_q)
        mode = get_active_data_mode()
        panel = get_quarter_panel(cur_q, mode)
        scored, _ = evaluate_rule_pass(panel, st.session_state.get("p2_thresholds", STRATEGY_PRESETS["value_safe"]), yr)
        sc_row = scored[scored["ticker"] == tk].iloc[0] if (not scored.empty and tk in scored["ticker"].values) else None

        score_txt = f"Đạt **{sc_row['score_label']}** tiêu chí ({sc_row['badge_valuation']} Định giá · {sc_row['badge_profit']} Sinh lời · {sc_row['badge_asset']} Tài sản · {sc_row['badge_liquidity_pdf']} TK/PDF)" if sc_row is not None else "—"
        pb_v = safe_float(row.get("pb_ratio"))
        ols_v = safe_float(row.get("ols_residual_pct"))
        val_txt = f"P/B `{pb_v:.2f}x` (OLS `{ols_v:+.1f}%`)" if pb_v is not None and ols_v is not None else "—"
        eff_dq = str(pdf.get("effective_dq_status") or pdf.get("dq_status") or "NO_BCTC")
        eff_period = pdf.get("effective_period") or "2026Q3"
        dq_label = format_pdf_note_label(eff_dq, eff_period)
        diff_val = safe_float(pdf.get("loan_diff_pct"), 0.0)
        if eff_dq == "VERIFIED_BANK_ONLY_SCOPE":
            dq_txt = f"🔵 {dq_label} · Chênh lệch Mẹ vs Hợp nhất `{diff_val:.2f}%`"
        elif eff_dq == "VERIFIED_H1_FALLBACK":
            dq_txt = f"🔵 Dùng số liệu **{dq_label}** đã kiểm chứng"
        elif eff_dq == "WARNING":
            dq_txt = f"🟡 {dq_label} (Chênh lệch đối chiếu `{diff_val:.2f}%`)"
        elif eff_dq == "QUARANTINED":
            dq_txt = f"⚪ {dq_label}"
        else:
            dq_txt = f"🟢 {dq_label}"

        v_left, v_links = st.columns([2.7, 1.8], vertical_alignment="center")
        with v_left:
            hist_note = f" *(⚠️ PDF thuộc kỳ mới nhất 2026; BCTC đang xem là {cur_q})*" if yr < 2026 else ""
            st.markdown(
                f"**Kết luận Thẩm định {tk} ({row.get('short_name', tk)}):** {score_txt} · {val_txt} · **PDF:** {dq_txt}{hist_note}"
            )
        with v_links:
            l1, l2, l3 = st.columns(3)
            u_q3 = pdf.get("source_pdf_url")
            u_h1 = pdf.get("auditor_pdf_url")
            u_gt = pdf.get("explanation_pdf_url")
            with l1:
                if u_q3:
                    st.link_button("📄 BCTC Q3", str(u_q3), use_container_width=True)
            with l2:
                if u_h1:
                    st.link_button("📄 Soát xét 6T", str(u_h1), use_container_width=True)
            with l3:
                if u_gt:
                    st.link_button("📄 Giải trình LNST", str(u_gt), use_container_width=True)
                else:
                    st.caption("Không thuộc diện giải trình ±10%")


@st.fragment
def _render_q6_1_fragment(bundle: Dict[str, Any]) -> None:
    tk = bundle["ticker"]
    row = bundle["row"]
    med = bundle["medians"]
    hist = bundle["history"]

    def _body():
        bm = st.segmented_control(
            "Góc nhìn Cột 1",
            options=["6 Trụ cột CAMELS vs Ngành", "Xu hướng NPL & LLR 35 Quý"],
            default="6 Trụ cột CAMELS vs Ngành",
            key=f"p6_q61_bm_{tk}",
            label_visibility="collapsed",
        )
        if (bm or "").startswith("6 Trụ"):
            pillars = [
                ("camels_c", "C·Vốn"),
                ("camels_a", "A·TS"),
                ("camels_m", "M·QT"),
                ("camels_e", "E·Lãi"),
                ("camels_l", "L·TK"),
                ("camels_s", "S·NC"),
            ]
            x_lbls = [lbl for _, lbl in pillars]
            y_bank = [safe_float(row.get(c), 0.0) for c, _ in pillars]
            y_med = [float(med.get(c, 50.0)) for c, _ in pillars]
            fig = go.Figure()
            fig.add_trace(go.Bar(name=tk, x=x_lbls, y=y_bank, marker_color=DOMAIN_COLORS["P6_C1"], texttemplate="%{y:.0f}", textposition="outside"))
            fig.add_trace(go.Scatter(name="Trung vị Ngành", x=x_lbls, y=y_med, mode="markers+lines", line=dict(color="#64748B", dash="dash", width=1.4), marker=dict(size=7, color="#475569")))
            apply_plotly_layout(fig, height=250, margin=dict(l=34, r=10, t=18, b=28), show_legend=True)
            fig.update_yaxes(range=[0, 114], title_text="Điểm 0–100")
            st.plotly_chart(fig, use_container_width=True, key=f"p6_q61_camels_{tk}")
        else:
            # User Note #3: Strictly 2 Y-axes (NPL % & LLR % ONLY), P/B moved into hover tooltip!
            if hist.empty:
                st.info("Chưa có dữ liệu 35 quý.")
                return
            fig = make_subplots(specs=[[{"secondary_y": True}]])
            fig.add_trace(
                go.Scatter(
                    x=hist["quarter_label"], y=hist["npl_pct"], mode="lines+markers",
                    name="Nợ xấu NPL (%)", line=dict(color=COLOR_DOWN, width=2.2), marker=dict(size=4),
                    customdata=hist["pb_ratio"].fillna(0),
                    hovertemplate="Kỳ %{x}<br>NPL: %{y:.2f}%<br>P/B kỳ đó: %{customdata:.2f}x<extra></extra>",
                ),
                secondary_y=False,
            )
            fig.add_trace(
                go.Scatter(
                    x=hist["quarter_label"], y=hist["llr_pct"], mode="lines+markers",
                    name="Bao phủ LLR (%)", line=dict(color=COLOR_UP, width=2.2), marker=dict(size=4),
                    customdata=hist["pb_ratio"].fillna(0),
                    hovertemplate="Kỳ %{x}<br>LLR: %{y:.1f}%<br>P/B kỳ đó: %{customdata:.2f}x<extra></extra>",
                ),
                secondary_y=True,
            )
            apply_plotly_layout(fig, height=250, margin=dict(l=38, r=38, t=18, b=30), show_legend=True)
            fig.update_yaxes(title_text="NPL (%)", secondary_y=False)
            fig.update_yaxes(title_text="LLR (%)", secondary_y=True)
            st.plotly_chart(fig, use_container_width=True, key=f"p6_q61_npl_llr_{tk}")

    render_chart_card(
        title="Sức khỏe CAMELS & Quỹ đạo Nợ xấu – Dự phòng 35 Quý",
        subtitle=f"{tk} (Teal) vs Trung vị 27 NH · Rê chuột trên đường NPL/LLR để xem P/B tương ứng.",
        help_parts={
            "anatomy": (
                "Cột 1 chẩn đoán sức khỏe tổng thể qua **2 tab**: "
                "**Tab 1 (`CAMELS 6 Trụ cột`)** so sánh điểm phân vị của `{tk}` (thanh xanh Teal) với vạch trung vị `50` trên 6 trụ cột `C–A–M–E–L–S`; "
                "**Tab 2 (`Nợ xấu & LLR 35Q`)** ghép **2 trục Y tách biệt**: cột **NPL %** (trục trái) và đường **LLR %** (trục phải) xuyên suốt 35 quý."
            ),
            "how_to_read": (
                "- **Tab 1:** Thanh Teal vượt sang phải vạch dọc `50` ở trụ cột nào tức `{tk}` nằm ở nửa trên của 27 ngân hàng ở mặt đó.\n"
                "- **Tab 2:** Trạng thái tín dụng tích cực thường đi kèm đường **NPL đi xuống / đi ngang thấp** trong khi đường **LLR đi lên hoặc giữ ổn định ở vùng cao**; rê chuột để đọc thêm định giá `P/B` tại từng quý."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** `NPL <= 2.0%` và `LLR >= 80%` (trên `100%` là bộ đệm dày) qua nhiều quý thể hiện khả năng hấp thụ rủi ro tín dụng tốt.\n"
                "- **Lưu ý dễ hiểu sai:** Khi `LLR` giảm nhanh xuống dưới `60%`, có thể do tăng mạnh xóa nợ xấu (`write-off`) hoặc do nợ xấu mới phát sinh nhanh hơn tốc độ trích lập dự phòng — cần đối chiếu tiếp cột 2 (Nợ nhóm 2 & giải trình)."
            ),
            "formula": (
                r"- **Điểm phân vị CAMELS:** $\text{PercentRank}_{27\text{ NH}} \in [0, 100]$ trên từng chỉ số thành phần của 6 trụ cột." + "\n"
                r"- **Bao phủ nợ xấu:** $\text{LLR (\%)} = \frac{\text{Dự phòng RRTD}}{\text{Nợ Nhóm 3+4+5}} \times 100\%$."
            ),
            "cross_check": (
                "Đối chiếu xu hướng `NPL/LLR` ở đây với cơ cấu **Dư nợ 5 nhóm Thông tư 11** tại cột giữa ngay bên cạnh."
            ),
        },
        render_body_fn=_body,
        key_prefix=f"q61_{tk}",
    )


@st.fragment
def _render_q6_2_fragment(bundle: Dict[str, Any]) -> None:
    tk = bundle["ticker"]
    pdf = bundle["pdf"]
    reasons = bundle["variance_reasons"]

    def _body():
        bm = st.segmented_control(
            "Góc nhìn Cột 2",
            options=["Cơ cấu Nợ Nhóm 1–5 (TT11)", "Giải trình LNST & Kiểm toán"],
            default="Cơ cấu Nợ Nhóm 1–5 (TT11)",
            key=f"p6_q62_bm_{tk}",
            label_visibility="collapsed",
        )
        if not pdf:
            st.info("Chưa có dữ liệu thuyết minh PDF 2026.")
            return

        if (bm or "").startswith("Cơ cấu"):
            if pdf.get("dq_status") == "QUARANTINED":
                st.warning(
                    f"🔴 Bản Q3 bị cách ly (**QUARANTINED**, diff `{safe_float(pdf.get('loan_diff_pct'), 0):.1f}%` ở Nhóm 1). "
                    f"Hiển thị tỷ trọng rủi ro đã kiểm chứng từ **{pdf.get('effective_period', '2026H1')}**:"
                )
                eff_df = pd.DataFrame(
                    {
                        "Chỉ tiêu": ["Nợ nhóm 2 (H1)", "Nợ xấu PDF (H1)", "TPDN / Dư nợ (H1)", "BĐS / Dư nợ (H1)"],
                        "Tỷ lệ (%)": [
                            safe_float(pdf.get("effective_group_2_ratio_pct"), 0.0),
                            safe_float(pdf.get("effective_npl_pdf_ratio_pct"), 0.0),
                            safe_float(pdf.get("effective_corp_bond_to_loans_pct"), 0.0),
                            safe_float(pdf.get("effective_re_lending_ratio_pct"), 0.0),
                        ],
                    }
                )
                fig = go.Figure(
                    go.Bar(
                        x=eff_df["Tỷ lệ (%)"],
                        y=eff_df["Chỉ tiêu"],
                        orientation="h",
                        marker_color=DOMAIN_COLORS["P6_C2"],
                        texttemplate="%{x:.2f}%",
                        textposition="outside",
                        cliponaxis=False,
                    )
                )
                max_eff = float(eff_df["Tỷ lệ (%)"].fillna(0.0).max()) if not eff_df.empty else 10.0
                apply_plotly_layout(fig, height=195, margin=dict(l=118, r=42, t=8, b=24), show_legend=False)
                fig.update_xaxes(title_text="Tỷ lệ (%)", range=[0, max(max_eff * 1.38, 5.0)])
                st.plotly_chart(fig, use_container_width=True, key=f"p6_q62_h1_{tk}")
            else:
                g1 = safe_float(pdf.get("group_1_bn"), 0.0) or 0.0
                tot = safe_float(pdf.get("pdf_loans_sum_bn"), 1.0) or 1.0
                g1_pct = g1 / tot * 100.0
                st.caption(f"**Nợ Nhóm 1 (Đủ tiêu chuẩn):** `{g1:,.0f} tỷ đ` (`{g1_pct:.2f}%` tổng dư nợ) · Phóng đại Nhóm 2–5:")
                g_labels = ["Nhóm 2 (Cần chú ý)", "Nhóm 3 (Dưới chuẩn)", "Nhóm 4 (Nghi ngờ)", "Nhóm 5 (Có KN mất vốn)"]
                g_vals = [safe_float(pdf.get(f"group_{i}_bn"), 0.0) or 0.0 for i in (2, 3, 4, 5)]
                g_pcts = [v / tot * 100.0 for v in g_vals]
                colors = ["#F59E0B", "#FB923C", "#EA580C", "#DC2626"]
                fig = go.Figure(
                    go.Bar(
                        y=g_labels,
                        x=g_vals,
                        orientation="h",
                        marker_color=colors,
                        text=[f"{v:,.0f} tỷ ({p:.2f}%)" for v, p in zip(g_vals, g_pcts)],
                        textposition="outside",
                        cliponaxis=False,
                    )
                )
                max_g = max(g_vals) if g_vals else 1.0
                apply_plotly_layout(fig, height=225, margin=dict(l=126, r=24, t=8, b=24), show_legend=False)
                fig.update_xaxes(title_text="Tỷ đồng", range=[0, max_g * 1.42])
                st.plotly_chart(fig, use_container_width=True, key=f"p6_q62_tt11_{tk}")
        else:
            st.markdown(f"**Kiểm toán ({pdf.get('auditor_source_period') or '2026H1'}):** {pdf.get('auditor_firm') or '—'} — `{pdf.get('auditor_opinion') or '—'}`")
            if pdf.get("emphasis_summary"):
                st.warning(pdf["emphasis_summary"])
            dir_v = pdf.get("lnst_yoy_direction")
            chg_v = safe_float(pdf.get("lnst_change_pct"))
            if dir_v or reasons:
                st.markdown(f"**Biến động LNST Q3:** `{dir_v or '—'}` ({f'{chg_v:+.1f}% YoY' if chg_v is not None else '—'})")
                for rs in reasons[:5]:
                    st.markdown(f"- {rs}")
            else:
                st.info("Ngân hàng này không thuộc diện bắt buộc giải trình biến động ±10% LNST Quý 3/2026.")

    render_chart_card(
        title="Cơ cấu dư nợ 5 nhóm TT11 & Giải trình biến động LNST (Thuyết minh BCTC)",
        subtitle=f"Nguồn {pdf.get('effective_period') or '2026Q3'} · Tách riêng Nhóm 2–5 khỏi Nhóm 1 (~96%) để quan sát rõ quy mô nợ rủi ro.",
        help_parts={
            "anatomy": (
                "Cột 2 khai thác **bằng chứng trực tiếp từ file BCTC PDF**: "
                "**Tab 1 (`Dư nợ 5 nhóm TT11`)** tách riêng **Nhóm 2 đến Nhóm 5** (cần chú ý → có khả năng mất vốn) khỏi Nhóm 1 (`~95–98%`) để không bị bẹp tỷ lệ, đồng thời hiển thị **TPDN**, **Cho vay BĐS** và **Lãi dự thu**. "
                "**Tab 2 (`Giải trình LNST`)** tóm lược nguyên nhân chính thức từ công văn giải trình biến động `±10%` lợi nhuận."
            ),
            "how_to_read": (
                "- **Nhóm 2 (Nợ cần chú ý):** Lớp đệm chuyển tiếp trước khi thành nợ xấu (`Nhóm 3–5`); tỷ trọng Nhóm 2 tăng sớm thường cảnh báo áp lực trích lập ở các quý tiếp theo.\n"
                "- **Nhóm 5 (Có khả năng mất vốn):** Nhóm đòi hỏi tỷ lệ trích lập dự phòng cụ thể cao nhất (`100%` sau khấu trừ tài sản bảo đảm hợp lệ).\n"
                "- **Tab Giải trình:** Kiểm tra biến động lợi nhuận xuất phát từ thu nhập lõi (lãi/phí) hay từ thay đổi chi phí dự phòng/thu nhập bất thường."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** `Nhóm 2 < 2.0%`, `Nhóm 5 < 1.2%` tổng dư nợ; `Lãi dự thu/TTS < 1.5%`.\n"
                "- **Lưu ý dễ hiểu sai:** Dữ liệu ở đây thuộc **kỳ hiệu lực PDF 2026** (hoặc bản soát xét `6T/2026`); khi người dùng chọn quý lịch sử trước 2026 trên thanh lọc, giá trị thuyết minh 2026 được giữ nguyên để đối chiếu kèm ghi chú."
            ),
            "formula": (
                r"- **Tỷ trọng từng nhóm nợ $g \in \{2..5\}$:** $\frac{\text{Dư nợ Nhóm } g}{\sum_{k=1}^{5}\text{Dư nợ Nhóm } k} \times 100\%$." + "\n"
                r"- **Đối chiếu chéo DQ PDF:** $\text{Loan Diff (\%)} = \frac{\lvert \sum_{k=1}^{5}\text{PDF}_k - \text{DB Loans}\rvert}{\text{DB Loans}} \times 100\%$."
            ),
            "cross_check": (
                "Bấm nút **📑 Bằng chứng Trang PDF & DQ** ở thanh công cụ đầu trang để xem chính xác số trang PDF trích xuất và so sánh từng dòng với database."
            ),
        },
        render_body_fn=_body,
        key_prefix=f"q62_{tk}",
    )


@st.fragment
def _render_q6_3_fragment(bundle: Dict[str, Any]) -> None:
    tk = bundle["ticker"]
    wf = bundle["waterfall"]
    hist = bundle["history"]

    def _body():
        bm = st.segmented_control(
            "Góc nhìn Cột 3",
            options=["Thác Thu nhập TOI → PBT", "Tăng trưởng Tín dụng & LDR 35Q"],
            default="Thác Thu nhập TOI → PBT",
            key=f"p6_q63_bm_{tk}",
            label_visibility="collapsed",
        )
        if (bm or "").startswith("Thác"):
            if not wf:
                st.info("Chưa có dữ liệu kết quả kinh doanh.")
                return
            x_lbls = ["Thu lãi (NII)", "Phí (NFI)", "FX/CK/Khác", "Tổng TN (TOI)", "Chi phí HĐ", "Trước DP (PPOP)", "Dự phòng RRTD", "LNTT (PBT)"]
            measures = ["relative", "relative", "relative", "total", "relative", "total", "relative", "total"]
            y_vals = [wf["nii"], wf["nfi"], wf["other"], 0.0, -wf["opex"], 0.0, -wf["provision"], 0.0]
            fig = go.Figure(
                go.Waterfall(
                    orientation="v",
                    measure=measures,
                    x=x_lbls,
                    y=y_vals,
                    text=[f"{v:+.2f}" if m == "relative" else "" for v, m in zip(y_vals, measures)],
                    textposition="outside",
                    increasing=dict(marker=dict(color=COLOR_UP)),
                    decreasing=dict(marker=dict(color=COLOR_DOWN)),
                    totals=dict(marker=dict(color=DOMAIN_COLORS["P6_C3"])),
                    connector=dict(line=dict(color="#CBD5E1", width=1)),
                )
            )
            apply_plotly_layout(fig, height=250, margin=dict(l=38, r=10, t=22, b=40), show_legend=False)
            fig.update_yaxes(title_text="Nghìn tỷ VNĐ")
            st.plotly_chart(fig, use_container_width=True, key=f"p6_q63_wf_{tk}")
        else:
            if hist.empty:
                st.info("Chưa có chuỗi tăng trưởng 35 quý.")
                return
            fig = make_subplots(specs=[[{"secondary_y": True}]])
            fig.add_trace(go.Scatter(x=hist["quarter_label"], y=hist["loan_growth_yoy_pct"], mode="lines", name="Tăng trưởng TD YoY (%)", line=dict(color=DOMAIN_COLORS["P6_C3"], width=2.2)), secondary_y=False)
            fig.add_trace(go.Scatter(x=hist["quarter_label"], y=hist["deposit_growth_yoy_pct"], mode="lines", name="Tăng trưởng HĐ YoY (%)", line=dict(color="#0D9488", width=1.8, dash="dot")), secondary_y=False)
            fig.add_trace(go.Scatter(x=hist["quarter_label"], y=hist["ldr_pct"], mode="lines", name="LDR giản đơn (%)", line=dict(color="#D97706", width=1.8)), secondary_y=True)
            fig.add_hline(y=85.0, line_dash="dash", line_color="#94A3B8", secondary_y=True)
            apply_plotly_layout(fig, height=250, margin=dict(l=36, r=36, t=18, b=30), show_legend=True)
            fig.update_yaxes(title_text="YoY (%)", secondary_y=False)
            fig.update_yaxes(title_text="LDR (%)", secondary_y=True)
            st.plotly_chart(fig, use_container_width=True, key=f"p6_q63_ldr_{tk}")

    render_chart_card(
        title="Dòng chảy Thu nhập TOI → PBT & Cân đối Tín dụng / Huy động",
        subtitle="Phân rã lãi thuần + phí dịch vụ – chi phí vận hành – dự phòng rủi ro tín dụng.",
        help_parts={
            "anatomy": (
                "Cột 3 phân tích **động cơ tạo lợi nhuận và cân đối nguồn vốn** qua 2 tab: "
                "**Tab 1 (`Thác Thu nhập TOI → PBT`)** dựng thác cộng trừ từ các nguồn thu (**NII**, **NFI**, **FX/CK/Khác**) → Tổng thu nhập hoạt động (**TOI**) → trừ **Chi phí HĐ (OPEX)** ra **Lợi nhuận trước dự phòng (PPOP)** → trừ **Dự phòng RRTD** ra **LNTT (PBT)**. "
                "**Tab 2 (`Tín dụng & LDR 35Q`)** đối chiếu tăng trưởng cho vay YoY vs tiền gửi YoY và tỷ lệ `LDR giản đơn`."
            ),
            "how_to_read": (
                "- **Thác thu nhập (Tab 1):** So sánh độ cao giữa thanh xanh **PPOP** (năng lực tạo tiền cốt lõi) với thanh đỏ **Dự phòng RRTD**. Nếu cột dự phòng ăn mòn phần lớn PPOP, phần lợi nhuận giữ lại cho cổ đông bị thu hẹp đáng kể.\n"
                "- **Cân đối Tín dụng / Huy động (Tab 2):** Khi đường tăng trưởng cho vay duy trì cao hơn tăng trưởng tiền gửi nhiều quý liên tiếp, đường `LDR` thường có xu hướng dâng lên."
            ),
            "thresholds_caveats": (
                "- **Tham chiếu VN:** Tỷ trọng chi phí dự phòng $< 30\\%\\text{–}35\\%$ trên `PPOP` phản ánh áp lực trích lập nhẹ; thu nhập ngoài lãi $> 20\\%$ `TOI` cho thấy nguồn thu đa dạng. Ngưỡng tham chiếu `LDR giản đơn` thường quanh vạch nét đứt `85%`.\n"
                "- **Lưu ý dễ hiểu sai:** `LDR giản đơn` (Dư nợ / Tiền gửi KH) trên BCTC công khai là thước đo rút gọn — **không đồng nhất** với `LDR pháp quy Thông tư 22/2019` (có tính thêm giấy tờ có giá và điều chỉnh theo kỳ hạn)."
            ),
            "formula": (
                r"- **Chuỗi thác KQKD:** $\text{TOI} = \text{NII} + \text{NFI} + \text{Khác}$; $\text{PPOP} = \text{TOI} - \text{OPEX}$; $\text{PBT} = \text{PPOP} - \text{Provision}$." + "\n"
                r"- **LDR giản đơn (%):** $\text{LDR} = \frac{\text{Tổng dư nợ cho vay KH}}{\text{Tổng tiền gửi KH}} \times 100\%$."
            ),
            "cross_check": (
                "Bấm nút **Quản trị & Thị phần (HĐQT)** ở thanh đầu trang hoặc chuyển sang **⚔️ So sánh** để đặt dòng chảy TOI → PBT và LDR của `{tk}` cạnh các ngân hàng cùng phân khúc."
            ),
        },
        render_body_fn=_body,
        key_prefix=f"q63_{tk}",
    )


def render_p6() -> None:
    mode = get_active_data_mode()
    dim = load_dim_bank(mode)
    all_tickers = sorted(dim["ticker"].tolist()) if not dim.empty else ["MBB"]
    quarters = get_available_quarters(mode)

    tk = st.session_state.get("drilldown_ticker", "MBB")
    if tk not in all_tickers:
        tk = all_tickers[0]
    cur_q = st.session_state.get("global_quarter", quarters[0])
    if cur_q not in quarters:
        cur_q = quarters[0]

    bundle = get_bank_360_bundle(tk, cur_q, mode)
    _render_top_bar_and_verdict(bundle, all_tickers, quarters)

    if st.session_state.pop("_p6_open_pdf_dlg", False):
        _open_pdf_evidence_dialog(bundle)
    if st.session_state.pop("_p6_open_gov_dlg", False):
        _open_governance_dialog(bundle)

    row = bundle["row"]
    med = bundle["medians"]
    pdf = bundle["pdf"]

    col1, col2, col3 = st.columns(3)

    # --- CỘT 1 (TEAL): SỨC KHỎE CAMELS & ĐỊNH GIÁ ---
    with col1:
        st.markdown(f"<div style='background:{DOMAIN_COLORS['P6_C1']};color:#fff;padding:6px 10px;border-radius:8px;font-weight:700;font-size:0.82rem;margin-bottom:6px;'>🛡️ SỨC KHỎE CAMELS & ĐỊNH GIÁ</div>", unsafe_allow_html=True)
        r1a, r1b = st.columns(2)
        roe_v = safe_float(row.get("roe_pct"))
        roe_d = safe_float(row.get("roe_qoq_bps"))
        pb_v = safe_float(row.get("pb_ratio"))
        ols_v = safe_float(row.get("ols_residual_pct"))
        npl_v = safe_float(row.get("npl_pct"))
        npl_d = safe_float(row.get("npl_qoq_bps"))
        llr_v = safe_float(row.get("llr_pct"))
        llr_d = safe_float(row.get("llr_qoq_pct"))

        with r1a:
            render_kpi_card("ROE (%)", f"{roe_v:.1f}%" if roe_v is not None else "—", f"{roe_d:+.0f} bps QoQ" if roe_d is not None else f"TV ngành {med.get('roe_pct', 0):.1f}%", delta_val=roe_d, alert_text="< 12%" if (roe_v is not None and roe_v < 12) else None, accent_color=DOMAIN_COLORS["P6_C1"])
        with r1b:
            render_kpi_card("P/B & OLS Diff", f"{pb_v:.2f}x" if pb_v is not None else "—", f"OLS {ols_v:+.1f}%" if ols_v is not None else "—", delta_val=ols_v, invert_color=True, alert_text="Đắt >+15%" if (ols_v is not None and ols_v > 15) else None, accent_color=DOMAIN_COLORS["P6_C1"])
        r2a, r2b = st.columns(2)
        with r2a:
            render_kpi_card("Nợ xấu NPL (%)", f"{npl_v:.2f}%" if npl_v is not None else "—", f"{npl_d:+.0f} bps QoQ" if npl_d is not None else "", delta_val=npl_d, invert_color=True, alert_text="> 2.5%" if (npl_v is not None and npl_v > 2.5) else None, accent_color=DOMAIN_COLORS["P6_C1"])
        with r2b:
            render_kpi_card("Bao phủ LLR (%)", f"{llr_v:.1f}%" if llr_v is not None else "—", f"{llr_d:+.1f} đpt QoQ" if llr_d is not None else "", delta_val=llr_d, alert_text="< 65%" if (llr_v is not None and llr_v < 65) else None, accent_color=DOMAIN_COLORS["P6_C1"])
        _render_q6_1_fragment(bundle)

    # --- CỘT 2 (BURNT ORANGE): THUYẾT MINH PDF & RỦI RO TT11 ---
    with col2:
        st.markdown(f"<div style='background:{DOMAIN_COLORS['P6_C2']};color:#fff;padding:6px 10px;border-radius:8px;font-weight:700;font-size:0.82rem;margin-bottom:6px;'>📑 THUYẾT MINH PDF & RỦI RO TT11</div>", unsafe_allow_html=True)
        yr_cur, _ = parse_quarter_str(cur_q)
        if yr_cur < 2026:
            st.info(f"ℹ️ Hồ sơ PDF bên dưới thuộc kỳ mới nhất 2026 (kỳ BCTC đang xem là {cur_q}).")
        g2_v = safe_float(pdf.get("effective_group_2_ratio_pct"))
        acc_v = safe_float(pdf.get("effective_accrued_interest_to_assets_pct"))
        tp_v = safe_float(pdf.get("effective_corp_bond_to_loans_pct"))
        re_v = safe_float(pdf.get("effective_re_lending_ratio_pct"))
        eff_p = str(pdf.get("effective_period") or "2026Q3")

        o1a, o1b = st.columns(2)
        with o1a:
            render_kpi_card("Nợ nhóm 2 (PDF)", f"{g2_v:.2f}%" if g2_v is not None else "Chưa TM", f"Nguồn {eff_p}", delta_val=(g2_v - 2.0) if g2_v is not None else None, invert_color=True, alert_text="> 2.5%" if (g2_v is not None and g2_v > 2.5) else None, accent_color=DOMAIN_COLORS["P6_C2"])
        with o1b:
            render_kpi_card("Lãi dự thu / TTS", f"{acc_v:.2f}%" if acc_v is not None else "Chưa TM", f"Nguồn {eff_p}", delta_val=(acc_v - 1.5) if acc_v is not None else None, invert_color=True, alert_text="> 1.8%" if (acc_v is not None and acc_v > 1.8) else None, accent_color=DOMAIN_COLORS["P6_C2"])
        o2a, o2b = st.columns(2)
        with o2a:
            render_kpi_card("TPDN / Dư nợ", f"{tp_v:.2f}%" if tp_v is not None else "Chưa TM", f"Kỳ {pdf.get('corp_bond_source_period') or eff_p}" if tp_v is not None else "Không tách TPDN", delta_val=(tp_v - 5.0) if tp_v is not None else None, invert_color=True, alert_text="> 8%" if (tp_v is not None and tp_v > 8.0) else None, accent_color=DOMAIN_COLORS["P6_C2"])
        with o2b:
            render_kpi_card("Cho vay BĐS / Dư nợ", f"{re_v:.2f}%" if re_v is not None else "Chưa tách BĐS", f"Kỳ {pdf.get('re_lending_source_period') or eff_p}" if re_v is not None else "Không thuyết minh", delta_val=(re_v - 15.0) if re_v is not None else None, invert_color=True, alert_text="> 22%" if (re_v is not None and re_v > 22.0) else None, accent_color=DOMAIN_COLORS["P6_C2"])
        _render_q6_2_fragment(bundle)

    # --- CỘT 3 (DEEP PURPLE): SINH LỜI, CHI PHÍ & THANH KHOẢN ---
    with col3:
        st.markdown(f"<div style='background:{DOMAIN_COLORS['P6_C3']};color:#fff;padding:6px 10px;border-radius:8px;font-weight:700;font-size:0.82rem;margin-bottom:6px;'>💰 SINH LỜI, CHI PHÍ & THANH KHOẢN</div>", unsafe_allow_html=True)
        nim_v = safe_float(row.get("nim_pct"))
        nim_d = safe_float(row.get("nim_qoq_bps"))
        cir_v = safe_float(row.get("cir_pct"))
        cir_d = safe_float(row.get("cir_qoq_pct"))
        casa_v = safe_float(row.get("casa_pct"))
        casa_d = safe_float(row.get("casa_qoq_bps"))
        ldr_v = safe_float(row.get("ldr_pct"))
        car_v = safe_float(row.get("car_pct"))

        p1a, p1b = st.columns(2)
        with p1a:
            render_kpi_card("Biên lãi ròng NIM", f"{nim_v:.2f}%" if nim_v is not None else "—", f"{nim_d:+.0f} bps QoQ" if nim_d is not None else "", delta_val=nim_d, alert_text="< 2.5%" if (nim_v is not None and nim_v < 2.5) else None, accent_color=DOMAIN_COLORS["P6_C3"])
        with p1b:
            render_kpi_card("Chi phí / Thu nhập CIR", f"{cir_v:.1f}%" if cir_v is not None else "—", f"{cir_d:+.1f} đpt QoQ" if cir_d is not None else "", delta_val=cir_d, invert_color=True, alert_text="> 48%" if (cir_v is not None and cir_v > 48) else None, accent_color=DOMAIN_COLORS["P6_C3"])
        p2a, p2b = st.columns(2)
        with p2a:
            render_kpi_card("Vốn rẻ CASA (%)", f"{casa_v:.1f}%" if casa_v is not None else "—", f"{casa_d:+.0f} bps QoQ" if casa_d is not None else "", delta_val=casa_d, alert_text="< 12%" if (casa_v is not None and casa_v < 12) else None, accent_color=DOMAIN_COLORS["P6_C3"])
        with p2b:
            car_sub = f"CAR: {car_v:.1f}%" if car_v is not None else "CAR: Chưa tách"
            render_kpi_card("LDR (TD / Huy động)", f"{ldr_v:.1f}%" if ldr_v is not None else "—", car_sub, neutral_delta=True, alert_text="LDR>95%" if (ldr_v is not None and ldr_v > 95) else None, accent_color=DOMAIN_COLORS["P6_C3"])
        _render_q6_3_fragment(bundle)
