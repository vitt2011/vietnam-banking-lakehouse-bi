"""Enterprise Light Design System tokens, CSS injection, KPI cards, and Plotly layout helper."""

from __future__ import annotations

import html
from typing import Optional

import plotly.graph_objects as go
import streamlit as st

BG_CANVAS = "#F4F5F7"
BG_CARD = "#FFFFFF"
BORDER_SUBTLE = "#E2E8F0"
TEXT_PRIMARY = "#0F172A"
TEXT_SECONDARY = "#475569"
TEXT_MUTED = "#64748B"

COLOR_UP = "#15803D"
COLOR_DOWN = "#DC2626"
COLOR_WARN = "#D97706"

DOMAIN_COLORS = {
    "P0": "#0C4A6E",   # Editorial Deep Ocean
    "P1": "#0F3D5E",   # Deep Navy
    "P2": "#0D6E5D",   # Emerald Teal
    "P3": "#2C3E94",   # Royal Indigo
    "P4": "#B45309",   # Burnt Amber
    "P5": "#5B21B6",   # Deep Plum
    "P6": "#1E293B",   # Drill-Through Slate
    "P6_C1": "#0F766E",
    "P6_C2": "#C2410C",
    "P6_C3": "#6D28D9",
}

P3_PALETTE = ["#2C3E94", "#D97706", "#0D9488", "#BE185D"]


def inject_global_css() -> None:
    """Inject clean Enterprise Light CSS for crisp 1-viewport density and card elevation."""
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {BG_CANVAS};
            color: {TEXT_PRIMARY};
            font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
        }}
        .block-container {{
            padding-top: 2.35rem !important;
            padding-bottom: 1.0rem !important;
            padding-left: 1.25rem !important;
            padding-right: 1.25rem !important;
            max-width: 100% !important;
        }}
        header[data-testid="stHeader"] {{
            height: 2.2rem !important;
            background: rgba(244, 245, 247, 0.85) !important;
        }}
        [data-testid="stSidebar"] {{
            background-color: {BG_CARD};
        }}
        /* Force readable light-mode labels & alerts regardless of OS preference */
        .stApp label, .stApp [data-testid="stWidgetLabel"] p {{
            color: {TEXT_PRIMARY} !important;
            font-weight: 600 !important;
        }}
        [data-testid="stAlert"] p, [data-testid="stAlert"] div {{
            color: {TEXT_PRIMARY} !important;
        }}
        button[kind="secondary"] {{
            background-color: #FFFFFF !important;
            color: {TEXT_PRIMARY} !important;
            border: 1px solid #CBD5E1 !important;
        }}
        button[kind="secondary"]:hover {{
            border-color: #0F3D5E !important;
            background-color: #F8FAFC !important;
        }}
        [data-testid="stPopover"] > button {{
            background-color: #F8FAFC !important;
            color: {TEXT_PRIMARY} !important;
            border: 1px solid #CBD5E1 !important;
            white-space: nowrap !important;
            padding: 0.2rem 0.42rem !important;
            font-size: 0.73rem !important;
        }}
        /* Elevated white cards for st.container(border=True) */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE} !important;
            border-radius: 10px !important;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
        }}
        /* Compact Top Header Banner */
        .vn-header-banner {{
            border-radius: 10px;
            padding: 10px 16px;
            color: #FFFFFF;
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 6px;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.12);
        }}
        .vn-header-title {{
            font-size: 1.08rem;
            font-weight: 700;
            letter-spacing: -0.01em;
            margin: 0;
            line-height: 1.25;
            color: #FFFFFF;
        }}
        .vn-header-sub {{
            font-size: 0.78rem;
            color: rgba(255, 255, 255, 0.86);
            margin: 2px 0 0 0;
        }}
        /* Compact KPI card */
        .vn-kpi-card {{
            background: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE};
            border-top: 3px solid var(--kpi-accent, #0F3D5E);
            border-radius: 9px;
            padding: 9px 11px;
            min-height: 92px;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.05);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }}
        .vn-kpi-label {{
            font-size: 0.72rem;
            font-weight: 600;
            color: {TEXT_SECONDARY};
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 4px;
            white-space: nowrap;
        }}
        .vn-kpi-val {{
            font-size: 1.28rem;
            font-weight: 700;
            color: {TEXT_PRIMARY};
            line-height: 1.15;
            margin: 3px 0;
        }}
        .vn-kpi-delta {{
            font-size: 0.73rem;
            font-weight: 600;
            line-height: 1.2;
        }}
        .vn-alert-badge {{
            display: inline-block;
            background: #FEE2E2;
            color: #B91C1C;
            border: 1px solid #FCA5A5;
            border-radius: 999px;
            font-size: 0.60rem;
            font-weight: 700;
            padding: 1px 5px;
            white-space: nowrap;
        }}
        /* Market Pulse Strip */
        .vn-pulse-strip {{
            background: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 9px;
            padding: 7px 12px;
            margin: 4px 0 8px 0;
            display: grid;
            grid-template-columns: 1.25fr 1.35fr 1fr 0.9fr 0.9fr 0.85fr;
            gap: 10px;
            align-items: center;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }}
        .vn-pulse-cell {{
            border-right: 1px solid {BORDER_SUBTLE};
            padding-right: 8px;
            font-size: 0.76rem;
            line-height: 1.3;
        }}
        .vn-pulse-cell:last-child {{
            border-right: none;
            padding-right: 0;
        }}
        .vn-pulse-head {{
            font-size: 0.66rem;
            font-weight: 700;
            text-transform: uppercase;
            color: {TEXT_MUTED};
            letter-spacing: 0.03em;
            margin-bottom: 2px;
        }}
        .vn-card-q {{
            font-size: 0.93rem;
            font-weight: 700;
            color: {TEXT_PRIMARY};
            margin: 0;
            line-height: 1.28;
        }}
        .vn-card-sub {{
            font-size: 0.76rem;
            color: {TEXT_SECONDARY};
            margin: 2px 0 6px 0;
            line-height: 1.3;
        }}
        .vn-card-foot {{
            font-size: 0.71rem;
            color: {TEXT_MUTED};
            margin-top: 2px;
        }}
        /* Pill nav compact styling (strictly 1-row, no awkward text wrap) */
        div[data-testid="stHorizontalBlock"] button[kind="secondary"],
        div[data-testid="stHorizontalBlock"] button[kind="primary"] {{
            border-radius: 999px !important;
            font-size: 0.76rem !important;
            padding: 0.24rem 0.42rem !important;
            min-height: 32px !important;
            white-space: nowrap !important;
        }}
        /* Newspaper News Hub Editorial Styling */
        .vn-macro-bar {{
            background: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 9px;
            padding: 8px 14px;
            margin: 4px 0 10px 0;
            display: grid;
            grid-template-columns: repeat(6, 1fr);
            gap: 10px;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }}
        .vn-macro-pill {{
            border-right: 1px solid {BORDER_SUBTLE};
            padding-right: 8px;
            font-size: 0.77rem;
            line-height: 1.3;
        }}
        .vn-macro-pill:last-child {{
            border-right: none;
            padding-right: 0;
        }}
        .vn-macro-lbl {{
            font-size: 0.72rem;
            font-weight: 700;
            color: {TEXT_MUTED};
            text-transform: uppercase;
            letter-spacing: 0.02em;
        }}
        .vn-news-hero {{
            background: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.06);
            margin-bottom: 10px;
        }}
        .vn-news-card {{
            background: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
            margin-bottom: 12px;
            transition: box-shadow 0.15s ease, transform 0.15s ease;
        }}
        .vn-news-card:hover {{
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.09);
            transform: translateY(-1px);
        }}
        .vn-news-img-wrap {{
            position: relative;
            width: 100%;
            overflow: hidden;
            background: #E2E8F0;
        }}
        .vn-news-img-wrap img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }}
        .vn-src-badge {{
            position: absolute;
            top: 8px;
            left: 8px;
            color: #FFFFFF;
            font-size: 0.74rem;
            font-weight: 700;
            padding: 3px 9px;
            border-radius: 6px;
            letter-spacing: 0.01em;
            box-shadow: 0 2px 5px rgba(15, 23, 42, 0.28);
            z-index: 2;
        }}
        .vn-news-body {{
            padding: 12px 14px;
        }}
        .vn-news-tags {{
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            margin-bottom: 6px;
            align-items: center;
        }}
        .vn-news-tag {{
            display: inline-block;
            background: #F1F5F9;
            color: #0F3D5E;
            border: 1px solid #CBD5E1;
            border-radius: 5px;
            font-size: 0.74rem;
            font-weight: 700;
            padding: 1px 7px;
        }}
        .vn-news-topic-tag {{
            display: inline-block;
            background: #ECFEFF;
            color: #0E7490;
            border: 1px solid #A5F3FC;
            border-radius: 5px;
            font-size: 0.74rem;
            font-weight: 600;
            padding: 1px 7px;
        }}
        .vn-news-title {{
            font-size: 0.95rem;
            font-weight: 700;
            line-height: 1.35;
            margin: 0 0 6px 0;
        }}
        .vn-news-hero-title {{
            font-size: 1.16rem;
            font-weight: 800;
            line-height: 1.32;
            margin: 0 0 8px 0;
        }}
        .vn-news-title a, .vn-news-hero-title a {{
            color: {TEXT_PRIMARY} !important;
            text-decoration: none !important;
        }}
        .vn-news-title a:hover, .vn-news-hero-title a:hover {{
            color: #0C4A6E !important;
            text-decoration: underline !important;
        }}
        .vn-news-sapo {{
            font-size: 0.80rem;
            color: {TEXT_SECONDARY};
            line-height: 1.45;
            margin: 0 0 8px 0;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }}
        .vn-news-meta {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.75rem;
            color: {TEXT_MUTED};
            border-top: 1px solid #F1F5F9;
            padding-top: 7px;
        }}
        .vn-news-meta a {{
            color: #0C4A6E !important;
            font-weight: 600;
            text-decoration: none !important;
        }}
        .vn-news-meta a:hover {{
            text-decoration: underline !important;
        }}
        .vn-news-mini-card {{
            background: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 10px;
            padding: 9px;
            display: flex;
            gap: 10px;
            align-items: stretch;
            margin-bottom: 8px;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }}
        .vn-news-mini-thumb {{
            position: relative;
            width: 118px;
            min-width: 118px;
            height: 80px;
            border-radius: 7px;
            overflow: hidden;
            background: #E2E8F0;
        }}
        .vn-news-mini-thumb img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }}
        .vn-src-badge-sm {{
            position: absolute;
            top: 4px;
            left: 4px;
            color: #FFFFFF;
            font-size: 0.72rem;
            font-weight: 700;
            padding: 1px 6px;
            border-radius: 4px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.30);
        }}
        [data-testid="stPopoverBody"] {{
            width: min(560px, 92vw) !important;
            max-width: 92vw !important;
            max-height: 76vh !important;
            overflow-y: auto !important;
        }}
        [data-testid="stPopoverBody"] [data-testid="stMarkdownContainer"] {{
            font-size: 0.90rem;
            line-height: 1.55;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def format_pdf_note_label(
    raw_dq: object,
    effective_period: object = None,
    fiscal_year: int = 2026,
) -> str:
    """Format PDF footnote/quality status into neutral, human-readable Vietnamese labels."""
    dq_str = "" if raw_dq is None else str(raw_dq).strip()
    if dq_str.lower() in ("", "nan", "none"):
        return "Kỳ lịch sử"

    ep_str = "" if effective_period is None else str(effective_period).strip()
    if ep_str.lower() in ("", "nan", "none"):
        ep_display = f"Q3/{fiscal_year}"
    elif "-Q" in ep_str:
        parts = ep_str.split("-Q", 1)
        ep_display = f"Q{parts[1]}/{parts[0]}"
    else:
        ep_display = ep_str

    dq_upper = dq_str.upper()
    if "H1_FALLBACK" in dq_upper or "H1 FALLBACK" in dq_upper:
        return f"6T/{fiscal_year} (Soát xét)"
    if "CROSSCHECKED" in dq_upper:
        return f"✓ {ep_display} (Đối chiếu)"
    if "SCOPE" in dq_upper:
        return f"✓ {ep_display} (NH Mẹ)"
    if "VERIFIED" in dq_upper:
        return f"✓ {ep_display}"
    if "WARNING" in dq_upper:
        return "Đang rà soát"
    if "QUARANTINE" in dq_upper:
        return "Chưa có TM"
    if "LỊCH SỬ" in dq_upper or "HISTORICAL" in dq_upper:
        return "Kỳ lịch sử"
    return dq_str


def render_kpi_card(
    label: str,
    value_str: str,
    delta_str: str = "",
    delta_val: Optional[float] = None,
    invert_color: bool = False,
    neutral_delta: bool = False,
    alert_text: Optional[str] = None,
    help_text: str = "",
    accent_color: str = "#0F3D5E",
) -> None:
    """Render a semantic KPI card with optional risk-polarity color inversion & alert badge."""
    if neutral_delta or delta_val is None or abs(delta_val) < 1e-9:
        delta_color = TEXT_SECONDARY
    elif invert_color:
        delta_color = COLOR_DOWN if delta_val > 0 else COLOR_UP
    else:
        delta_color = COLOR_UP if delta_val > 0 else COLOR_DOWN

    safe_help = html.escape(help_text or label, quote=True)
    alert_html = f'<span class="vn-alert-badge">{html.escape(alert_text)}</span>' if alert_text else ""
    help_icon = f'<span title="{safe_help}" style="cursor:help;color:{TEXT_MUTED};font-weight:700;">ⓘ</span>'

    st.markdown(
        f"""
        <div class="vn-kpi-card" style="--kpi-accent:{accent_color};" title="{safe_help}">
            <div class="vn-kpi-label">
                <span>{html.escape(label)}</span>
                <span style="display:inline-flex;align-items:center;gap:5px;flex-shrink:0;">{alert_html}{help_icon}</span>
            </div>
            <div class="vn-kpi-val">{html.escape(value_str)}</div>
            <div class="vn-kpi-delta" style="color:{delta_color};">{html.escape(delta_str) if delta_str else '&nbsp;'}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def apply_plotly_layout(
    fig: go.Figure,
    height: int = 300,
    margin: Optional[dict] = None,
    show_legend: bool = True,
) -> go.Figure:
    """Standardize Enterprise Light Plotly styling."""
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor=BG_CARD,
        plot_bgcolor=BG_CARD,
        height=height,
        margin=margin or dict(l=42, r=16, t=26, b=34),
        font=dict(family="Inter, Segoe UI, sans-serif", size=11, color=TEXT_PRIMARY),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="right",
            x=1.0,
            font=dict(size=10, color=TEXT_PRIMARY),
            bgcolor="rgba(255,255,255,0.85)",
        ),
        hoverlabel=dict(bgcolor="#0F172A", font_color="#FFFFFF", font_size=11),
    )
    fig.update_xaxes(gridcolor="#E2E8F0", zerolinecolor="#CBD5E1", tickfont=dict(size=10, color=TEXT_SECONDARY))
    fig.update_yaxes(gridcolor="#E2E8F0", zerolinecolor="#CBD5E1", tickfont=dict(size=10, color=TEXT_SECONDARY))
    return fig
