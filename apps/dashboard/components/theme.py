"""Institutional Banking Editorial Light Design System — Typography, Tokens, CSS & Plotly helpers."""

from __future__ import annotations

import html
import inspect
from typing import Any, Optional

import plotly.graph_objects as go
import streamlit as st

BG_CANVAS = "#F1F5F9"
BG_CARD = "#FFFFFF"
BG_SUBTLE = "#F8FAFC"
BORDER_SUBTLE = "#E2E8F0"
BORDER_STRONG = "#CBD5E1"
TEXT_PRIMARY = "#0F172A"
TEXT_SECONDARY = "#334155"
TEXT_MUTED = "#475569"

COLOR_UP = "#15803D"
COLOR_DOWN = "#B91C1C"
COLOR_WARN = "#B45309"

# 1 deliberate signature accent per page (never rainbow soup)
DOMAIN_COLORS = {
    "P1": "#0C4A6E",   # Deep Editorial Ocean (Tin tức)
    "P2": "#1E3A5F",   # Sovereign Banking Navy (Toàn cảnh & Mạng lưới)
    "P3": "#0F766E",   # Institutional Emerald Teal (Sàng lọc & So sánh)
    "P4": "#1D4ED8",   # Royal Cobalt (Chi tiết Ngân hàng)
    "P5": "#6D28D9",   # Analytical Royal Indigo (Phòng thí nghiệm)
}

DOMAIN_SOFT_TINTS = {
    "P1": "#F0F9FF",
    "P2": "#EFF6FF",
    "P3": "#F0FDFA",
    "P4": "#EFF6FF",
    "P5": "#F5F3FF",
}

P3_PALETTE = ["#1E3A5F", "#D97706", "#0F766E", "#BE185D"]


def inject_global_css(active_page: str = "P1") -> None:
    """Inject refined Institutional Banking Light CSS with Vietnamese-native typography & WCAG AA contrast."""
    accent = DOMAIN_COLORS.get(active_page, DOMAIN_COLORS["P1"])
    accent_soft = DOMAIN_SOFT_TINTS.get(active_page, "#F0F9FF")

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');

        :root {{
            --page-accent: {accent};
            --page-accent-soft: {accent_soft};
            --ink-primary: {TEXT_PRIMARY};
            --ink-secondary: {TEXT_SECONDARY};
            --ink-muted: {TEXT_MUTED};
            --bg-canvas: {BG_CANVAS};
            --bg-card: {BG_CARD};
            --border-subtle: {BORDER_SUBTLE};
        }}

        .stApp {{
            background-color: {BG_CANVAS};
            color: {TEXT_PRIMARY};
            font-family: 'Be Vietnam Pro', 'Segoe UI', system-ui, -apple-system, sans-serif;
            font-size: 14px;
            line-height: 1.5;
            overflow-x: hidden;
        }}

        /* Comfortable desktop breathing room without clipping */
        .block-container {{
            padding-top: 2.4rem !important;
            padding-bottom: 1.8rem !important;
            padding-left: 1.5rem !important;
            padding-right: 1.5rem !important;
            max-width: 100% !important;
        }}

        header[data-testid="stHeader"] {{
            height: 2.2rem !important;
            background: rgba(241, 245, 249, 0.88) !important;
            backdrop-filter: blur(6px);
        }}

        [data-testid="stSidebar"] {{
            background-color: {BG_CARD};
        }}

        /* Tabular numerals for crisp vertical alignment of financial figures */
        .vn-kpi-val, .vn-macro-val, [data-testid="stMetricValue"], table td {{
            font-variant-numeric: tabular-nums;
        }}

        /* Clear light-mode legibility for labels, captions & alerts */
        .stApp label, .stApp [data-testid="stWidgetLabel"] p {{
            color: {TEXT_PRIMARY} !important;
            font-weight: 600 !important;
            font-size: 0.84rem !important;
        }}
        .stApp [data-testid="stCaptionContainer"] p,
        .stApp [data-testid="stCaptionContainer"] {{
            color: {TEXT_SECONDARY} !important;
            font-size: 0.81rem !important;
            line-height: 1.48 !important;
        }}
        [data-testid="stAlert"] p, [data-testid="stAlert"] div {{
            color: {TEXT_PRIMARY} !important;
            font-size: 0.88rem !important;
            line-height: 1.5 !important;
        }}

        /* Institutional Button Hierarchy (clean 8px radius, comfortable touch target, zero awkward wrap) */
        .stApp button[kind="primary"] {{
            background-color: var(--page-accent) !important;
            color: #FFFFFF !important;
            border: 1px solid var(--page-accent) !important;
            border-radius: 8px !important;
            font-size: 0.84rem !important;
            font-weight: 600 !important;
            min-height: 37px !important;
            padding: 0.35rem 0.75rem !important;
            white-space: nowrap !important;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.12) !important;
            transition: filter 0.14s ease, box-shadow 0.14s ease !important;
        }}
        .stApp button[kind="primary"]:hover {{
            filter: brightness(1.08);
            box-shadow: 0 3px 8px rgba(15, 23, 42, 0.16) !important;
        }}

        .stApp button[kind="secondary"] {{
            background-color: #FFFFFF !important;
            color: {TEXT_PRIMARY} !important;
            border: 1px solid {BORDER_STRONG} !important;
            border-radius: 8px !important;
            font-size: 0.83rem !important;
            font-weight: 600 !important;
            min-height: 37px !important;
            padding: 0.35rem 0.65rem !important;
            white-space: nowrap !important;
            transition: border-color 0.14s ease, background-color 0.14s ease !important;
        }}
        .stApp button[kind="secondary"]:hover {{
            border-color: var(--page-accent) !important;
            background-color: var(--page-accent-soft) !important;
            color: var(--page-accent) !important;
        }}
        .stApp button:focus-visible {{
            outline: 2px solid var(--page-accent) !important;
            outline-offset: 2px !important;
        }}

        /* Popover trigger buttons (ⓘ Giải thích & ⚙️) — never crush or clip */
        [data-testid="stPopover"] > button {{
            background-color: {BG_SUBTLE} !important;
            color: {TEXT_SECONDARY} !important;
            border: 1px solid {BORDER_STRONG} !important;
            border-radius: 8px !important;
            white-space: nowrap !important;
            padding: 0.28rem 0.55rem !important;
            min-height: 34px !important;
            font-size: 0.80rem !important;
            font-weight: 600 !important;
        }}
        [data-testid="stPopover"] > button:hover {{
            border-color: var(--page-accent) !important;
            background-color: var(--page-accent-soft) !important;
            color: var(--page-accent) !important;
        }}
        /* Align card header popover triggers cleanly to the right without stretching */
        [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child [data-testid="stPopover"] {{
            display: flex;
            justify-content: flex-end;
        }}

        /* Refined Streamlit Tabs matching active page accent (replacing default red bar) */
        div[data-baseweb="tab-list"] {{
            gap: 6px !important;
            border-bottom: 2px solid {BORDER_SUBTLE} !important;
            margin-bottom: 10px !important;
        }}
        button[data-baseweb="tab"] {{
            font-family: 'Be Vietnam Pro', 'Segoe UI', sans-serif !important;
            font-size: 0.88rem !important;
            font-weight: 600 !important;
            color: {TEXT_MUTED} !important;
            padding: 8px 16px !important;
            border-radius: 8px 8px 0 0 !important;
            background: transparent !important;
        }}
        button[data-baseweb="tab"]:hover {{
            color: {TEXT_PRIMARY} !important;
            background-color: rgba(15, 23, 42, 0.04) !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            color: var(--page-accent) !important;
            background-color: {BG_CARD} !important;
            font-weight: 700 !important;
        }}
        div[data-baseweb="tab-highlight"] {{
            background-color: var(--page-accent) !important;
            height: 3px !important;
        }}

        /* Elevated white analytical cards with crisp padding */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE} !important;
            border-radius: 12px !important;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04), 0 4px 12px rgba(15, 23, 42, 0.03);
            padding: 4px 6px;
        }}

        /* Crisp st.metric cards — equal baseline height across rows */
        [data-testid="stMetric"] {{
            background-color: {BG_SUBTLE};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 10px;
            padding: 10px 14px;
            min-height: 104px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }}
        [data-testid="stMetricDelta"] {{
            font-size: 0.78rem !important;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}
        /* Keep Plotly modebar unobtrusive so it never competes with chart legends */
        .js-plotly-plot .plotly .modebar {{
            opacity: 0.28;
            transition: opacity 0.15s ease;
        }}
        .js-plotly-plot .plotly .modebar:hover {{
            opacity: 1;
        }}
        [data-testid="stMetricLabel"] p {{
            font-size: 0.80rem !important;
            color: {TEXT_MUTED} !important;
            font-weight: 600 !important;
        }}
        [data-testid="stMetricValue"] {{
            font-size: 1.38rem !important;
            font-weight: 800 !important;
            color: {TEXT_PRIMARY} !important;
        }}

        /* Clean Header Banner */
        .vn-header-banner {{
            border-radius: 12px;
            padding: 12px 18px;
            color: #FFFFFF;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            flex-wrap: wrap;
            margin-bottom: 8px;
            box-shadow: 0 3px 10px rgba(15, 23, 42, 0.14);
        }}
        .vn-header-title {{
            font-size: 1.15rem;
            font-weight: 800;
            letter-spacing: -0.015em;
            margin: 0;
            line-height: 1.25;
            color: #FFFFFF;
        }}
        .vn-header-sub {{
            font-size: 0.82rem;
            color: rgba(255, 255, 255, 0.88);
            margin: 3px 0 0 0;
        }}
        .vn-header-status {{
            font-size: 0.78rem;
            font-weight: 600;
            background: rgba(255, 255, 255, 0.15);
            padding: 5px 12px;
            border-radius: 8px;
            border: 1px solid rgba(255, 255, 255, 0.28);
            white-space: nowrap;
            color: #FFFFFF;
        }}

        /* Per-page tinted intro strip */
        .vn-page-intro {{
            background: var(--page-accent-soft);
            border: 1px solid {BORDER_SUBTLE};
            border-left: 4px solid var(--page-accent);
            border-radius: 9px;
            padding: 8px 14px;
            font-size: 0.86rem;
            color: {TEXT_SECONDARY};
            line-height: 1.42;
            font-weight: 500;
        }}

        /* Experiment Idea Editorial Box (Page 5 — visually distinct from Verdict banners) */
        .vn-idea-box {{
            background: #FFFFFF;
            border: 1px solid {BORDER_SUBTLE};
            border-left: 4px solid var(--page-accent);
            border-radius: 10px;
            padding: 12px 16px;
            margin-bottom: 10px;
            font-size: 0.88rem;
            color: {TEXT_SECONDARY};
            line-height: 1.55;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }}
        .vn-idea-box b {{
            color: {TEXT_PRIMARY};
        }}

        /* Semantic Summary Callout Cards (Strengths / Risks on Page 4) */
        .vn-callout-good {{
            background: #F0FDF4;
            border: 1px solid #BBF7D0;
            border-left: 4px solid #15803D;
            border-radius: 10px;
            padding: 12px 15px;
            font-size: 0.86rem;
            color: {TEXT_PRIMARY};
            line-height: 1.55;
            height: 100%;
        }}
        .vn-callout-warn {{
            background: #FFFBEB;
            border: 1px solid #FDE68A;
            border-left: 4px solid #D97706;
            border-radius: 10px;
            padding: 12px 15px;
            font-size: 0.86rem;
            color: {TEXT_PRIMARY};
            line-height: 1.55;
            height: 100%;
        }}

        /* Compact KPI card (≥12.5px labels, bold tabular numbers) */
        .vn-kpi-card {{
            background: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE};
            border-top: 3px solid var(--kpi-accent, #1E3A5F);
            border-radius: 10px;
            padding: 12px 14px;
            min-height: 102px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }}
        .vn-kpi-label {{
            font-size: 0.80rem;
            font-weight: 600;
            color: {TEXT_SECONDARY};
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 6px;
        }}
        .vn-kpi-val {{
            font-size: 1.42rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: {TEXT_PRIMARY};
            line-height: 1.18;
            margin: 4px 0;
        }}
        .vn-kpi-delta {{
            font-size: 0.80rem;
            font-weight: 600;
            line-height: 1.25;
        }}
        .vn-alert-badge {{
            display: inline-block;
            background: #FEE2E2;
            color: #B91C1C;
            border: 1px solid #FCA5A5;
            border-radius: 6px;
            font-size: 0.74rem;
            font-weight: 700;
            padding: 1px 6px;
            white-space: nowrap;
        }}

        /* Card typography hierarchy */
        .vn-card-q {{
            font-size: 0.98rem;
            font-weight: 700;
            color: {TEXT_PRIMARY};
            margin: 0;
            line-height: 1.32;
            letter-spacing: -0.01em;
        }}
        .vn-card-sub {{
            font-size: 0.82rem;
            color: {TEXT_MUTED};
            margin: 3px 0 8px 0;
            line-height: 1.4;
        }}
        .vn-card-foot {{
            font-size: 0.78rem;
            color: {TEXT_MUTED};
            margin-top: 4px;
        }}

        /* Morning Macro Strip (Page 1 — clean sentence case, ≥12.5px) */
        .vn-macro-bar {{
            background: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 11px;
            padding: 10px 16px;
            margin: 4px 0 12px 0;
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 12px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }}
        .vn-macro-pill {{
            border-right: 1px solid {BORDER_SUBTLE};
            padding-right: 10px;
            font-size: 0.82rem;
            line-height: 1.38;
        }}
        .vn-macro-pill:last-child {{
            border-right: none;
            padding-right: 0;
        }}
        .vn-macro-lbl {{
            font-size: 0.78rem;
            font-weight: 600;
            color: {TEXT_MUTED};
            margin-bottom: 2px;
        }}
        .vn-macro-val {{
            font-size: 0.94rem;
            color: {TEXT_PRIMARY};
            font-weight: 700;
        }}

        /* Editorial News Cards (Page 1 — equal heights & crisp typography) */
        .vn-news-hero {{
            background: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.06);
            margin-bottom: 12px;
        }}
        .vn-news-card {{
            background: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 11px;
            overflow: hidden;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
            margin-bottom: 14px;
            display: flex;
            flex-direction: column;
            min-height: 312px;
            transition: box-shadow 0.16s ease, border-color 0.16s ease;
        }}
        .vn-news-card:hover {{
            box-shadow: 0 6px 16px rgba(15, 23, 42, 0.09);
            border-color: {BORDER_STRONG};
        }}
        .vn-news-img-wrap {{
            position: relative;
            width: 100%;
            overflow: hidden;
            background: #E2E8F0;
            flex-shrink: 0;
        }}
        .vn-news-img-wrap img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }}
        .vn-src-badge {{
            position: absolute;
            top: 9px;
            left: 9px;
            color: #FFFFFF;
            font-size: 0.76rem;
            font-weight: 700;
            padding: 3px 9px;
            border-radius: 6px;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.30);
            z-index: 2;
        }}
        .vn-news-body {{
            padding: 13px 15px;
            display: flex;
            flex-direction: column;
            flex: 1;
            justify-content: space-between;
        }}
        .vn-news-tags {{
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            margin-bottom: 7px;
            align-items: center;
        }}
        .vn-news-tag {{
            display: inline-block;
            background: #EFF6FF;
            color: #1E3A5F;
            border: 1px solid #BFDBFE;
            border-radius: 6px;
            font-size: 0.76rem;
            font-weight: 700;
            padding: 2px 7px;
        }}
        .vn-news-topic-tag {{
            display: inline-block;
            background: #F0FDFA;
            color: #0F766E;
            border: 1px solid #99F6E4;
            border-radius: 6px;
            font-size: 0.76rem;
            font-weight: 600;
            padding: 2px 8px;
        }}
        .vn-news-title {{
            font-size: 0.96rem;
            font-weight: 700;
            line-height: 1.38;
            margin: 0 0 6px 0;
        }}
        .vn-news-hero-title {{
            font-size: 1.22rem;
            font-weight: 800;
            line-height: 1.34;
            margin: 0 0 8px 0;
            letter-spacing: -0.01em;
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
            font-size: 0.84rem;
            color: {TEXT_SECONDARY};
            line-height: 1.48;
            margin: 0 0 10px 0;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }}
        .vn-news-meta {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.78rem;
            color: {TEXT_MUTED};
            border-top: 1px solid #F1F5F9;
            padding-top: 8px;
            margin-top: auto;
        }}
        .vn-news-meta a {{
            color: #0C4A6E !important;
            font-weight: 700;
            text-decoration: none !important;
        }}
        .vn-news-meta a:hover {{
            text-decoration: underline !important;
        }}
        .vn-news-mini-card {{
            background: {BG_CARD};
            border: 1px solid {BORDER_SUBTLE};
            border-radius: 10px;
            padding: 10px;
            display: flex;
            gap: 11px;
            align-items: stretch;
            margin-bottom: 9px;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }}
        .vn-news-mini-thumb {{
            position: relative;
            width: 122px;
            min-width: 122px;
            height: 84px;
            border-radius: 8px;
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
            font-size: 0.74rem;
            font-weight: 700;
            padding: 1px 6px;
            border-radius: 5px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.30);
        }}

        /* Popover explanation modal readability */
        [data-testid="stPopoverBody"] {{
            width: min(560px, 92vw) !important;
            max-width: 92vw !important;
            max-height: 76vh !important;
            overflow-y: auto !important;
            border-radius: 12px !important;
        }}
        [data-testid="stPopoverBody"] [data-testid="stMarkdownContainer"] {{
            font-size: 0.90rem;
            line-height: 1.58;
            color: {TEXT_PRIMARY};
        }}

        /* Responsive fallback for narrower laptops */
        @media (max-width: 1100px) {{
            .vn-macro-bar {{
                grid-template-columns: repeat(3, 1fr);
            }}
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
    accent_color: str = "#1E3A5F",
) -> None:
    """Render a semantic KPI card with legible typography & optional risk-polarity color inversion."""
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


def compute_smart_scatter_positions(
    xs: list,
    ys: list,
    priority_indices: Optional[list] = None,
) -> list[str]:
    """
    Greedy collision-avoiding 8-direction Plotly textposition placer for dense 27-bank scatter charts.
    Computes globally across all points so labels from different traces never collide.
    """
    import math

    n = len(xs)
    if n == 0:
        return []

    fx = [float(v) if (v is not None and not (isinstance(v, float) and math.isnan(v))) else 0.0 for v in xs]
    fy = [float(v) if (v is not None and not (isinstance(v, float) and math.isnan(v))) else 0.0 for v in ys]
    x_min, x_max = min(fx), max(fx)
    y_min, y_max = min(fy), max(fy)
    x_span = max(x_max - x_min, 1e-9)
    y_span = max(y_max - y_min, 1e-9)

    nx = [(v - x_min) / x_span for v in fx]
    ny = [(v - y_min) / y_span for v in fy]

    candidates = [
        ("top center", 0.0, 0.056),
        ("bottom center", 0.0, -0.056),
        ("middle right", 0.072, 0.0),
        ("middle left", -0.072, 0.0),
        ("top right", 0.062, 0.048),
        ("top left", -0.062, 0.048),
        ("bottom right", 0.062, -0.048),
        ("bottom left", -0.062, -0.048),
    ]

    prio_set = set(priority_indices or [])
    order = [i for i in range(n) if i in prio_set] + [i for i in range(n) if i not in prio_set]
    placed_boxes: list[tuple[float, float]] = []
    out = ["top center"] * n

    for idx in order:
        px, py = nx[idx], ny[idx]
        best_pos = "top center"
        best_cost = float("inf")
        for c_idx, (pos_name, dx, dy) in enumerate(candidates):
            lx, ly = px + dx, py + dy
            cost = c_idx * 0.04  # gentle preference for cardinal positions
            # Border penalty
            if lx < 0.03 or lx > 0.97:
                cost += 2.2
            if ly < 0.03 or ly > 0.97:
                cost += 2.2
            # Overlap penalty against already-placed label boxes
            for bx, by in placed_boxes:
                ddx = abs(lx - bx) / 0.095
                ddy = abs(ly - by) / 0.055
                d2 = ddx * ddx + ddy * ddy
                if d2 < 1.0:
                    cost += 12.0 * (1.0 - d2) + 4.0
                elif d2 < 2.2:
                    cost += 1.5 / max(d2, 0.2)
            # Penalty for sitting directly on top of another point dot
            for j in range(n):
                if j == idx:
                    continue
                ddx = abs(lx - nx[j]) / 0.055
                ddy = abs(ly - ny[j]) / 0.045
                d2 = ddx * ddx + ddy * ddy
                if d2 < 1.0:
                    cost += 6.0 * (1.0 - d2)
            if cost < best_cost:
                best_cost = cost
                best_pos = pos_name
                best_xy = (lx, ly)
        out[idx] = best_pos
        placed_boxes.append(best_xy)

    return out


def apply_plotly_layout(
    fig: go.Figure,
    height: int = 310,
    margin: Optional[dict] = None,
    show_legend: bool = True,
) -> go.Figure:
    """Standardize readable Institutional Banking Plotly styling (≥11px ticks, top-left legend clear of modebar)."""
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor=BG_CARD,
        plot_bgcolor=BG_CARD,
        height=height,
        margin=margin or dict(l=48, r=18, t=42, b=38),
        font=dict(family="Be Vietnam Pro, Segoe UI, sans-serif", size=12, color=TEXT_PRIMARY),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            font=dict(size=11, color=TEXT_PRIMARY),
            bgcolor="rgba(255,255,255,0.88)",
        ),
        hoverlabel=dict(bgcolor="#0F172A", font_color="#FFFFFF", font_size=12),
    )
    fig.update_xaxes(gridcolor="#E2E8F0", zerolinecolor="#CBD5E1", tickfont=dict(size=11, color=TEXT_SECONDARY))
    fig.update_yaxes(gridcolor="#E2E8F0", zerolinecolor="#CBD5E1", tickfont=dict(size=11, color=TEXT_SECONDARY))
    return fig


_METRIC_HAS_DELTA_ARROW = "delta_arrow" in inspect.signature(st.metric).parameters


def render_static_metric(
    target: Any,
    label: str,
    value: Any,
    sub_text: Optional[str] = None,
    help: Optional[str] = None,
) -> None:
    """Render a st.metric card for static metadata/context without misleading green ↑ arrows."""
    kwargs: dict[str, Any] = {
        "label": label,
        "value": value,
        "delta": sub_text,
        "delta_color": "off",
        "help": help,
    }
    if _METRIC_HAS_DELTA_ARROW and sub_text is not None:
        kwargs["delta_arrow"] = "off"
    target.metric(**kwargs)
