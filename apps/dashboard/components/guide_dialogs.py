"""Global System Guide & Per-Page Overview/Logic Overlay Dialogs (@st.dialog)."""

from __future__ import annotations

import html
from typing import Dict, List, Tuple

import streamlit as st


# ---------------------------------------------------------------------------
# PER-PAGE STRUCTURED OVERVIEWS (PLAIN VIETNAMESE, ZERO DEV JARGON)
# ---------------------------------------------------------------------------
PAGE_GUIDES: Dict[str, Dict[str, object]] = {
    "P1": {
        "title": "Trang 1 · Tin tức Ngành Ngân hàng",
        "one_liner": "Tổng hợp diễn biến thị trường đầu ngày, tin báo chí ngành ngân hàng và văn bản công bố chính thức của 27 ngân hàng niêm yết.",
        "goal": (
            "Cung cấp thông tin thị trường chứng khoán, các chỉ số vĩ mô tiền tệ (lãi suất, tỷ giá), "
            "tin tức chọn lọc theo ngành ngân hàng và văn bản công bố thông tin mới nhất."
        ),
        "sections": [
            ("1. Dải chỉ số đầu ngày", "Theo dõi VN-Index, nhóm cổ phiếu tài chính dẫn dắt (VNFINLEAD), lãi suất tái cấp vốn (NHNN) và tỷ giá USD/VND."),
            ("2. Khu Tin tức & Công bố chính thức", "Lọc theo 1 trong 27 mã ngân hàng, khoảng thời gian (7 ngày / 30 ngày / 90 ngày) hoặc tách riêng văn bản công bố thông tin kèm file PDF."),
            ("3. Cột phải · Điểm nóng & Lịch sự kiện", "Thống kê mật độ tin tức theo mã trong 30 ngày và lịch cổ tức / chốt quyền gần nhất."),
        ],
        "flow": "Theo dõi dải chỉ số vĩ mô và tin tức chính → chuyển sang **Trang 2 (Toàn cảnh)** để xem tổng quan 27 ngân hàng hoặc **Trang 4 (Chi tiết NH)** để tra cứu riêng một mã.",
    },
    "P2": {
        "title": "Trang 2 · Toàn cảnh 27 Ngân hàng & Mạng lưới Sở hữu",
        "one_liner": "Tổng quan quy mô, hiệu quả sinh lời, cảnh báo rủi ro toàn ngành và cấu trúc cổ đông – sở hữu chéo của 27 ngân hàng.",
        "goal": (
            "Đặt toàn bộ 27 ngân hàng niêm yết trên cùng một hệ quy chiếu để quan sát xu hướng chu kỳ ngành, "
            "nhận diện các ngân hàng có tín hiệu cần theo dõi và cấu trúc sở hữu cổ đông lớn."
        ),
        "sections": [
            ("Tab 2.1 · 4 Thẻ chỉ số nhanh & Chu kỳ 8 năm", "Theo dõi tổng dư nợ, tổng lợi nhuận trước thuế, hiệu quả sinh lời trên vốn (ROE) và tỷ lệ nợ xấu toàn ngành giai đoạn 2018–2026."),
            ("Tab 2.1 · Bản đồ Định vị P/B – ROE (Định giá vs Sinh lời)", "Phân bố 27 ngân hàng theo 4 góc phần tư giữa khả năng sinh lời (ROE) và định giá (P/B). Nhấn vào từng điểm để mở nhanh hồ sơ ngân hàng."),
            ("Tab 2.1 · Bảng Ngân hàng Cần chú ý", "Tổng hợp các ngân hàng có chỉ tiêu cần theo dõi về nợ xấu, tỷ lệ bao phủ dự phòng, biến động lợi nhuận hoặc nợ nhóm 2."),
            ("Tab 2.2 · Đồ thị Mạng lưới Sở hữu & Hệ sinh thái", "Hiển thị cấu trúc sở hữu chéo giữa các ngân hàng (VCB → EIB, MBB), cổ đông Nhà nước, đối tác ngoại, tập đoàn lớn, các quỹ đồng sở hữu và công ty con."),
        ],
        "flow": "Xem tóm tắt toàn ngành ở Tab 2.1 → đối chiếu vị trí trên bản đồ P/B – ROE → kiểm tra cấu trúc cổ đông ở Tab 2.2 → chuyển sang **Trang 3 (So sánh)** để phân tích sâu 2–4 ngân hàng.",
    },
    "P3": {
        "title": "Trang 3 · Sàng lọc & So sánh Ngân hàng",
        "one_liner": "Lọc danh sách theo tiêu chí tài chính và so sánh trực tiếp 2–4 ngân hàng trên cùng khung dữ liệu.",
        "goal": (
            "Hỗ trợ thu gọn danh sách 27 ngân hàng theo bộ tiêu chí định sẵn hoặc tùy chỉnh, "
            "sau đó so sánh trực diện 2–4 ngân hàng về hiệu quả sinh lời, rủi ro tín dụng và hiệu suất giá cổ phiếu."
        ),
        "sections": [
            ("Khối trên · Bộ lọc & Bảng Sàng lọc", "Chọn bộ lọc tiêu chí (hoặc mở Bộ lọc nâng cao), sau đó chọn 2–4 mã ngân hàng muốn so sánh."),
            ("Tab 3A · Hiệu quả & Vị thế 27 NH", "So sánh cơ cấu biên lãi (lãi đầu ra so với chi phí vốn) và vị thế phân vị 9 chỉ tiêu tài chính trong toàn ngành."),
            ("Tab 3B · Rủi ro & Nợ xấu (BCTC + PDF)", "Đối chiếu nợ xấu (NPL), nợ nhóm 2, lãi dự thu, trái phiếu doanh nghiệp, cho vay bất động sản và bảng nhiệt NPL 8 quý."),
            ("Tab 3C · Diễn biến Lịch sử & Giá cổ phiếu", "Theo dõi chuỗi chỉ tiêu tài chính giai đoạn 2018–2026 và so sánh hiệu suất giá điều chỉnh với VN-Index."),
        ],
        "flow": "Áp dụng bộ lọc → chọn 2–4 ngân hàng → xem lần lượt **Tab 3A → 3B → 3C** → mở **Trang 4 (Chi tiết NH)** cho mã cần nghiên cứu chuyên sâu.",
    },
    "P4": {
        "title": "Trang 4 · Hồ sơ Chi tiết Ngân hàng",
        "one_liner": "Hồ sơ toàn diện của từng ngân hàng: cơ cấu lợi nhuận, 5 nhóm nợ từ thuyết minh PDF gốc, định giá lịch sử và công bố thông tin.",
        "goal": (
            "Tổng hợp đầy đủ số liệu trọng yếu của một ngân hàng — từ cơ cấu nguồn thu/chi phí, chất lượng tín dụng trích từ báo cáo PDF, "
            "vùng định giá lịch sử đến lịch sử công bố thông tin và cơ cấu quản trị."
        ),
        "sections": [
            ("Khối mở đầu · Điểm mạnh & Điểm cần theo dõi", "Tóm tắt vị thế phân vị của ngân hàng so với 26 ngân hàng còn lại trong cùng kỳ báo cáo."),
            ("Tab 4.1 · Kết quả Kinh doanh & Thác Lợi nhuận", "Thể hiện đóng góp từng nguồn thu nhập, chi phí vận hành và trích lập dự phòng tạo nên lợi nhuận, kèm công văn giải trình biến động lợi nhuận."),
            ("Tab 4.2 · Chất lượng Tín dụng & Thuyết minh PDF", "Chi tiết 5 nhóm nợ theo Thông tư 31/2024, lãi dự thu, trái phiếu doanh nghiệp, cho vay bất động sản, ý kiến kiểm toán và liên kết mở PDF gốc."),
            ("Tab 4.3 · Định giá Lịch sử, Giá & Công bố", "So sánh P/B hiện tại với phân vị 8 năm của chính ngân hàng đó, theo dõi giá cổ phiếu gắn sự kiện quyền và tra cứu công bố thông tin."),
        ],
        "flow": "Xem tóm tắt vị thế → kiểm tra lần lượt **Tab 4.1 → 4.2 → 4.3** → chuyển sang **Trang 5 (Kiểm chứng)** để kiểm định độ nhạy vĩ mô của cổ phiếu.",
    },
    "P5": {
        "title": "Trang 5 · Kiểm chứng Độ nhạy Vĩ mô",
        "one_liner": "Ma trận kiểm định độ nhạy giữa 6 yếu tố vĩ mô với 27 ngân hàng niêm yết và phân tích chuyên sâu theo độ trễ lịch sử.",
        "goal": (
            "Đo lường và kiểm định thống kê tác động thực tế của các yếu tố vĩ mô (tỷ giá, lãi suất Mỹ, giá dầu, vàng...) lên diễn biến giá cổ phiếu của 27 ngân hàng "
            "qua nhiều mức độ trễ, tách bạch tín hiệu có ý nghĩa thống kê khỏi biến động ngẫu nhiên."
        ),
        "sections": [
            ("Thanh điều khiển chung", "Thiết lập giai đoạn (1 năm / 3 năm / 5 năm / Toàn bộ), tần suất (Theo ngày / Theo tuần) và độ trễ kiểm tra k (k ≥ 1 hoặc bao gồm k = 0)."),
            ("Tầng 1 · Ma trận Độ nhạy & Xếp hạng 27 NH", "Quét đồng thời 168 cặp (6 yếu tố vĩ mô × 28 cột gồm Trung bình 27 NH và từng mã); tự làm nhạt các ô chưa đạt mức tin cậy để nổi bật tín hiệu rõ (★★) và hỗ trợ xếp hạng theo từng yếu tố."),
            ("Tầng 2 · Kiểm chứng Chuyên sâu Cặp đang chọn", "Chọn trực tiếp một ô trên ma trận hoặc cột xếp hạng để xem phản ứng giá theo từng độ trễ k, phân bố quan sát thực tế và độ ổn định qua 2 nửa giai đoạn."),
        ],
        "flow": "Quan sát **Ma trận Độ nhạy (Tầng 1)** để lọc các ô có dấu **`★★`** → chọn ô hoặc mã ngân hàng bất kỳ → kiểm tra kết quả chi tiết tại **Tầng 2**.",
    },
}


@st.dialog("🧭 Hướng dẫn sử dụng", width="large")
def open_system_guide_dialog() -> None:
    """Global system onboarding dialog explaining the 5-page analytical workflow."""
    st.markdown(
        "Hệ thống được tổ chức theo trình tự phân tích từ bối cảnh thị trường, toàn cảnh ngành, "
        "sàng lọc – so sánh đến hồ sơ chi tiết ngân hàng và kiểm chứng định lượng."
    )

    steps: List[Tuple[str, str, str]] = [
        (
            "Bước 1 · 📰 Trang 1 — Tin tức",
            "Cập nhật thị trường và ngành ngân hàng hàng ngày",
            "Theo dõi VN-Index, VNFINLEAD, lãi suất, tỷ giá, các bài báo đã lọc theo ngành ngân hàng và văn bản công bố chính thức kèm lịch sự kiện.",
        ),
        (
            "Bước 2 · 📊 Trang 2 — Toàn cảnh & Mạng lưới",
            "Quan sát toàn bộ 27 ngân hàng niêm yết",
            "Xem chu kỳ lợi nhuận – nợ xấu 8 năm, bản đồ định giá so với hiệu quả sinh lời (P/B – ROE), danh sách mã cần chú ý và đồ thị mạng lưới cổ đông / sở hữu chéo.",
        ),
        (
            "Bước 3 · ⚖️ Trang 3 — Sàng lọc & So sánh",
            "Lọc danh sách và so sánh trực tiếp 2–4 ngân hàng",
            "Dùng bộ lọc theo tiêu chí cụ thể, sau đó so sánh 3 khía cạnh: Hiệu quả sinh lời, Rủi ro nợ xấu (kèm thuyết minh PDF) và Lịch sử tài chính – giá cổ phiếu.",
        ),
        (
            "Bước 4 · 🏛️ Trang 4 — Chi tiết Ngân hàng",
            "Phân tích chuyên sâu một ngân hàng cụ thể",
            "Xem thác lợi nhuận, công văn giải trình, cơ cấu 5 nhóm nợ theo Thông tư 31/2024, đối chứng PDF gốc, vùng định giá P/B lịch sử và công bố thông tin.",
        ),
        (
            "Bước 5 · 🧪 Trang 5 — Kiểm chứng Độ nhạy Vĩ mô",
            "Phân tích độ nhạy vĩ mô × 27 ngân hàng và kiểm định độ trễ",
            "Quét đồng loạt 27 ngân hàng theo giai đoạn, tần suất và độ trễ k để xác định tín hiệu thống kê và kiểm tra độ ổn định qua hai nửa giai đoạn.",
        ),
    ]

    for badge, head, body in steps:
        with st.container(border=True):
            st.markdown(f"**{badge}** — *{head}*")
            st.caption(body)

    st.info(
        "Mỗi trang có nút **📖 Tóm tắt trang này** ở góc trên phải và nút **ⓘ Giải thích** trên từng biểu đồ để tra cứu nhanh cấu trúc và cách đọc."
    )


@st.dialog("📖 Giới thiệu trang", width="large")
def open_page_overview_dialog(page_code: str) -> None:
    """Per-page modal explaining what this page covers, its charts, and reading order."""
    info = PAGE_GUIDES.get(page_code, PAGE_GUIDES["P1"])
    st.markdown(f"### {info['title']}")
    st.markdown(f"**Mục tiêu**  \n{info['goal']}")

    st.markdown("**Cấu trúc trang (từ trên xuống dưới):**")
    for sec_name, sec_desc in info["sections"]:  # type: ignore[attr-defined]
        st.markdown(f"- **{sec_name}:** {sec_desc}")

    st.success(f"**Luồng theo dõi:** {info['flow']}")


def render_page_intro_bar(page_code: str) -> None:
    """Compact tinted top strip on every page with 1-line summary + [📖 Tóm tắt trang này] overlay trigger."""
    info = PAGE_GUIDES.get(page_code, PAGE_GUIDES["P1"])
    c_txt, c_btn = st.columns([0.80, 0.20], vertical_alignment="center")
    with c_txt:
        st.markdown(
            f'<div class="vn-page-intro">📌 {html.escape(str(info["one_liner"]))}</div>',
            unsafe_allow_html=True,
        )
    with c_btn:
        if st.button(
            "📖 Tóm tắt trang này",
            key=f"btn_page_overview_{page_code}",
            type="secondary",
            use_container_width=True,
            help="Mở hộp thoại tóm tắt mục đích, danh sách biểu đồ và cách đọc trang này",
        ):
            open_page_overview_dialog(page_code)
