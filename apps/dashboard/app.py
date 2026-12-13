"""Entrypoint & 5-Page Router for Vietnam Banking BI Dashboard (v2)."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

REPO_ROOT = Path(__file__).resolve().parents[2]
for _p in (str(REPO_ROOT), str(REPO_ROOT / "apps"), str(REPO_ROOT / "src")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from apps.dashboard.components.guide_dialogs import render_page_intro_bar
from apps.dashboard.components.header_nav import render_top_nav
from apps.dashboard.components.theme import inject_global_css
from apps.dashboard.pages.page1_news import render_page1_news
from apps.dashboard.pages.page2_overview_network import render_page2_overview_network
from apps.dashboard.pages.page3_screener_compare import render_page3_screener_compare
from apps.dashboard.pages.page4_bank_detail import render_page4_bank_detail
from apps.dashboard.pages.page5_interactive_lab import render_page5_interactive_lab


def init_session_state() -> None:
    defaults = {
        "active_page": "P1",
        "previous_page": "P1",
        "data_source_mode": "auto",
        "global_quarter": "2026Q3",
        "compare_tickers": ["VCB", "TCB", "MBB"],
        "drilldown_ticker": "MBB",
        "p1_page_idx": 0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def main() -> None:
    st.set_page_config(
        page_title="VN Banking BI · Phân tích & Kiểm chứng Ngân hàng Việt Nam",
        page_icon="🏦",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    init_session_state()
    active_p = st.session_state.get("active_page", "P1")
    inject_global_css(active_p)
    render_top_nav()
    render_page_intro_bar(active_p)

    page_map = {
        "P1": render_page1_news,
        "P2": render_page2_overview_network,
        "P3": render_page3_screener_compare,
        "P4": render_page4_bank_detail,
        "P5": render_page5_interactive_lab,
    }
    page_fn = page_map.get(active_p, render_page1_news)
    page_fn()


if __name__ == "__main__":
    main()
