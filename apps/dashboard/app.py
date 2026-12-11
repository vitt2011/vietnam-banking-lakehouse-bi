"""Entrypoint & Router for Vietnam Banking Lakehouse BI Dashboard."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

REPO_ROOT = Path(__file__).resolve().parents[2]
for _p in (str(REPO_ROOT), str(REPO_ROOT / "apps"), str(REPO_ROOT / "src")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from apps.dashboard.components.header_nav import render_top_nav
from apps.dashboard.components.theme import inject_global_css
from apps.dashboard.pages.p0_news_hub import render_p0_news_hub
from apps.dashboard.pages.p1_overview import render_p1
from apps.dashboard.pages.p2_screener import render_p2
from apps.dashboard.pages.p3_compare import render_p3
from apps.dashboard.pages.p4_market_macro import render_p4
from apps.dashboard.pages.p5_quant_proof import render_p5
from apps.dashboard.pages.p6_bank_360 import render_p6
from apps.dashboard.services.query_service import TIER_SEGMENTS
from apps.dashboard.services.rule_pass_engine import STRATEGY_PRESETS


def init_session_state() -> None:
    defaults = {
        "active_page": "P0",
        "previous_page": "P0",
        "data_source_mode": "auto",
        "global_quarter": "2026Q3",
        "global_tier_filter": list(TIER_SEGMENTS),
        "p1_search_ticker": "",
        "p1_cross_tier": None,
        "_p1_q12_sig": (),
        "p2_strategy_preset": "value_safe",
        "_p2_prev_preset_ctrl": "value_safe",
        "p2_thresholds": dict(STRATEGY_PRESETS["value_safe"]),
        "p2_cross_quadrant": None,
        "p2_cross_ticker": None,
        "_p2_q21_sig": (),
        "p2_gordon_ticker": "MBB",
        "p2_gordon_ke": 14.0,
        "p2_gordon_g": 6.0,
        "compare_tickers": ["VCB", "TCB", "MBB"],
        "drilldown_ticker": "MBB",
        "p4_timeframe": "W",
        "p4_window": "1Y",
        "p4_focus_ticker": "TCB",
        "_p4_q42_sig": (),
        "p5_active_model": "macro_lag",
        "_p5_q50_sig": (),
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def main() -> None:
    st.set_page_config(
        page_title="VN Banking BI · Phân tích Ngân hàng Việt Nam",
        page_icon="🏦",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    init_session_state()
    inject_global_css()
    render_top_nav()

    page_map = {
        "P0": render_p0_news_hub,
        "P1": render_p1,
        "P2": render_p2,
        "P3": render_p3,
        "P4": render_p4,
        "P5": render_p5,
        "P6": render_p6,
    }
    page_fn = page_map.get(st.session_state.get("active_page", "P0"), render_p0_news_hub)
    page_fn()


if __name__ == "__main__":
    main()
