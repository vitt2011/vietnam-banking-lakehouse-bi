"""Dynamic JSON loader for P5 Quantitative Proof caches (zero hardcoded fallbacks)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import streamlit as st

try:
    from stock_analysis.common.paths import QUANT_CACHE_DIR
except Exception:
    QUANT_CACHE_DIR = Path(__file__).resolve().parents[3] / "runtime" / "quant_cache"


@st.cache_data(ttl=3600, show_spinner=False)
def _load_cache_file(filename: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    path = QUANT_CACHE_DIR / filename
    if not path.exists():
        return None, f"Chưa có tệp kiểm định `{filename}`. Chạy `python -m stock_analysis.quant_service.run_quant_suite`."
    try:
        payload = json.loads(
            path.read_text(encoding="utf-8"),
            parse_constant=lambda x: (_ for _ in ()).throw(ValueError(f"Invalid JSON value {x}")),
        )
        return payload, None
    except Exception as exc:
        return None, f"Lỗi đọc cache `{filename}`: {exc}"


def load_quant_funnel() -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    return _load_cache_file("quant_funnel_summary.json")


def load_macro_lag() -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    return _load_cache_file("macro_lag_study.json")


def load_oos_backtest() -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    return _load_cache_file("oos_portfolio_backtest.json")


def load_comovement() -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    return _load_cache_file("comovement_latest.json")


def load_event_study() -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    return _load_cache_file("event_study_latest.json")


def load_valuation_residual() -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    return _load_cache_file("valuation_residual_latest.json")
