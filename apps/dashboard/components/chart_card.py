"""Chart Card wrapper with human-friendly explanation popover (Why -> How to read -> Optional technical formula)."""

from __future__ import annotations

import html
from typing import Callable, Dict, List, Optional

import streamlit as st

from apps.dashboard.services.bi_rules import get_metric_info


def render_chart_card(
    title: str,
    subtitle: str,
    render_body_fn: Callable[[], None],
    metric_keys: Optional[List[str]] = None,
    notes: Optional[List[str]] = None,
    help_parts: Optional[Dict[str, str]] = None,
    footer_text: Optional[str] = None,
    key_prefix: str = "card",
) -> None:
    """Render elevated card with plain-Vietnamese explanation popover (formulas tucked away cleanly)."""
    with st.container(border=True):
        c_title, c_help = st.columns([0.74, 0.26], vertical_alignment="top")
        with c_title:
            st.markdown(
                f'<div class="vn-card-q">{html.escape(title)}</div>'
                f'<div class="vn-card-sub">{html.escape(subtitle)}</div>',
                unsafe_allow_html=True,
            )
        with c_help:
            has_help = bool(metric_keys or notes or help_parts)
            if has_help:
                with st.popover("ⓘ Giải thích", use_container_width=False):
                    if help_parts:
                        if help_parts.get("why"):
                            st.markdown(f"**Mục đích**  \n{help_parts['why']}")
                        if help_parts.get("how_to_read"):
                            st.markdown(f"**Cách đọc**  \n{help_parts['how_to_read']}")
                        if help_parts.get("formula_md"):
                            with st.expander("📐 Công thức tính chi tiết", expanded=False):
                                st.markdown(help_parts["formula_md"])
                        if help_parts.get("caveat"):
                            st.markdown(f"**Lưu ý:** {help_parts['caveat']}")

                    if notes:
                        for n in notes:
                            st.markdown(f"- {n}")

                    if metric_keys:
                        with st.expander("📐 Xem định nghĩa & công thức kỹ thuật", expanded=False):
                            for mk in metric_keys:
                                info = get_metric_info(mk)
                                if info:
                                    lbl = info.get("short_label") or info.get("name") or mk
                                    st.markdown(
                                        f"- **{lbl}:** {info.get('description', '')}  \n"
                                        f"  *Công thức:* {info.get('formula', '—')}"
                                    )

                    st.caption("Dữ liệu mang tính tham khảo, không phải khuyến nghị đầu tư.")

        render_body_fn()

        if footer_text:
            st.markdown(f'<div class="vn-card-foot">{html.escape(footer_text)}</div>', unsafe_allow_html=True)
