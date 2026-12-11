"""Horizontal 6-cell Market Pulse Strip for P1 (and compact mode for P4)."""

from __future__ import annotations

import html
from typing import Any, Dict

import streamlit as st

from apps.dashboard.components.theme import COLOR_DOWN, COLOR_UP, TEXT_PRIMARY, TEXT_SECONDARY


def _fmt_chg(val: float) -> str:
    color = COLOR_UP if val > 0 else (COLOR_DOWN if val < 0 else TEXT_SECONDARY)
    arrow = "▲" if val > 0 else ("▼" if val < 0 else "•")
    return f'<span style="color:{color};font-weight:700;">{arrow} {val:+.2f}%</span>'


def render_market_pulse_strip(pulse: Dict[str, Any], quarter: str = "2026Q3") -> None:
    """Render single-row 6-cell horizontal Market Pulse Strip."""
    if not pulse:
        return

    vni = pulse["vnindex"]
    vni_chg = _fmt_chg(pulse["vnindex_chg_pct"])
    vnfin = pulse.get("vnfin")
    vnfin_str = f"VNFIN <b>{vnfin:,.1f}</b> ({_fmt_chg(pulse['vnfin_chg_pct'])})" if vnfin else "VNFIN —"

    rep_parts = []
    for rep in pulse.get("representatives", []):
        c = COLOR_UP if rep["ret_1d_pct"] > 0 else (COLOR_DOWN if rep["ret_1d_pct"] < 0 else TEXT_SECONDARY)
        rep_parts.append(
            f"<b>{html.escape(rep['ticker'])}</b> {rep['close_price']:,.0f} "
            f"<span style='color:{c};font-weight:700;'>{rep['ret_1d_pct']:+.1f}%</span>"
        )
    reps_html = " · ".join(rep_parts) if rep_parts else "—"

    b = pulse["breadth"]
    breadth_html = (
        f"<span style='color:{COLOR_UP};font-weight:700;'>{b['up']} Tăng</span> · "
        f"<span style='color:{TEXT_SECONDARY};font-weight:600;'>{b['flat']} TC</span> · "
        f"<span style='color:{COLOR_DOWN};font-weight:700;'>{b['down']} Giảm</span>"
    )

    ts = pulse.get("top_surge")
    is_prov = bool(pulse.get("is_provisional"))
    if ts:
        half_tag = " <span style='font-size:0.75em;color:#64748B;'>(nửa phiên)</span>" if is_prov else ""
        surge_html = (
            f"<b>{html.escape(ts['ticker'])}</b> "
            f"<span style='color:#0F3D5E;font-weight:700;'>×{ts['ratio']:.2f}</span> TB20D{half_tag} "
            f"({ts['ret_1d_pct']:+.1f}%)"
        )
    else:
        surge_html = "—"

    session_lbl = html.escape(str(pulse.get("session_label") or "Chốt ATC"))
    session_dot = "🟡" if is_prov else "🟢"
    upd_hm = str(pulse.get("updated_at_str") or "").strip()
    upd_tag = f" ({html.escape(upd_hm)})" if (is_prov and upd_hm) else ""

    st.markdown(
        f"""
        <div class="vn-pulse-strip">
            <div class="vn-pulse-cell">
                <div class="vn-pulse-head">Chỉ số Thị trường</div>
                <div style="color:{TEXT_PRIMARY};">VN-Index <b>{vni:,.2f}</b> ({vni_chg})<br/>{vnfin_str}</div>
            </div>
            <div class="vn-pulse-cell">
                <div class="vn-pulse-head">Đại diện 3 Nhóm Ngân hàng</div>
                <div style="color:{TEXT_PRIMARY};">{reps_html}</div>
            </div>
            <div class="vn-pulse-cell">
                <div class="vn-pulse-head">Độ rộng 27 Ngân hàng</div>
                <div>{breadth_html}</div>
            </div>
            <div class="vn-pulse-cell">
                <div class="vn-pulse-head">Hút dòng tiền Phiên T</div>
                <div>{surge_html}</div>
            </div>
            <div class="vn-pulse-cell">
                <div class="vn-pulse-head">Mỏ neo Vĩ mô</div>
                <div>SBV Refi <b>{pulse['sbv_rate']:.2f}%</b><br/>USD/VND <b>{pulse['usdvnd']:,.0f} đ</b></div>
            </div>
            <div class="vn-pulse-cell">
                <div class="vn-pulse-head">Dấu thời gian Đồng bộ</div>
                <div>Phiên: <b>{html.escape(pulse['latest_date_str'])}</b> · {session_dot} <b>{session_lbl}</b>{upd_tag}<br/>BCTC: <b>{html.escape(quarter)}</b></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
