"""3-Layer Progressive Disclosure Chart Card wrapper with 2-tab [💡 Chi tiết] st.popover."""

from __future__ import annotations

import html
from typing import Callable, Dict, Optional

import streamlit as st


def render_chart_card(
    title: str,
    subtitle: str,
    help_parts: Dict[str, str],
    render_body_fn: Callable[[], None],
    footer_text: Optional[str] = None,
    key_prefix: str = "card",
) -> None:
    """
    Standard V2 card:
      Layer 1 (always visible): Bold Question Title + Unit + 1-line dynamic subtitle
      Layer 2 ([💡 Chi tiết] st.popover): 2 tabs —
        - Tab 1 (📖 Cách đọc & Giải phẫu): anatomy, how_to_read, thresholds_caveats
        - Tab 2 (📐 Công thức & Quy ước): formula, cross_check + neutral disclaimer
    """
    with st.container(border=True):
        c_title, c_help = st.columns([0.68, 0.32], vertical_alignment="top")
        with c_title:
            st.markdown(
                f'<div class="vn-card-q">{html.escape(title)}</div>'
                f'<div class="vn-card-sub">{html.escape(subtitle)}</div>',
                unsafe_allow_html=True,
            )
        with c_help:
            with st.popover("💡 Chi tiết", use_container_width=True):
                tab_read, tab_math = st.tabs(
                    ["📖 Cách đọc & Giải phẫu", "📐 Công thức & Quy ước"]
                )
                anatomy_txt = help_parts.get("anatomy") or help_parts.get("what", "")
                read_txt = help_parts.get("how_to_read") or help_parts.get(
                    "read_10s", ""
                )
                thresh_txt = help_parts.get("thresholds_caveats") or help_parts.get(
                    "thresholds", ""
                )
                formula_txt = help_parts.get("formula", "—")
                cross_txt = help_parts.get("cross_check") or help_parts.get(
                    "action", ""
                )

                with tab_read:
                    st.markdown(f"**1. Mục đích & Giải phẫu biểu đồ**  \n{anatomy_txt}")
                    st.markdown(f"**2. Cách đọc theo từng vùng / kịch bản**  \n{read_txt}")
                    st.markdown(
                        f"**3. Ngưỡng tham chiếu VN & Lưu ý dễ hiểu sai**  \n{thresh_txt}"
                    )

                with tab_math:
                    st.markdown(
                        f"**1. Công thức & Quy ước tính trong hệ thống**  \n{formula_txt}"
                    )
                    st.markdown(f"**2. Gợi ý đối chiếu chéo**  \n{cross_txt}")

                st.caption(
                    "ℹ️ Nội dung chỉ nhằm giải thích cách đọc dữ liệu và công thức tính trong hệ thống, "
                    "không phải khuyến nghị đầu tư."
                )

        render_body_fn()

        if footer_text:
            st.markdown(f'<div class="vn-card-foot">{html.escape(footer_text)}</div>', unsafe_allow_html=True)
