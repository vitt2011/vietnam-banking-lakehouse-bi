"""Active Filter Chips strip for 1-way Master -> Detail cross-filtering."""

from __future__ import annotations

from typing import List, Tuple

import streamlit as st


def render_active_filter_chips(chips: List[Tuple[str, str]], key_prefix: str = "filter") -> None:
    """
    Display removable filter chips when Master -> Detail cross-filtering is active.
    `chips`: list of (label_text, session_state_key_to_clear).
    """
    active = [(lbl, s_key) for lbl, s_key in chips if st.session_state.get(s_key)]
    if not active:
        return

    with st.container(border=True):
        cols = st.columns([1.2] + [1.2] * len(active) + [1.3, 3.0])
        with cols[0]:
            st.markdown("<div style='font-size:0.8rem;font-weight:700;padding-top:5px;'>🎯 Đang lọc theo:</div>", unsafe_allow_html=True)
        for idx, (lbl, s_key) in enumerate(active, start=1):
            with cols[idx]:
                val = st.session_state.get(s_key)
                if st.button(f"{lbl}: {val} ✕", key=f"{key_prefix}_chip_{s_key}", use_container_width=True):
                    st.session_state[s_key] = None
                    st.rerun()
        with cols[len(active) + 1]:
            if st.button("✕ Xóa tất cả lọc trang", key=f"{key_prefix}_clear_all", type="secondary", use_container_width=True):
                for _, s_key in active:
                    st.session_state[s_key] = None
                st.rerun()
