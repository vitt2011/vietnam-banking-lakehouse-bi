"""Top-Bar Domain Header & Pill Navigation with always-visible [Chi tiết Ngân hàng] shortcut."""

from __future__ import annotations

import html
import streamlit as st

from apps.dashboard.components.metric_glossary import open_metric_glossary_dialog
from apps.dashboard.components.theme import DOMAIN_COLORS
from apps.dashboard.services.query_service import get_data_source_label

PAGE_META = {
    "P0": ("Tin tức & Diễn biến Ngành Ngân hàng", "Tổng hợp báo chí tài chính, chính sách tiền tệ – vĩ mô & công bố thông tin 27 ngân hàng Việt Nam"),
    "P1": ("Toàn cảnh Ngành & Diễn biến Phiên", "Diễn biến thị trường phiên gần nhất & sức khỏe tài chính 27 ngân hàng Việt Nam"),
    "P2": ("Sàng lọc Đa tiêu chí & Bộ quy tắc Định lượng", "Đánh giá tiêu chí định lượng, chất lượng tài sản & định giá P/B–ROE"),
    "P3": ("So sánh Đối đầu 2–4 Ngân hàng", "Đối chiếu CAMELS, hiệu suất giá chuẩn hóa & rủi ro từ Thuyết minh BCTC"),
    "P4": ("Động lực Giá, Vĩ mô & Sự kiện", "Xu hướng Ngày/Tuần/Tháng, bối cảnh vĩ mô & công bố thông tin chính thức"),
    "P5": ("Kiểm chứng Định lượng & Mô hình Thực nghiệm", "Phễu kiểm định giả thuyết FDR-BH, Lead-Lag vĩ mô & Backtest 35 quý ngoài mẫu"),
    "P6": ("Chi tiết Ngân hàng & Thuyết minh BCTC", "Thẩm định toàn diện 1 ngân hàng qua 3 cột phân tích & trích dẫn thuyết minh BCTC"),
}

MAIN_NAV_ITEMS = [
    ("P0", "📰 Tin tức"),
    ("P1", "Toàn cảnh"),
    ("P2", "Sàng lọc"),
    ("P3", "So sánh"),
    ("P4", "Thị trường"),
    ("P5", "Kiểm chứng"),
]

PAGE_SHORT_LABELS = {
    "P0": "Tin tức",
    "P1": "Toàn cảnh",
    "P2": "Sàng lọc",
    "P3": "So sánh",
    "P4": "Thị trường",
    "P5": "Kiểm chứng",
    "P6": "Chi tiết Ngân hàng",
}


def _navigate_to(target_page: str) -> None:
    cur = st.session_state.get("active_page", "P0")
    if target_page == "P6" and cur != "P6":
        st.session_state["previous_page"] = cur
    st.session_state["active_page"] = target_page


def render_top_nav() -> None:
    """Render compact domain-colored header banner + pill navigation + [🏛️ Chi tiết NH] pill."""
    active_page = st.session_state.get("active_page", "P0")
    quarter = st.session_state.get("global_quarter", "2026Q3")
    title, subtitle = PAGE_META.get(active_page, PAGE_META["P0"])
    banner_color = DOMAIN_COLORS.get(active_page, DOMAIN_COLORS["P0"])
    data_label = get_data_source_label(quarter)

    if active_page == "P6":
        ticker = st.session_state.get("drilldown_ticker", "MBB")
        title = f"CHI TIẾT NGÂN HÀNG: {ticker}"

    # Row 1: Domain-colored title banner + Data mode status pill
    st.markdown(
        f"""
        <div class="vn-header-banner" style="background: linear-gradient(90deg, {banner_color} 0%, #1E293B 100%);">
            <div>
                <div class="vn-header-title">🏦 VN BANKING BI · {html.escape(title)}</div>
                <div class="vn-header-sub">{html.escape(subtitle)}</div>
            </div>
            <div style="font-size:0.74rem;font-weight:600;background:rgba(255,255,255,0.16);padding:4px 10px;border-radius:999px;border:1px solid rgba(255,255,255,0.28);">
                🟢 {html.escape(data_label)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Row 2: 6 main pills + always-visible [🏛️ Chi tiết NH] pill + Glossary Dialog + compact Data Mode popover
    cols = st.columns([0.95, 0.92, 0.85, 0.85, 0.95, 1.00, 1.38, 1.02, 0.42])
    for idx, (code, label) in enumerate(MAIN_NAV_ITEMS):
        with cols[idx]:
            btn_type = "primary" if active_page == code else "secondary"
            if st.button(label, key=f"nav_pill_{code}", type=btn_type, use_container_width=True):
                _navigate_to(code)
                st.rerun()

    with cols[6]:
        cur_tk = st.session_state.get("drilldown_ticker", "MBB")
        btn_type_p6 = "primary" if active_page == "P6" else "secondary"
        if st.button(
            f"🏛️ Chi tiết NH ({cur_tk})",
            key="nav_pill_P6",
            type=btn_type_p6,
            use_container_width=True,
            help="Mở thẳng trang Chi tiết Ngân hàng & Bằng chứng PDF cho ngân hàng mục tiêu",
        ):
            _navigate_to("P6")
            st.rerun()

    with cols[7]:
        if st.button(
            "📘 Công thức",
            key="nav_btn_glossary",
            use_container_width=True,
            help="Mở Từ điển Chỉ số & Công thức tính toán của hệ thống",
        ):
            open_metric_glossary_dialog()

    with cols[8]:
        with st.popover("⚙️", use_container_width=True):
            mode_map = {
                "auto": "Tự động (Ưu tiên Parquet)",
                "parquet": "Parquet Snapshot",
                "postgres": "PostgreSQL Local",
            }
            cur_mode = st.session_state.get("data_source_mode", "auto")
            chosen = st.selectbox(
                "Nguồn dữ liệu (Dual-Mode)",
                options=["auto", "parquet", "postgres"],
                index=["auto", "parquet", "postgres"].index(cur_mode) if cur_mode in mode_map else 0,
                format_func=lambda k: mode_map[k],
                key="nav_data_mode_select",
            )
            st.caption("Dual-Mode tự động chuyển giữa Parquet Snapshot (Cloud/tốc độ cao) và PostgreSQL 16 local.")
            if chosen != cur_mode:
                st.session_state["data_source_mode"] = chosen
                st.rerun()
