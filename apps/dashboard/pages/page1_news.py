"""Page 1 — Tin tức Ngành Ngân hàng (Daily Banking News, Macro Strip & Official Disclosures)."""

from __future__ import annotations

import html
from datetime import date, timedelta
from typing import Any, Dict, List

import pandas as pd
import streamlit as st

from apps.dashboard.components.header_nav import navigate_to
from apps.dashboard.components.theme import COLOR_DOWN, COLOR_UP, TEXT_MUTED, TEXT_PRIMARY, TEXT_SECONDARY
from apps.dashboard.services.query_service import (
    get_active_data_mode,
    get_news_macro_strip,
    load_corporate_events,
    load_dim_bank,
    load_disclosures_feed,
    load_macro_rss_news,
    load_news_articles_hub,
)

SOURCE_BADGE_COLORS: Dict[str, str] = {
    "VnEconomy": "#0F766E",
    "Vietstock": "#1D4ED8",
    "CafeF": "#B45309",
    "VnExpress": "#9F1239",
    "Dân trí": "#15803D",
    "Tuổi Trẻ": "#0369A1",
    "HOSE": "#1E3A8A",
    "HNX": "#3730A3",
    "UPCOM": "#475569",
    "TCBS": "#0F3D5E",
}

PAGE_SIZE = 8
DISC_PAGE_SIZE = 100


def _trim_words(text: Any, max_len: int) -> str:
    s = " ".join(str(text or "").split()).strip()
    if len(s) <= max_len:
        return s
    cut = s[:max_len].rsplit(" ", 1)[0].strip()
    return (cut or s[: max_len - 1]) + "…"


def _badge_color(source_name: str) -> str:
    s = str(source_name or "")
    for key, color in SOURCE_BADGE_COLORS.items():
        if key.lower() in s.lower():
            return color
    return "#334155"


def _img_tag(url: str, source_name: str, topic: str, height_px: int = 165) -> str:
    src = str(url or "").strip()
    badge_c = _badge_color(source_name)
    safe_src_lbl = html.escape(str(source_name or "Nguồn tin")[:20])
    safe_topic = html.escape(_trim_words(topic or source_name or "Ngân hàng", 42))
    grad_bg = f"background:linear-gradient(135deg,{badge_c} 0%,#0F172A 100%);"
    if src.startswith("http"):
        return (
            f'<div class="vn-news-img-wrap" style="height:{height_px}px;{grad_bg}">'
            f'<span class="vn-src-badge" style="background:{badge_c};">{safe_src_lbl}</span>'
            f'<img src="{html.escape(src, quote=True)}" referrerpolicy="no-referrer" '
            f'onerror="this.style.display=\'none\';" alt=""/>'
            f'</div>'
        )
    return (
        f'<div class="vn-news-img-wrap" style="height:{height_px}px;{grad_bg}'
        f'display:flex;flex-direction:column;justify-content:flex-end;padding:40px 14px 12px 14px;box-sizing:border-box;">'
        f'<span class="vn-src-badge" style="background:{badge_c};">{safe_src_lbl}</span>'
        f'<div style="font-size:0.95rem;font-weight:700;color:#FFFFFF;line-height:1.3;'
        f'display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;">{safe_topic}</div>'
        f'<div style="font-size:0.74rem;color:#CBD5E1;margin-top:3px;">VN Banking BI · Bản tin ngành Ngân hàng</div>'
        f'</div>'
    )


def _mini_thumb_html(url: str, source_name: str, topic: str) -> str:
    img_u = str(url or "").strip()
    bc = _badge_color(source_name)
    safe_src = html.escape(str(source_name or "Báo chí")[:14])
    safe_topic = html.escape(_trim_words(topic or source_name or "Ngân hàng", 28))
    grad_bg = f"background:linear-gradient(135deg,{bc} 0%,#0F172A 100%);"
    if img_u.startswith("http"):
        return (
            f'<div class="vn-news-mini-thumb" style="{grad_bg}">'
            f'<span class="vn-src-badge-sm" style="background:{bc};">{safe_src}</span>'
            f'<img src="{html.escape(img_u, quote=True)}" referrerpolicy="no-referrer" onerror="this.style.display=\'none\';" alt=""/>'
            f'</div>'
        )
    return (
        f'<div class="vn-news-mini-thumb" style="{grad_bg}'
        f'display:flex;flex-direction:column;justify-content:flex-end;padding:26px 8px 6px 8px;box-sizing:border-box;">'
        f'<span class="vn-src-badge-sm" style="background:{bc};">{safe_src}</span>'
        f'<div style="font-size:0.71rem;font-weight:700;color:#FFFFFF;line-height:1.2;word-break:break-word;'
        f'display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;">{safe_topic}</div>'
        f'</div>'
    )


def _fmt_date_vi(val: Any) -> str:
    s = str(val or "").strip()
    if len(s) >= 10 and s[4] == "-":
        return f"{s[8:10]}/{s[5:7]}/{s[0:4]}"
    return s[:10] or "—"


def _render_macro_strip(strip: Dict[str, Any]) -> None:
    """Render 5-cell morning macro strip (VN-Index, VNFINLEAD, SBV Refi, USD/VND, Sync Date — NO VNFIN)."""
    if not strip:
        return

    def _chg_html(val: Any, suffix: str = "%") -> str:
        if val is None or pd.isna(val):
            return ""
        v = float(val)
        c = COLOR_UP if v > 0 else (COLOR_DOWN if v < 0 else TEXT_SECONDARY)
        arrow = "▲" if v > 0 else ("▼" if v < 0 else "•")
        return f'<span style="color:{c};font-weight:700;">{arrow} {v:+.2f}{suffix}</span>'

    vni = f"{strip['vnindex']:,.2f}" if strip.get("vnindex") else "—"
    vnfl = f"{strip['vnfinlead']:,.2f}" if strip.get("vnfinlead") else "—"
    sbv = f"{strip['sbv']:.2f}%" if strip.get("sbv") is not None else "—"
    usd = f"{strip['usdvnd']:,.0f} đ" if strip.get("usdvnd") else "—"
    dt_str = html.escape(str(strip.get("date_str") or "11/12/2026"))

    st.markdown(
        f"""
        <div class="vn-macro-bar">
            <div class="vn-macro-pill">
                <div class="vn-macro-lbl">VN-Index</div>
                <div class="vn-macro-val">{vni} {_chg_html(strip.get("vnindex_chg"))}</div>
            </div>
            <div class="vn-macro-pill">
                <div class="vn-macro-lbl">VNFINLEAD (Cổ phiếu Tài chính – NH)</div>
                <div class="vn-macro-val">{vnfl} {_chg_html(strip.get("vnfinlead_chg"))}</div>
            </div>
            <div class="vn-macro-pill">
                <div class="vn-macro-lbl">Lãi suất Tái cấp vốn (NHNN)</div>
                <div class="vn-macro-val">{sbv} <span style="color:{TEXT_MUTED};font-size:0.76rem;font-weight:500;">(từ 06/2023)</span></div>
            </div>
            <div class="vn-macro-pill">
                <div class="vn-macro-lbl">Tỷ giá USD/VND</div>
                <div class="vn-macro-val">{usd} {_chg_html(strip.get("usdvnd_chg"))}</div>
            </div>
            <div class="vn-macro-pill">
                <div class="vn-macro-lbl">Ngày chốt phiên</div>
                <div class="vn-macro-val">🟢 {dt_str} <span style="color:{TEXT_MUTED};font-size:0.76rem;font-weight:500;">· Chốt phiên</span></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    vni_chg = strip.get("vnindex_chg")
    mkt_hint = (
        "phiên tăng điểm" if (vni_chg is not None and pd.notna(vni_chg) and float(vni_chg) > 0)
        else ("phiên điều chỉnh nhẹ" if (vni_chg is not None and pd.notna(vni_chg) and float(vni_chg) < 0) else "đi ngang")
    )
    st.caption(
        f"**Bối cảnh phiên:** Thị trường chung ghi nhận {mkt_hint}; lãi suất tái cấp vốn NHNN duy trì ở mức {sbv}, "
        f"tỷ giá USD/VND quanh {usd}."
    )


def _render_hero_card(row: Dict[str, Any]) -> None:
    title = html.escape(_trim_words(row.get("title"), 150))
    sapo = html.escape(_trim_words(row.get("short_content"), 210))
    url = html.escape(str(row.get("source_url") or "#"), quote=True)
    src = str(row.get("source_name") or "Báo chí")
    topic = str(row.get("topic") or row.get("category_name") or "Ngân hàng")
    tickers = str(row.get("tickers_display") or "").strip()
    dt = _fmt_date_vi(row.get("public_date"))

    tags_html = f'<span class="vn-news-topic-tag">{html.escape(topic[:28])}</span>'
    if tickers:
        for tk in [t.strip() for t in tickers.split(",") if t.strip()][:4]:
            tags_html += f'<span class="vn-news-tag">{html.escape(tk)}</span>'

    st.markdown(
        f"""
        <div class="vn-news-hero">
            {_img_tag(str(row.get("image_url") or ""), src, topic, height_px=220)}
            <div class="vn-news-body">
                <div class="vn-news-tags">{tags_html}</div>
                <div class="vn-news-hero-title"><a href="{url}" target="_blank" rel="noopener noreferrer">{title}</a></div>
                <p class="vn-news-sapo" style="-webkit-line-clamp:3;">{sapo}</p>
                <div class="vn-news-meta">
                    <span>🗓 {dt} · <b>{html.escape(src)}</b></span>
                    <a href="{url}" target="_blank" rel="noopener noreferrer">Đọc bài gốc ↗</a>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_mini_story_card(row: Dict[str, Any]) -> None:
    title = html.escape(_trim_words(row.get("title"), 105))
    url = html.escape(str(row.get("source_url") or "#"), quote=True)
    src = str(row.get("source_name") or "Báo chí")
    topic = str(row.get("topic") or row.get("category_name") or "Ngân hàng")
    dt = _fmt_date_vi(row.get("public_date"))
    thumb_html = _mini_thumb_html(str(row.get("image_url") or ""), src, topic)
    st.markdown(
        f"""
        <div class="vn-news-mini-card">
            {thumb_html}
            <div style="flex:1;display:flex;flex-direction:column;justify-content:space-between;">
                <div class="vn-news-title" style="font-size:0.86rem;margin-bottom:3px;">
                    <a href="{url}" target="_blank" rel="noopener noreferrer">{title}</a>
                </div>
                <div style="font-size:0.73rem;color:{TEXT_MUTED};display:flex;justify-content:space-between;">
                    <span>🗓 {dt}</span>
                    <a href="{url}" target="_blank" rel="noopener noreferrer" style="color:#0C4A6E;font-weight:600;text-decoration:none;">Mở ↗</a>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_article_card(row: Dict[str, Any]) -> None:
    title = html.escape(_trim_words(row.get("title"), 115))
    sapo = html.escape(_trim_words(row.get("short_content"), 145))
    url = html.escape(str(row.get("source_url") or "#"), quote=True)
    src = str(row.get("source_name") or "Báo chí")
    topic = str(row.get("topic") or row.get("category_name") or "Ngân hàng")
    tickers = str(row.get("tickers_display") or "").strip()
    dt = _fmt_date_vi(row.get("public_date"))

    tags_html = f'<span class="vn-news-topic-tag">{html.escape(topic[:24])}</span>'
    if tickers:
        for tk in [t.strip() for t in tickers.split(",") if t.strip()][:3]:
            tags_html += f'<span class="vn-news-tag">{html.escape(tk)}</span>'

    st.markdown(
        f"""
        <div class="vn-news-card">
            {_img_tag(str(row.get("image_url") or ""), src, topic, height_px=142)}
            <div class="vn-news-body">
                <div class="vn-news-tags">{tags_html}</div>
                <div class="vn-news-title"><a href="{url}" target="_blank" rel="noopener noreferrer">{title}</a></div>
                <p class="vn-news-sapo">{sapo}</p>
                <div class="vn-news-meta">
                    <span>🗓 {dt}</span>
                    <a href="{url}" target="_blank" rel="noopener noreferrer">Bài gốc ↗</a>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _build_unified_streams() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Combine RSS macro/banking + press articles + deduplicated official disclosures cleanly (zero sentiment)."""
    rss = load_macro_rss_news()
    hub = load_news_articles_hub()
    disc = load_disclosures_feed()

    rss_norm = pd.DataFrame()
    if not rss.empty:
        rss_norm = pd.DataFrame(
            {
                "public_date": rss["public_date"].astype(str).str.slice(0, 10),
                "tickers_display": rss["matched_tickers"].fillna("").astype(str),
                "source_name": rss["source_name"].fillna("Báo tài chính").astype(str),
                "source_url": rss["source_url"].fillna("").astype(str),
                "title": rss["title"].fillna("").astype(str),
                "short_content": rss["short_content"].fillna("").astype(str),
                "image_url": rss["image_url"].fillna("").astype(str),
                "topic": rss["topic"].fillna("Vĩ mô & Ngân hàng").astype(str),
                "category_name": rss["topic"].fillna("Vĩ mô & Ngân hàng").astype(str),
                "attachment_pdf_url": "",
                "has_attachment_pdf": False,
                "stream_kind": "rss",
            }
        )

    press_norm = pd.DataFrame()
    if not hub.empty:
        h_press = hub[hub.get("is_official_disclosure", False) != True].copy()
        if not h_press.empty:
            press_norm = pd.DataFrame(
                {
                    "public_date": h_press["public_date"].astype(str).str.slice(0, 10),
                    "tickers_display": h_press["ticker"].fillna("").astype(str),
                    "source_name": h_press["source_name"].fillna("Báo tài chính").astype(str),
                    "source_url": h_press["source_url"].fillna("").astype(str),
                    "title": h_press["title"].fillna("").astype(str),
                    "short_content": h_press["short_content"].fillna("").astype(str),
                    "image_url": h_press["image_url"].fillna("").astype(str),
                    "topic": h_press["category_name"].fillna("Tin ngân hàng").astype(str),
                    "category_name": h_press["category_name"].fillna("Tin ngân hàng").astype(str),
                    "attachment_pdf_url": h_press["attachment_pdf_url"].fillna("").astype(str),
                    "has_attachment_pdf": h_press["has_attachment_pdf"].fillna(False).astype(bool),
                    "stream_kind": "press",
                }
            )

    disc_norm = pd.DataFrame()
    if not disc.empty:
        d_off = disc[disc["is_official_disclosure"] == True].copy()
        disc_norm = pd.DataFrame(
            {
                "public_date": d_off["full_date"].astype(str).str.slice(0, 10),
                "tickers_display": d_off["ticker"].fillna("").astype(str),
                "source_name": d_off["source_type"].fillna("Công bố chính thức").astype(str),
                "source_url": d_off["source_url"].fillna("").astype(str),
                "title": d_off["title"].fillna("").astype(str),
                "short_content": "",
                "image_url": "",
                "topic": d_off["category_name"].fillna("Công bố thông tin").astype(str),
                "category_name": d_off["category_name"].fillna("Công bố thông tin").astype(str),
                "attachment_pdf_url": d_off["attachment_pdf_url"].fillna("").astype(str),
                "has_attachment_pdf": d_off["has_attachment_pdf"].fillna(False).astype(bool),
                "stream_kind": "disclosure",
            }
        )

    combined_press = pd.concat([rss_norm, press_norm], ignore_index=True)
    if not combined_press.empty:
        combined_press["_t_key"] = combined_press["title"].str.strip().str.lower()
        combined_press = (
            combined_press.sort_values("public_date", ascending=False)
            .drop_duplicates(subset=["_t_key"], keep="first")
            .drop(columns=["_t_key"])
            .reset_index(drop=True)
        )
    return combined_press, rss_norm.sort_values("public_date", ascending=False).reset_index(drop=True), disc_norm.sort_values("public_date", ascending=False).reset_index(drop=True)


def render_page1_news() -> None:
    """Render Page 1 — Tin tức Ngành Ngân hàng."""
    mode = get_active_data_mode()
    _render_macro_strip(get_news_macro_strip(mode))

    dim = load_dim_bank(mode)
    all_tickers: List[str] = sorted(dim["ticker"].astype(str).tolist()) if not dim.empty else []
    events_df = load_corporate_events()
    combined_press, rss_only, disc_only = _build_unified_streams()

    stream_options = [
        "Tất cả Tin ngành & Báo chí",
        "Tin Vĩ mô & Ngân hàng",
        "Công bố Chính thức (có PDF)",
    ]

    date_from: date | None = None
    date_to: date | None = None

    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([1.45, 1.0, 0.95, 1.4], vertical_alignment="bottom")
        with c1:
            stream = st.radio("Luồng tin", options=stream_options, horizontal=True, key="p1_stream_radio")
        with c2:
            sel_ticker = st.selectbox("Mã ngân hàng", options=["Tất cả (27 NH)"] + all_tickers, key="p1_ticker_filter")
        with c3:
            time_win = st.selectbox(
                "Thời gian",
                options=["7 ngày", "30 ngày", "90 ngày", "Tất cả", "Tùy chọn ngày..."],
                index=1,
                key="p1_time_win",
            )
        with c4:
            kw = st.text_input("Tìm theo từ khóa", value="", placeholder="VD: lãi suất, tỷ giá, tăng vốn, cổ tức, nợ xấu...", key="p1_kw")

        if stream == stream_options[0]:
            base = combined_press
        elif stream == stream_options[1]:
            base = rss_only
        else:
            base = disc_only

        if time_win == "Tùy chọn ngày...":
            base_dts = pd.to_datetime(base["public_date"], errors="coerce").dropna() if not base.empty else pd.Series(dtype="datetime64[ns]")
            min_dt = base_dts.min().date() if not base_dts.empty else date(2023, 1, 1)
            max_dt = base_dts.max().date() if not base_dts.empty else date.today()
            if min_dt > max_dt:
                min_dt, max_dt = max_dt, min_dt
            default_from = max(min_dt, max_dt - timedelta(days=90))

            d_col1, d_col2, d_col3 = st.columns([1.0, 1.0, 2.0], vertical_alignment="bottom")
            with d_col1:
                date_from = st.date_input(
                    "Từ ngày",
                    value=default_from,
                    min_value=min_dt,
                    max_value=max_dt,
                    format="DD/MM/YYYY",
                    key="p1_date_from",
                )
            with d_col2:
                date_to = st.date_input(
                    "Đến ngày",
                    value=max_dt,
                    min_value=min_dt,
                    max_value=max_dt,
                    format="DD/MM/YYYY",
                    key="p1_date_to",
                )
            if isinstance(date_from, date) and isinstance(date_to, date) and date_from > date_to:
                date_from, date_to = date_to, date_from
            with d_col3:
                st.caption(
                    f"Phạm vi dữ liệu hiện có: **{min_dt.strftime('%d/%m/%Y')}** – **{max_dt.strftime('%d/%m/%Y')}**"
                )

    filtered = base.copy()
    if not filtered.empty:
        dts = pd.to_datetime(filtered["public_date"], errors="coerce")
        ref_max = dts.max()
        days_map = {"7 ngày": 7, "30 ngày": 30, "90 ngày": 90}
        if time_win in days_map and pd.notna(ref_max):
            filtered = filtered[dts >= (ref_max - pd.Timedelta(days=days_map[time_win]))].copy()
        elif time_win == "Tùy chọn ngày..." and date_from is not None and date_to is not None:
            filtered = filtered[(dts >= pd.Timestamp(date_from)) & (dts <= pd.Timestamp(date_to))].copy()

        if sel_ticker != "Tất cả (27 NH)":
            filtered = filtered[
                filtered["tickers_display"].str.contains(rf"\b{sel_ticker}\b", case=False, regex=True, na=False)
                | filtered["title"].str.contains(rf"\b{sel_ticker}\b", case=False, regex=True, na=False)
            ].copy()

        if kw.strip():
            q = kw.strip().lower()
            filtered = filtered[
                filtered["title"].str.lower().str.contains(q, na=False, regex=False)
                | filtered["short_content"].str.lower().str.contains(q, na=False, regex=False)
                | filtered["topic"].str.lower().str.contains(q, na=False, regex=False)
            ].copy()

        filtered = filtered.sort_values("public_date", ascending=False).reset_index(drop=True)

    # Reset page index when filter signature changes
    sig = (stream, sel_ticker, time_win, date_from, date_to, kw.strip().lower())
    if st.session_state.get("_p1_filter_sig") != sig:
        st.session_state["_p1_filter_sig"] = sig
        st.session_state["p1_page_idx"] = 0
    page_idx = int(st.session_state.get("p1_page_idx", 0))

    # Hero block on first page of press/RSS streams
    show_hero = (
        stream != stream_options[2]
        and page_idx == 0
        and not kw.strip()
        and len(filtered) >= 4
    )
    if show_hero:
        hero_pool = filtered.assign(
            _has_img=filtered["image_url"].astype(str).str.startswith("http").astype(int)
        ).sort_values(["public_date", "_has_img"], ascending=[False, False])
        hero_rows = hero_pool.head(4).to_dict(orient="records")
        hero_titles = {str(r["title"]).strip().lower() for r in hero_rows}

        h_left, h_right = st.columns([0.56, 0.44], gap="medium")
        with h_left:
            _render_hero_card(hero_rows[0])
        with h_right:
            st.markdown(
                f'<div style="font-size:0.82rem;font-weight:700;color:{TEXT_SECONDARY};margin-bottom:6px;text-transform:uppercase;">Tin nổi bật ngành Ngân hàng</div>',
                unsafe_allow_html=True,
            )
            for mr in hero_rows[1:4]:
                _render_mini_story_card(mr)

        grid_df = filtered[~filtered["title"].str.strip().str.lower().isin(hero_titles)].reset_index(drop=True)
    else:
        grid_df = filtered

    main_col, side_col = st.columns([0.72, 0.28], gap="medium")

    with main_col:
        if filtered.empty:
            st.info(
                f"Không tìm thấy bài viết khớp bộ lọc trong cửa sổ **{time_win}**. "
                "Thử mở rộng khung thời gian sang **90 ngày** / **Tất cả** hoặc xóa từ khóa tìm kiếm."
            )
        elif stream == stream_options[2]:
            c_chk, c_cnt = st.columns([1.4, 1.0], vertical_alignment="center")
            with c_chk:
                only_pdf = st.checkbox("Chỉ hiện văn bản có file PDF đính kèm", value=True, key="p1_disc_only_pdf")
            disc_show = (
                filtered[filtered["has_attachment_pdf"] == True].reset_index(drop=True)
                if only_pdf
                else filtered.reset_index(drop=True)
            )
            disc_sig = (sig, only_pdf)
            if st.session_state.get("_p1_disc_sig") != disc_sig:
                st.session_state["_p1_disc_sig"] = disc_sig
                st.session_state["p1_disc_page_idx"] = 0

            total_disc = len(disc_show)
            total_disc_pages = max(1, (total_disc + DISC_PAGE_SIZE - 1) // DISC_PAGE_SIZE)
            disc_page = min(int(st.session_state.get("p1_disc_page_idx", 0)), total_disc_pages - 1)
            start_i = disc_page * DISC_PAGE_SIZE
            end_i = min(total_disc, start_i + DISC_PAGE_SIZE)

            with c_cnt:
                if total_disc == 0:
                    st.caption("Hiển thị **0** văn bản công bố chính thức")
                else:
                    st.caption(
                        f"Đang xem **{start_i + 1:,}–{end_i:,}** / **{total_disc:,}** văn bản công bố chính thức"
                    )
            if disc_show.empty:
                st.info("Không có văn bản công bố phù hợp.")
            else:
                disc_slice = disc_show.iloc[start_i:end_i]
                disp = pd.DataFrame(
                    {
                        "Ngày": disc_slice["public_date"].apply(_fmt_date_vi),
                        "Mã": disc_slice["tickers_display"],
                        "Loại": disc_slice["has_attachment_pdf"].apply(lambda x: "📄 PDF" if bool(x) else "🌐 Trang gốc"),
                        "Phân loại": disc_slice["category_name"].astype(str).str.slice(0, 28),
                        "Tiêu đề văn bản": disc_slice["title"].astype(str).apply(lambda t: t[:90] + ("..." if len(t) > 90 else "")),
                        "Tài liệu": disc_slice["attachment_pdf_url"].replace("", pd.NA).fillna(disc_slice["source_url"]),
                    }
                )
                st.dataframe(
                    disp,
                    use_container_width=True,
                    height=470,
                    hide_index=True,
                    column_config={
                        "Ngày": st.column_config.TextColumn(width="small"),
                        "Mã": st.column_config.TextColumn(width="small"),
                        "Loại": st.column_config.TextColumn(width="small"),
                        "Phân loại": st.column_config.TextColumn(width="medium"),
                        "Tiêu đề văn bản": st.column_config.TextColumn(width="large"),
                        "Tài liệu": st.column_config.LinkColumn("Liên kết", display_text="Mở ↗", width="small"),
                    },
                )
                if total_disc_pages > 1:
                    dp_prev, dp_lbl, dp_next = st.columns([1.0, 1.5, 1.0], vertical_alignment="center")
                    with dp_prev:
                        if st.button("◀ Trang trước", disabled=(disc_page <= 0), use_container_width=True, key="p1_disc_prev"):
                            st.session_state["p1_disc_page_idx"] = disc_page - 1
                            st.rerun()
                    with dp_lbl:
                        st.markdown(
                            f'<div style="text-align:center;font-size:0.82rem;color:{TEXT_SECONDARY};font-weight:600;">Trang {disc_page + 1} / {total_disc_pages}</div>',
                            unsafe_allow_html=True,
                        )
                    with dp_next:
                        if st.button("Trang sau ▶", disabled=(disc_page >= total_disc_pages - 1), use_container_width=True, key="p1_disc_next"):
                            st.session_state["p1_disc_page_idx"] = disc_page + 1
                            st.rerun()
        else:
            total_items = len(grid_df)
            total_pages = max(1, (total_items + PAGE_SIZE - 1) // PAGE_SIZE)
            page_idx = min(page_idx, total_pages - 1)
            slice_rows = grid_df.iloc[page_idx * PAGE_SIZE : (page_idx + 1) * PAGE_SIZE].to_dict(orient="records")

            st.markdown(
                f'<div style="font-size:0.84rem;font-weight:700;color:{TEXT_SECONDARY};margin:2px 0 8px 0;">Dòng tin tức ({len(filtered):,} bài khớp bộ lọc)</div>',
                unsafe_allow_html=True,
            )
            for idx_p in range(0, len(slice_rows), 2):
                c_l, c_r = st.columns(2, gap="medium")
                with c_l:
                    _render_article_card(slice_rows[idx_p])
                with c_r:
                    if idx_p + 1 < len(slice_rows):
                        _render_article_card(slice_rows[idx_p + 1])

            if total_pages > 1:
                p_prev, p_lbl, p_next = st.columns([1.0, 1.5, 1.0], vertical_alignment="center")
                with p_prev:
                    if st.button("◀ Trang trước", disabled=(page_idx <= 0), use_container_width=True, key="p1_prev"):
                        st.session_state["p1_page_idx"] = page_idx - 1
                        st.rerun()
                with p_lbl:
                    st.markdown(
                        f'<div style="text-align:center;font-size:0.82rem;color:{TEXT_SECONDARY};font-weight:600;">Trang {page_idx + 1} / {total_pages}</div>',
                        unsafe_allow_html=True,
                    )
                with p_next:
                    if st.button("Trang sau ▶", disabled=(page_idx >= total_pages - 1), use_container_width=True, key="p1_next"):
                        st.session_state["p1_page_idx"] = page_idx + 1
                        st.rerun()

    with side_col:
        with st.container(border=True):
            st.markdown("**🔥 Ngân hàng nhiều tin nhất (30 ngày)**")
            if not combined_press.empty:
                dts_all = pd.to_datetime(combined_press["public_date"], errors="coerce")
                sub_30 = combined_press[dts_all >= (dts_all.max() - pd.Timedelta(days=30))]
                counts: Dict[str, int] = {}
                for csv_t in sub_30["tickers_display"].dropna().astype(str):
                    for tk in csv_t.split(","):
                        tk_c = tk.strip().upper()
                        if tk_c in all_tickers:
                            counts[tk_c] = counts.get(tk_c, 0) + 1
                if counts:
                    top_df = pd.DataFrame(sorted(counts.items(), key=lambda x: (-x[1], x[0]))[:8], columns=["Mã NH", "Số tin"])
                    max_c = int(top_df["Số tin"].max()) if not top_df.empty else 10
                    st.dataframe(
                        top_df,
                        use_container_width=True,
                        height=230,
                        hide_index=True,
                        column_config={
                            "Mã NH": st.column_config.TextColumn("Mã NH", width="small"),
                            "Số tin": st.column_config.ProgressColumn("Số tin (30 ngày)", format="%d tin", min_value=0, max_value=max(max_c, 1)),
                        },
                    )
                else:
                    st.caption("Chưa ghi nhận mã cụ thể trong 30 ngày.")

        with st.container(border=True):
            st.markdown("**📅 Lịch Cổ tức & Phát hành gần nhất**")
            st.markdown('<div style="height:6px;"></div>', unsafe_allow_html=True)
            if not events_df.empty:
                ev_s = (
                    events_df.dropna(subset=["exright_date"])
                    .drop_duplicates(subset=["ticker", "exright_date", "event_title"])
                    .sort_values("exright_date", ascending=False)
                    .head(7)
                )
                ev_disp = pd.DataFrame(
                    {
                        "Ngày": ev_s["exright_date"].astype(str).apply(_fmt_date_vi),
                        "Mã": ev_s["ticker"],
                        "Sự kiện": ev_s["event_title"].astype(str).str.slice(0, 42),
                    }
                )
                st.dataframe(
                    ev_disp,
                    use_container_width=True,
                    height=260,
                    hide_index=True,
                    column_config={
                        "Ngày": st.column_config.TextColumn("Chốt quyền", width="small", help="Ngày giao dịch không hưởng quyền (ngày chốt danh sách nhận cổ tức)"),
                        "Mã": st.column_config.TextColumn("Mã", width="small"),
                        "Sự kiện": st.column_config.TextColumn("Sự kiện", width="large"),
                    },
                )
            else:
                st.caption("Chưa có dữ liệu sự kiện.")

        with st.container(border=True):
            st.markdown("**Nguồn tin & Văn bản**")
            st.caption(
                "Tin báo chí được tổng hợp chọn lọc theo nhóm ngành ngân hàng; văn bản Công bố thông tin "
                "được tách riêng kèm tài liệu PDF đính kèm từ nguồn niêm yết."
            )
