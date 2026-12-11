"""Tin tức & Diễn biến Ngành Ngân hàng (Newspaper-style News Hub + Macro RSS + Exchange Disclosures)."""

from __future__ import annotations

import html
from typing import Any, Dict, List
from urllib.parse import quote

import pandas as pd
import streamlit as st

from apps.dashboard.components.theme import COLOR_DOWN, COLOR_UP, TEXT_MUTED, TEXT_SECONDARY
from apps.dashboard.services.query_service import (
    get_active_data_mode,
    get_news_macro_strip,
    load_corporate_events,
    load_dim_bank,
    load_macro_rss_news,
    load_news_articles_hub,
)

SOURCE_BADGE_COLORS: Dict[str, str] = {
    "CafeF": "#0F766E",
    "CafeF / TTT": "#0F766E",
    "VnExpress": "#9F224E",
    "VnEconomy": "#0B3D91",
    "Vietstock": "#1D4ED8",
    "ĐTCK": "#3730A3",
    "Báo Đầu tư": "#B45309",
    "Dân trí": "#15803D",
    "Tuổi Trẻ": "#B91C1C",
    "VietNamNet": "#1E40AF",
    "Người Lao Động": "#7C2D12",
    "NDH": "#4338CA",
    "HOSE": "#1E293B",
    "HNX": "#334155",
}

PAGE_SIZE = 10


def _badge_color(source_name: str) -> str:
    return SOURCE_BADGE_COLORS.get(source_name, "#334155")


def _fallback_thumb_svg(topic: str, source_name: str) -> str:
    bg = _badge_color(source_name)
    t_safe = html.escape((topic or "Tin Ngân hàng")[:34])
    s_safe = html.escape((source_name or "Nguồn chính thức")[:22])
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 640 360">'
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{bg}"/><stop offset="100%" stop-color="#0F172A"/>'
        f'</linearGradient></defs>'
        f'<rect width="640" height="360" fill="url(#g)"/>'
        f'<circle cx="560" cy="70" r="90" fill="rgba(255,255,255,0.06)"/>'
        f'<circle cx="100" cy="310" r="110" fill="rgba(255,255,255,0.05)"/>'
        f'<text x="36" y="210" fill="rgba(255,255,255,0.78)" font-family="Segoe UI,sans-serif" font-size="22" font-weight="600">{s_safe}</text>'
        f'<text x="36" y="252" fill="#FFFFFF" font-family="Segoe UI,sans-serif" font-size="30" font-weight="700">{t_safe}</text>'
        f'</svg>'
    )
    return "data:image/svg+xml;utf8," + quote(svg)


def _img_tag(image_url: str, topic: str, source_name: str, height_px: int = 158) -> str:
    fb = _fallback_thumb_svg(topic, source_name)
    src = image_url.strip() if (image_url and str(image_url).strip().startswith(("http://", "https://"))) else fb
    src_esc = html.escape(src, quote=True)
    fb_esc = html.escape(fb, quote=True)
    alt_esc = html.escape(topic or source_name or "Ảnh tin tức", quote=True)
    return (
        f'<img src="{src_esc}" alt="{alt_esc}" loading="lazy" '
        f'style="width:100%;height:{height_px}px;object-fit:cover;display:block;" '
        f'onerror="this.onerror=null;this.src=\'{fb_esc}\';"/>'
    )


def _render_macro_strip(macro_info: Dict[str, Any]) -> None:
    if not macro_info:
        return

    def _chg_html(val: Any, suffix: str = "%", invert: bool = False) -> str:
        if val is None or pd.isna(val):
            return f'<span style="color:{TEXT_MUTED};">—</span>'
        v = float(val)
        good = (v <= 0) if invert else (v >= 0)
        color = COLOR_UP if good else COLOR_DOWN
        arrow = "▲" if v > 0 else ("▼" if v < 0 else "•")
        return f'<span style="color:{color};font-weight:700;">{arrow} {v:+.2f}{suffix}</span>'

    vni_s = f"{macro_info['vnindex']:,.2f}" if macro_info.get("vnindex") else "—"
    vnf_s = f"{macro_info['vnfin']:,.1f}" if macro_info.get("vnfin") else "—"
    sbv_s = f"{macro_info['sbv']:.2f}%" if macro_info.get("sbv") is not None else "—"
    usd_s = f"{macro_info['usdvnd']:,.0f} đ" if macro_info.get("usdvnd") else "—"
    gold_s = f"{macro_info['gold']:,.1f}$" if macro_info.get("gold") else "—"
    dxy_s = f"{macro_info['dxy']:.2f}" if macro_info.get("dxy") else "—"

    parts = [
        '<div class="vn-macro-bar">',
        f'<div class="vn-macro-pill"><div class="vn-macro-lbl">VN-Index ({html.escape(macro_info.get("date_str", ""))})</div><div><b>{vni_s}</b> {_chg_html(macro_info.get("vnindex_chg"))}</div></div>',
        f'<div class="vn-macro-pill"><div class="vn-macro-lbl">Chỉ số VNFIN</div><div><b>{vnf_s}</b> {_chg_html(macro_info.get("vnfin_chg"))}</div></div>',
        f'<div class="vn-macro-pill"><div class="vn-macro-lbl">Lãi suất SBV Refi</div><div><b>{sbv_s}</b> <span style="color:{TEXT_SECONDARY};font-size:0.74rem;">Điều hành</span></div></div>',
        f'<div class="vn-macro-pill"><div class="vn-macro-lbl">Tỷ giá USD/VND</div><div><b>{usd_s}</b> {_chg_html(macro_info.get("usdvnd_chg"), invert=True)}</div></div>',
        f'<div class="vn-macro-pill"><div class="vn-macro-lbl">Giá Vàng QT (XAU)</div><div><b>{gold_s}</b> {_chg_html(macro_info.get("gold_chg"))}</div></div>',
        f'<div class="vn-macro-pill"><div class="vn-macro-lbl">Chỉ số USD DXY</div><div><b>{dxy_s}</b> {_chg_html(macro_info.get("dxy_chg"), invert=True)}</div></div>',
        "</div>",
    ]
    st.markdown("".join(parts), unsafe_allow_html=True)


def _format_date_vi(raw_dt: str) -> str:
    try:
        return pd.to_datetime(raw_dt).strftime("%d/%m/%Y")
    except Exception:
        return str(raw_dt or "")[:10]


def _render_hero_card(row: Dict[str, Any]) -> None:
    title = html.escape(str(row.get("title") or ""))
    sapo = html.escape(str(row.get("short_content") or ""))
    src = str(row.get("source_name") or "Báo chí")
    src_esc = html.escape(src)
    badge_bg = _badge_color(src)
    url = html.escape(str(row.get("source_url") or "#"), quote=True)
    topic = str(row.get("topic") or "Ngân hàng")
    topic_esc = html.escape(topic)
    tks = str(row.get("tickers_display") or "").strip()
    dt_str = html.escape(_format_date_vi(str(row.get("public_date") or "")))
    img_html = _img_tag(str(row.get("image_url") or ""), topic, src, height_px=248)

    tk_html = f'<span class="vn-news-tag">{html.escape(tks)}</span>' if tks else ""
    sapo_html = f'<div class="vn-news-sapo" style="-webkit-line-clamp:3;">{sapo}</div>' if sapo else ""
    title_html = f'<a href="{url}" target="_blank" rel="noopener noreferrer">{title}</a>' if url != "#" else title
    ext_html = (
        f'<a href="{url}" target="_blank" rel="noopener noreferrer">Đọc bài gốc tại {src_esc} ↗</a>'
        if url != "#"
        else f"<span>Nguồn: {src_esc}</span>"
    )

    card_html = "".join(
        [
            '<div class="vn-news-hero">',
            f'<div class="vn-news-img-wrap" style="height:248px;">{img_html}<span class="vn-src-badge" style="background:{badge_bg};">Nguồn: {src_esc}</span></div>',
            '<div class="vn-news-body">',
            f'<div class="vn-news-tags">{tk_html}<span class="vn-news-topic-tag">{topic_esc}</span></div>',
            f'<div class="vn-news-hero-title">{title_html}</div>',
            sapo_html,
            f'<div class="vn-news-meta"><span>📅 {dt_str}</span>{ext_html}</div>',
            "</div></div>",
        ]
    )
    st.markdown(card_html, unsafe_allow_html=True)


def _render_mini_story_card(row: Dict[str, Any]) -> None:
    title = html.escape(str(row.get("title") or ""))
    src = str(row.get("source_name") or "Báo chí")
    src_esc = html.escape(src)
    badge_bg = _badge_color(src)
    url = html.escape(str(row.get("source_url") or "#"), quote=True)
    topic = str(row.get("topic") or "Ngân hàng")
    tks = str(row.get("tickers_display") or "").strip()
    dt_str = html.escape(_format_date_vi(str(row.get("public_date") or "")))
    img_html = _img_tag(str(row.get("image_url") or ""), topic, src, height_px=80)

    tk_html = f'<span class="vn-news-tag">{html.escape(tks)}</span>' if tks else ""
    title_html = f'<a href="{url}" target="_blank" rel="noopener noreferrer">{title}</a>' if url != "#" else title

    mini_html = "".join(
        [
            '<div class="vn-news-mini-card">',
            f'<div class="vn-news-mini-thumb">{img_html}<span class="vn-src-badge-sm" style="background:{badge_bg};">{src_esc}</span></div>',
            '<div style="flex:1;min-width:0;display:flex;flex-direction:column;justify-content:space-between;">',
            f'<div class="vn-news-title" style="font-size:0.86rem;margin-bottom:4px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;">{title_html}</div>',
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;font-size:0.74rem;color:{TEXT_MUTED};"><span>{tk_html} {html.escape(topic)}</span><span>{dt_str}</span></div>',
            "</div></div>",
        ]
    )
    st.markdown(mini_html, unsafe_allow_html=True)


def _render_article_card(row: Dict[str, Any]) -> None:
    title = html.escape(str(row.get("title") or ""))
    sapo = html.escape(str(row.get("short_content") or ""))
    src = str(row.get("source_name") or "Báo chí")
    src_esc = html.escape(src)
    badge_bg = _badge_color(src)
    url = html.escape(str(row.get("source_url") or "#"), quote=True)
    topic = str(row.get("topic") or "Ngân hàng")
    topic_esc = html.escape(topic)
    tks = str(row.get("tickers_display") or "").strip()
    dt_str = html.escape(_format_date_vi(str(row.get("public_date") or "")))
    img_html = _img_tag(str(row.get("image_url") or ""), topic, src, height_px=156)

    tk_html = f'<span class="vn-news-tag">{html.escape(tks)}</span>' if tks else ""
    sapo_html = f'<div class="vn-news-sapo">{sapo}</div>' if sapo else ""
    title_html = f'<a href="{url}" target="_blank" rel="noopener noreferrer">{title}</a>' if url != "#" else title
    ext_html = (
        f'<a href="{url}" target="_blank" rel="noopener noreferrer">Đọc tại {src_esc} ↗</a>'
        if url != "#"
        else f"<span>Nguồn: {src_esc}</span>"
    )

    card_html = "".join(
        [
            '<div class="vn-news-card">',
            f'<div class="vn-news-img-wrap" style="height:156px;">{img_html}<span class="vn-src-badge" style="background:{badge_bg};">Nguồn: {src_esc}</span></div>',
            '<div class="vn-news-body">',
            f'<div class="vn-news-tags">{tk_html}<span class="vn-news-topic-tag">{topic_esc}</span></div>',
            f'<div class="vn-news-title">{title_html}</div>',
            sapo_html,
            f'<div class="vn-news-meta"><span>📅 {dt_str}</span>{ext_html}</div>',
            "</div></div>",
        ]
    )
    st.markdown(card_html, unsafe_allow_html=True)


_MACRO_TOPICS = {
    "Lãi suất & NHNN",
    "Tỷ giá & Vàng",
    "Tín dụng & BĐS",
    "Trái phiếu & Nợ xấu",
}


def _consolidate_minor_sources(df: pd.DataFrame, min_count: int = 3) -> pd.DataFrame:
    """Group rare outlets (< min_count articles in stream) under 'Nguồn khác'."""
    if df.empty or "source_name" not in df.columns:
        return df
    out = df.copy()
    vc = out["source_name"].fillna("Báo chí").astype(str).value_counts()
    minor = set(vc[vc < min_count].index)
    if minor:
        out["source_name"] = out["source_name"].fillna("Báo chí").astype(str).apply(
            lambda s: "Nguồn khác" if s in minor else s
        )
    return out


def _prepare_combined_press(rss_df: pd.DataFrame, hub_df: pd.DataFrame) -> pd.DataFrame:
    rows: List[Dict[str, Any]] = []
    if not rss_df.empty:
        bank_rss = rss_df[rss_df["topic"].astype(str) == "Ngân hàng & Cổ phiếu"]
        for _, r in bank_rss.iterrows():
            rows.append(
                {
                    "public_date": str(r.get("public_date") or "")[:10],
                    "title": str(r.get("title") or ""),
                    "short_content": str(r.get("short_content") or ""),
                    "image_url": str(r.get("image_url") or ""),
                    "source_name": str(r.get("source_name") or "Báo chí"),
                    "source_url": str(r.get("source_url") or ""),
                    "topic": str(r.get("topic") or "Ngân hàng & Cổ phiếu"),
                    "tickers_display": str(r.get("matched_tickers") or ""),
                    "origin": "rss",
                }
            )
    if not hub_df.empty:
        press_sub = hub_df[hub_df["stream_type"] == "press"]
        for _, r in press_sub.iterrows():
            rows.append(
                {
                    "public_date": str(r.get("public_date") or "")[:10],
                    "title": str(r.get("title") or ""),
                    "short_content": str(r.get("short_content") or ""),
                    "image_url": str(r.get("image_url") or ""),
                    "source_name": str(r.get("source_name") or "Báo chí"),
                    "source_url": str(r.get("source_url") or ""),
                    "topic": str(r.get("category_name") or "Thông tin Doanh nghiệp"),
                    "tickers_display": str(r.get("ticker") or ""),
                    "origin": "bank_press",
                }
            )

    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["_tkey"] = df["title"].astype(str).str.strip().str.lower()
    df["_has_img"] = df["image_url"].astype(str).str.len().gt(0).astype(int)
    df = df.sort_values(["public_date", "_has_img"], ascending=[False, False])
    df = df.drop_duplicates(subset=["_tkey"], keep="first").drop(columns=["_tkey", "_has_img"]).reset_index(drop=True)
    return _consolidate_minor_sources(df, min_count=3)


def _prepare_macro_stream(rss_df: pd.DataFrame) -> pd.DataFrame:
    if rss_df.empty:
        return pd.DataFrame()
    macro_rss = rss_df[rss_df["topic"].astype(str).isin(_MACRO_TOPICS)].copy()
    if macro_rss.empty:
        return pd.DataFrame()
    df = pd.DataFrame(
        {
            "public_date": macro_rss["public_date"].astype(str).str.slice(0, 10),
            "title": macro_rss["title"],
            "short_content": macro_rss["short_content"],
            "image_url": macro_rss["image_url"],
            "source_name": macro_rss["source_name"],
            "source_url": macro_rss["source_url"],
            "topic": macro_rss["topic"],
            "tickers_display": macro_rss["matched_tickers"],
        }
    )
    df = df.sort_values("public_date", ascending=False).reset_index(drop=True)
    return _consolidate_minor_sources(df, min_count=3)


def _apply_time_window(df: pd.DataFrame, time_win: str) -> pd.DataFrame:
    if df.empty or time_win == "Tất cả":
        return df
    days_map = {"7 ngày": 7, "30 ngày": 30, "90 ngày": 90}
    days = days_map.get(time_win, 30)
    dt_col = pd.to_datetime(df["public_date"], errors="coerce")
    ref_dt = dt_col.max()
    if pd.isna(ref_dt):
        return df
    return df[dt_col >= (ref_dt - pd.Timedelta(days=days))].copy()


def render_p0_news_hub() -> None:
    mode = get_active_data_mode()
    macro_info = get_news_macro_strip(mode)
    rss_df = load_macro_rss_news()
    hub_df = load_news_articles_hub()
    dim_df = load_dim_bank(mode)
    events_df = load_corporate_events()

    all_tickers = sorted(dim_df["ticker"].tolist()) if not dim_df.empty else []

    _render_macro_strip(macro_info)

    # Separated streams: Tab 1 (27-Bank Press + Banking RSS) vs Tab 2 (Macro/SBV/FX/Gold RSS)
    press_all = _prepare_combined_press(rss_df, hub_df)
    macro_all = _prepare_macro_stream(rss_df)

    stream_options = [
        "📰 Tin Ngân hàng (27 NH)",
        "🌐 Vĩ mô & Chính sách",
        "📑 Công bố Sàn (HOSE/HNX & PDF)",
    ]

    # Reset widget state BEFORE widget instantiation when requested
    if st.session_state.pop("_p0_reset_filters", False):
        st.session_state["p0_ticker_filter"] = []
        st.session_state["p0_topic_filter"] = "Tất cả"
        st.session_state["p0_source_filter"] = "Tất cả"
        st.session_state["p0_time_filter"] = "30 ngày"
        st.session_state["p0_keyword_input"] = ""
        st.session_state["p0_macro_topic_chip"] = "Tất cả"
    if st.session_state.get("p0_stream_ctrl") not in stream_options:
        st.session_state["p0_stream_ctrl"] = stream_options[0]

    # Stream Switcher + Filters
    with st.container(border=True):
        c_stream, c_reset = st.columns([0.84, 0.16], vertical_alignment="center")
        with c_stream:
            stream = (
                st.segmented_control(
                    "Luồng thông tin",
                    options=stream_options,
                    default=stream_options[0],
                    key="p0_stream_ctrl",
                    label_visibility="collapsed",
                )
                or stream_options[0]
            )
        with c_reset:
            if st.button("↺ Xóa lọc", use_container_width=True, key="p0_clear_filters_btn"):
                st.session_state["_p0_reset_filters"] = True
                st.rerun()

        if st.session_state.get("_p0_prev_stream") != stream:
            st.session_state["_p0_prev_stream"] = stream
            st.session_state["p0_topic_filter"] = "Tất cả"
            st.session_state["p0_source_filter"] = "Tất cả"
            st.session_state["p0_macro_topic_chip"] = "Tất cả"

        # Select active stream DataFrame BEFORE populating filter options
        if stream == stream_options[0]:
            work_df = press_all.copy()
        elif stream == stream_options[1]:
            work_df = macro_all.copy()
        else:
            work_df = (
                hub_df[hub_df["stream_type"] == "disclosure"].copy()
                if not hub_df.empty
                else pd.DataFrame()
            )
            if not work_df.empty:
                work_df["topic"] = work_df["category_name"]
                work_df["tickers_display"] = work_df["ticker"]
                work_df = _consolidate_minor_sources(work_df, min_count=3)

        # Render filter columns cleanly; evaluate Time Window first so Nguồn & Chủ đề only show active non-zero options
        if stream == stream_options[1]:
            f_src, f_time, f_kw = st.columns([1.2, 0.9, 1.8], vertical_alignment="bottom")
            with f_time:
                time_win = st.selectbox(
                    "Thời gian",
                    options=["7 ngày", "30 ngày", "90 ngày", "Tất cả"],
                    index=1,
                    key="p0_time_filter",
                )
            time_df = _apply_time_window(work_df, time_win)

            src_counts = (
                time_df["source_name"].dropna().astype(str).value_counts().to_dict()
                if not time_df.empty
                else {}
            )
            src_opts = ["Tất cả"] + sorted(
                src_counts.keys(), key=lambda s: (-src_counts[s], s)
            )
            if st.session_state.get("p0_source_filter") not in src_opts:
                st.session_state["p0_source_filter"] = "Tất cả"

            with f_src:
                sel_source = st.selectbox(
                    "Nguồn tin",
                    options=src_opts,
                    index=0,
                    format_func=lambda s: (
                        "Tất cả nguồn" if s == "Tất cả" else f"{s} ({src_counts.get(s, 0)})"
                    ),
                    key="p0_source_filter",
                )
            with f_kw:
                kw = st.text_input(
                    "Tìm theo từ khóa",
                    value="",
                    placeholder="lãi suất, NHNN, vàng SJC, tỷ giá USD, trái phiếu...",
                    key="p0_keyword_input",
                ).strip()

            topic_counts = (
                time_df["topic"].dropna().astype(str).value_counts().to_dict()
                if not time_df.empty
                else {}
            )
            chip_opts = ["Tất cả"] + sorted(
                topic_counts.keys(), key=lambda t: (-topic_counts[t], t)
            )
            if st.session_state.get("p0_macro_topic_chip") not in chip_opts:
                st.session_state["p0_macro_topic_chip"] = "Tất cả"

            sel_topic = (
                st.segmented_control(
                    "Chủ đề vĩ mô",
                    options=chip_opts,
                    default="Tất cả",
                    format_func=lambda t: (
                        f"Tất cả ({len(time_df)})"
                        if t == "Tất cả"
                        else f"{t} ({topic_counts.get(t, 0)})"
                    ),
                    key="p0_macro_topic_chip",
                )
                or "Tất cả"
            )
            sel_tickers: List[str] = []
        else:
            f1, f2, f3, f4, f5 = st.columns(
                [1.35, 1.15, 1.05, 0.85, 1.4], vertical_alignment="bottom"
            )
            with f4:
                time_win = st.selectbox(
                    "Thời gian",
                    options=["7 ngày", "30 ngày", "90 ngày", "Tất cả"],
                    index=1,
                    key="p0_time_filter",
                )
            time_df = _apply_time_window(work_df, time_win)

            topic_counts = (
                time_df["topic"].dropna().astype(str).value_counts().to_dict()
                if not time_df.empty
                else {}
            )
            topic_opts = ["Tất cả"] + sorted(
                topic_counts.keys(), key=lambda t: (-topic_counts[t], t)
            )
            src_counts = (
                time_df["source_name"].dropna().astype(str).value_counts().to_dict()
                if not time_df.empty
                else {}
            )
            src_opts = ["Tất cả"] + sorted(
                src_counts.keys(), key=lambda s: (-src_counts[s], s)
            )

            if st.session_state.get("p0_topic_filter") not in topic_opts:
                st.session_state["p0_topic_filter"] = "Tất cả"
            if st.session_state.get("p0_source_filter") not in src_opts:
                st.session_state["p0_source_filter"] = "Tất cả"

            with f1:
                sel_tickers = st.multiselect(
                    "Lọc theo Ngân hàng",
                    options=all_tickers,
                    default=[],
                    placeholder="Tất cả 27 NH",
                    key="p0_ticker_filter",
                )
            with f2:
                sel_topic = st.selectbox(
                    "Chủ đề",
                    options=topic_opts,
                    index=0,
                    format_func=lambda t: (
                        "Tất cả chủ đề" if t == "Tất cả" else f"{t} ({topic_counts.get(t, 0)})"
                    ),
                    key="p0_topic_filter",
                )
            with f3:
                sel_source = st.selectbox(
                    "Nguồn tin",
                    options=src_opts,
                    index=0,
                    format_func=lambda s: (
                        "Tất cả nguồn" if s == "Tất cả" else f"{s} ({src_counts.get(s, 0)})"
                    ),
                    key="p0_source_filter",
                )
            with f5:
                kw = st.text_input(
                    "Tìm theo từ khóa",
                    value="",
                    placeholder="VCB, cổ tức, kết quả kinh doanh, BCTC...",
                    key="p0_keyword_input",
                ).strip()

        # Apply remaining filters on time-windowed DataFrame
        filtered = time_df.copy()
        if not filtered.empty:
            if sel_tickers:
                tk_set = set(sel_tickers)
                filtered = filtered[
                    filtered["tickers_display"]
                    .astype(str)
                    .apply(
                        lambda s: any(
                            t in tk_set for t in [x.strip() for x in s.split(",") if x.strip()]
                        )
                    )
                ]
            if sel_topic != "Tất cả":
                filtered = filtered[filtered["topic"].astype(str) == sel_topic]
            if sel_source != "Tất cả":
                filtered = filtered[filtered["source_name"].astype(str) == sel_source]
            if kw:
                kw_low = kw.lower()
                filtered = filtered[
                    filtered["title"].astype(str).str.lower().str.contains(kw_low, na=False, regex=False)
                    | filtered["short_content"].astype(str).str.lower().str.contains(kw_low, na=False, regex=False)
                    | filtered["tickers_display"].astype(str).str.lower().str.contains(kw_low, na=False, regex=False)
                ]

        scope_parts = [f"Luồng: **{stream}**", f"Thời gian: **{time_win}**"]
        if sel_tickers:
            scope_parts.append(f"NH: **{', '.join(sel_tickers)}**")
        if sel_topic != "Tất cả":
            scope_parts.append(f"Chủ đề: **{sel_topic}**")
        if sel_source != "Tất cả":
            scope_parts.append(f"Nguồn: **{sel_source}**")
        if kw:
            scope_parts.append(f'Từ khóa: **"{kw}"**')
        scope_parts.append(f"Hiển thị **{len(filtered):,}** mục")
        st.caption(" · ".join(scope_parts))

    # Reset page index cleanly when filters change
    filter_sig = f"{stream}|{tuple(sel_tickers)}|{sel_topic}|{sel_source}|{time_win}|{kw}"
    if st.session_state.get("_p0_filter_sig") != filter_sig:
        st.session_state["_p0_filter_sig"] = filter_sig
        st.session_state["p0_page_idx"] = 0
    page_idx = int(st.session_state.get("p0_page_idx", 0))

    # Hero Section: show on Newspaper press streams, page 1, when no keyword search is active
    show_hero = (
        stream != stream_options[2]
        and page_idx == 0
        and not kw
        and not filtered.empty
        and len(filtered) >= 4
    )
    if show_hero:
        # Prefer articles with images for hero
        hero_pool = filtered.assign(_has_img=filtered["image_url"].astype(str).str.len().gt(0).astype(int)).sort_values(
            ["public_date", "_has_img"], ascending=[False, False]
        )
        hero_rows = hero_pool.head(4).to_dict(orient="records")
        hero_urls = {str(r.get("title") or "").strip().lower() for r in hero_rows}

        h_left, h_right = st.columns([0.56, 0.44], gap="medium")
        with h_left:
            _render_hero_card(hero_rows[0])
        with h_right:
            st.markdown(
                f'<div style="font-size:0.84rem;font-weight:700;color:{TEXT_SECONDARY};margin-bottom:6px;text-transform:uppercase;letter-spacing:0.03em;">Tin mới chọn lọc</div>',
                unsafe_allow_html=True,
            )
            for mr in hero_rows[1:4]:
                _render_mini_story_card(mr)

        grid_df = filtered[~filtered["title"].astype(str).str.strip().str.lower().isin(hero_urls)].copy()
    else:
        grid_df = filtered

    # Main 2-column layout: Article Feed (Left 72%) + Editorial Rail (Right 28%)
    main_col, side_col = st.columns([0.72, 0.28], gap="medium")

    with main_col:
        if filtered.empty:
            st.info(
                f"Không có bài viết khớp bộ lọc hiện tại trong cửa sổ **{time_win}**. "
                "Bạn có thể chuyển Thời gian sang **90 ngày** hoặc **Tất cả**, hoặc bỏ bớt bộ lọc."
            )
        elif stream == stream_options[2]:
            c_chk, c_cnt = st.columns([1.4, 1.0], vertical_alignment="center")
            with c_chk:
                only_pdf = st.checkbox("Chỉ hiện văn bản có file PDF đính kèm", value=False, key="p0_disc_only_pdf")
            disc_show = filtered[filtered["has_attachment_pdf"] == True] if only_pdf else filtered
            with c_cnt:
                st.caption(f"Hiển thị **{len(disc_show):,}** văn bản công bố")
            if disc_show.empty:
                st.info("Không có văn bản đính kèm PDF trong khoảng lọc này.")
            else:
                disp = pd.DataFrame(
                    {
                        "Ngày": disc_show["public_date"].head(200),
                        "Mã": disc_show["ticker"].head(200),
                        "Nguồn": disc_show["source_name"].head(200),
                        "Phân loại": disc_show["category_name"].astype(str).str.slice(0, 26).head(200),
                        "Tiêu đề văn bản": disc_show["title"].astype(str).apply(lambda t: t[:86] + ("..." if len(t) > 86 else "")).head(200),
                        "Liên kết": disc_show["attachment_pdf_url"].fillna(disc_show["source_url"]).head(200),
                    }
                )
                st.dataframe(
                    disp,
                    use_container_width=True,
                    height=460,
                    hide_index=True,
                    column_config={
                        "Ngày": st.column_config.TextColumn(width="small"),
                        "Mã": st.column_config.TextColumn(width="small"),
                        "Nguồn": st.column_config.TextColumn(width="small"),
                        "Phân loại": st.column_config.TextColumn(width="medium"),
                        "Tiêu đề văn bản": st.column_config.TextColumn(width="large"),
                        "Liên kết": st.column_config.LinkColumn("Mở", display_text="📄 Mở", width="small"),
                    },
                )
        else:
            total_items = len(grid_df)
            total_pages = max(1, (total_items + PAGE_SIZE - 1) // PAGE_SIZE)
            page_idx = min(page_idx, total_pages - 1)
            start_i = page_idx * PAGE_SIZE
            slice_rows = grid_df.iloc[start_i : start_i + PAGE_SIZE].to_dict(orient="records")

            st.markdown(
                f'<div style="font-size:0.86rem;font-weight:700;color:{TEXT_SECONDARY};margin:4px 0 8px 0;">Dòng tin tức ({len(filtered):,} bài khớp bộ lọc)</div>',
                unsafe_allow_html=True,
            )

            for pair_start in range(0, len(slice_rows), 2):
                c_l, c_r = st.columns(2, gap="medium")
                with c_l:
                    _render_article_card(slice_rows[pair_start])
                with c_r:
                    if pair_start + 1 < len(slice_rows):
                        _render_article_card(slice_rows[pair_start + 1])

            if total_pages > 1:
                p_prev, p_lbl, p_next = st.columns([1.0, 1.5, 1.0], vertical_alignment="center")
                with p_prev:
                    if st.button("◀ Trang trước", disabled=(page_idx <= 0), use_container_width=True, key="p0_prev_page"):
                        st.session_state["p0_page_idx"] = page_idx - 1
                        st.rerun()
                with p_lbl:
                    st.markdown(
                        f'<div style="text-align:center;font-size:0.82rem;color:{TEXT_SECONDARY};font-weight:600;">Trang {page_idx + 1} / {total_pages} ({total_items:,} bài)</div>',
                        unsafe_allow_html=True,
                    )
                with p_next:
                    if st.button("Trang sau ▶", disabled=(page_idx >= total_pages - 1), use_container_width=True, key="p0_next_page"):
                        st.session_state["p0_page_idx"] = page_idx + 1
                        st.rerun()

    # Right Rail: Top Mentioned Banks, Recent Ex-Right Events, Attribution Notice
    with side_col:
        with st.container(border=True):
            st.markdown("**🔥 Ngân hàng nhiều tin nhất (30 ngày)**")
            if not press_all.empty:
                ref_max = pd.to_datetime(press_all["public_date"], errors="coerce").max()
                sub_30 = press_all[pd.to_datetime(press_all["public_date"], errors="coerce") >= (ref_max - pd.Timedelta(days=30))]
                counts: Dict[str, int] = {}
                for t_csv in sub_30["tickers_display"].dropna().astype(str):
                    for tk in t_csv.split(","):
                        tk_c = tk.strip()
                        if tk_c in all_tickers or (not all_tickers and tk_c):
                            counts[tk_c] = counts.get(tk_c, 0) + 1
                if counts:
                    top_df = pd.DataFrame(
                        sorted(counts.items(), key=lambda x: (-x[1], x[0]))[:8],
                        columns=["Mã NH", "Số tin"],
                    )
                    st.dataframe(top_df, use_container_width=True, height=225, hide_index=True)
                else:
                    st.caption("Chưa ghi nhận mã cụ thể trong 30 ngày gần nhất.")

            if all_tickers:
                cur_drill = st.session_state.get("drilldown_ticker", "MBB")
                idx_def = all_tickers.index(cur_drill) if cur_drill in all_tickers else 0
                pick_tk = st.selectbox("Xem nhanh Hồ sơ NH", options=all_tickers, index=idx_def, key="p0_quick_tk")
                if st.button(f"🔍 Chi tiết NH ({pick_tk})", type="primary", use_container_width=True, key="p0_goto_p6"):
                    st.session_state["previous_page"] = "P0"
                    st.session_state["drilldown_ticker"] = pick_tk
                    st.session_state["active_page"] = "P6"
                    st.rerun()

        with st.container(border=True):
            st.markdown("**📅 Lịch Cổ tức & Quyền gần nhất**")
            if not events_df.empty:
                ev_s = events_df.dropna(subset=["exright_date"]).sort_values("exright_date", ascending=False).head(6)
                ev_disp = pd.DataFrame(
                    {
                        "Ngày GDKHQ": ev_s["exright_date"].astype(str).str.slice(0, 10),
                        "Mã": ev_s["ticker"],
                        "Sự kiện": ev_s["event_title"].astype(str).str.slice(0, 38),
                    }
                )
                st.dataframe(ev_disp, use_container_width=True, height=215, hide_index=True)
            else:
                st.caption("Chưa có dữ liệu sự kiện.")

        with st.container(border=True):
            st.markdown("**📌 Quy ước Nguồn tin & Bản quyền**")
            st.caption(
                "Mỗi bài viết hiển thị huy hiệu tên tòa soạn/sở giao dịch ở góc ảnh, tóm tắt ngắn (sapo) "
                "và dẫn link trực tiếp về bài gốc. Luồng Vĩ mô RSS tự động lọc từ khóa liên quan tới "
                "lãi suất, tỷ giá, vàng, tín dụng, trái phiếu và chính sách NHNN."
            )
