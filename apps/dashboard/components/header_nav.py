"""Top-Bar 5-Page Navigation Header with Global Guide, quick [Chi tiết NH], and compact [ⓘ Dữ liệu]."""

from __future__ import annotations

import html
import streamlit as st

from apps.dashboard.components.data_info_dialog import open_data_info_dialog
from apps.dashboard.components.guide_dialogs import open_system_guide_dialog
from apps.dashboard.components.theme import DOMAIN_COLORS
from apps.dashboard.services.bi_rules import PB_VALUATION_DATE_STR
from apps.dashboard.services.query_service import (
    get_active_data_mode,
    get_latest_pb_date_str,
    load_session_pulse,
)

PAGE_META = {
    "P1": (
        "Tin tức Ngành Ngân hàng",
        "Bản tin hàng ngày theo ngành ngân hàng, vĩ mô tiền tệ & công bố thông tin 27 ngân hàng niêm yết",
    ),
    "P2": (
        "Toàn cảnh 27 Ngân hàng & Mạng lưới Sở hữu",
        "Tổng quan tài chính toàn ngành, định vị P/B – ROE, cảnh báo rủi ro & mạng lưới sở hữu",
    ),
    "P3": (
        "Sàng lọc & So sánh Ngân hàng",
        "Sàng lọc theo bộ tiêu chí & so sánh trực tiếp 2–4 ngân hàng về hiệu quả, rủi ro và diễn biến giá",
    ),
    "P4": (
        "Chi tiết Ngân hàng",
        "Hồ sơ từng ngân hàng: nguồn lợi nhuận, chất lượng nợ từ PDF gốc, định giá lịch sử & sự kiện",
    ),
    "P5": (
        "Kiểm chứng Độ nhạy Vĩ mô",
        "Phân tích độ nhạy giữa các yếu tố vĩ mô với 27 ngân hàng niêm yết và kiểm định theo độ trễ",
    ),
}

MAIN_NAV_ITEMS = [
    ("P1", "📰 1. Tin tức"),
    ("P2", "📊 2. Toàn cảnh"),
    ("P3", "⚖️ 3. So sánh"),
    ("P4", "🏛️ 4. Chi tiết NH"),
    ("P5", "🧪 5. Kiểm chứng"),
]


def navigate_to(target_page: str, ticker: str | None = None) -> None:
    cur = st.session_state.get("active_page", "P1")
    if target_page == "P4" and cur != "P4":
        st.session_state["previous_page"] = cur
    if ticker:
        st.session_state["drilldown_ticker"] = str(ticker).upper()
    st.session_state["active_page"] = target_page


def render_top_nav() -> None:
    """Render clean 5-page header banner + navigation bar + Global Guide + Data Info modal."""
    active_page = st.session_state.get("active_page", "P1")
    quarter = st.session_state.get("global_quarter", "2026Q3")
    title, subtitle = PAGE_META.get(active_page, PAGE_META["P1"])
    banner_color = DOMAIN_COLORS.get(active_page, DOMAIN_COLORS["P1"])

    if active_page == "P4":
        cur_tk = st.session_state.get("drilldown_ticker", "MBB")
        title = f"Chi tiết Ngân hàng: {cur_tk}"

    sp = load_session_pulse()
    td_raw = str(sp.get("trading_date") or "2026-12-11")
    td_fmt = f"{td_raw[8:10]}/{td_raw[5:7]}/{td_raw[0:4]}" if len(td_raw) >= 10 else "11/12/2026"
    pb_fmt = get_latest_pb_date_str()
    mode_lbl = "Parquet" if get_active_data_mode() == "parquet" else "PostgreSQL"

    st.markdown(
        f"""
        <div class="vn-header-banner" style="background: linear-gradient(95deg, {banner_color} 0%, #0F172A 100%);">
            <div>
                <div class="vn-header-title">🏦 VN Banking BI · {html.escape(title)}</div>
                <div class="vn-header-sub">{html.escape(subtitle)}</div>
            </div>
            <div class="vn-header-status">
                🟢 Giá: {html.escape(td_fmt)} · BCTC: {html.escape(quarter)} · P/B: {html.escape(pb_fmt)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns([1.10, 0.98, 1.14, 0.98, 1.18, 1.14, 0.90, 0.42], gap="small")
    with cols[0]:
        if st.button(
            "🧭 Hướng dẫn",
            key="nav_btn_guide",
            type="secondary",
            use_container_width=True,
            help="Xem hướng dẫn sử dụng hệ thống",
        ):
            open_system_guide_dialog()

    for idx, (code, label) in enumerate(MAIN_NAV_ITEMS):
        with cols[idx + 1]:
            btn_type = "primary" if active_page == code else "secondary"
            if st.button(label, key=f"nav_pill_{code}", type=btn_type, use_container_width=True):
                navigate_to(code)
                st.rerun()

    with cols[6]:
        if st.button(
            "ⓘ Dữ liệu",
            key="nav_btn_data_info",
            type="secondary",
            use_container_width=True,
            help="Xem độ phủ dữ liệu, trạng thái 27 PDF và Từ điển chỉ tiêu",
        ):
            open_data_info_dialog()

    with cols[7]:
        with st.popover("⚙️", use_container_width=True):
            mode_map = {
                "auto": "Tự động (Ưu tiên bản lưu nhanh)",
                "parquet": "Dữ liệu nén cục bộ (Offline)",
                "postgres": "Cơ sở dữ liệu cục bộ",
            }
            cur_mode = st.session_state.get("data_source_mode", "auto")
            chosen = st.selectbox(
                "Nguồn dữ liệu",
                options=["auto", "parquet", "postgres"],
                index=["auto", "parquet", "postgres"].index(cur_mode) if cur_mode in mode_map else 0,
                format_func=lambda k: mode_map[k],
                key="nav_data_mode_select",
            )
            st.caption("Hệ thống tự động chọn nguồn dữ liệu phù hợp để chạy nhanh cả khi trực tuyến hoặc ngoại tuyến.")
            if chosen != cur_mode:
                st.session_state["data_source_mode"] = chosen
                st.rerun()
