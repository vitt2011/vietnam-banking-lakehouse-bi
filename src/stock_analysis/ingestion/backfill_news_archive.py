"""90-Day Multi-Portal News Archive Backfill (CafeF, VnExpress, Dân trí + Live RSS Merge)."""

from __future__ import annotations

import re
import time
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

from stock_analysis.common.paths import DATA_SNAPSHOT_DIR, setup_logger
from stock_analysis.ingestion.fetch_macro_banking_rss import (
    HTTP_HEADERS,
    RSS_SNAPSHOT_PATH,
    _clean_text,
    classify_banking_relevance,
    fetch_macro_banking_rss,
)

logger = setup_logger("backfill_news_archive", "pipeline.log")

CAFEF_TIMELINE_CHANNELS: List[Tuple[str, str, int]] = [
    ("18834", "Ngân hàng", 150),
    ("18833", "Vĩ mô", 150),
    ("18831", "Chứng khoán", 120),
]

VNEXPRESS_CHANNELS: List[Tuple[str, str, int]] = [
    ("https://vnexpress.net/kinh-doanh/vi-mo-p{page}", "Vĩ mô", 30),
    ("https://vnexpress.net/kinh-doanh/chung-khoan-p{page}", "Chứng khoán", 30),
    ("https://vnexpress.net/kinh-doanh/hang-hoa-p{page}", "Vĩ mô", 30),
    ("https://vnexpress.net/kinh-doanh/ebank/ngan-hang-p{page}", "Ngân hàng", 30),
]

DANTRI_CHANNELS: List[Tuple[str, str, int]] = [
    ("https://dantri.com.vn/kinh-doanh/tai-chinh/trang-{page}.htm", "Ngân hàng", 25),
    ("https://dantri.com.vn/kinh-doanh/vi-mo/trang-{page}.htm", "Vĩ mô", 25),
    ("https://dantri.com.vn/kinh-doanh/chung-khoan/trang-{page}.htm", "Chứng khoán", 25),
]

_VNE_CDN_DATE_RX = re.compile(r"/(202\d)/(\d{2})/(\d{2})/")
_DANTRI_URL_DATE_RX = re.compile(r"(202\d)(\d{2})(\d{2})\d{6,}\.htm")


def _safe_date(y: int, m: int, d: int) -> Optional[date]:
    try:
        dt = date(y, m, d)
        if date(2020, 1, 1) <= dt <= date(2030, 12, 31):
            return dt
    except ValueError:
        pass
    return None


def _crawl_cafef_archive(
    session: requests.Session, cutoff_dt: date
) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    seen_urls: Set[str] = set()

    for cat_id, section_hint, max_pages in CAFEF_TIMELINE_CHANNELS:
        stale_pages = 0
        for page in range(1, max_pages + 1):
            url = f"https://cafef.vn/timelinelist/{cat_id}/{page}.chn"
            try:
                resp = session.get(url, timeout=10)
                if resp.status_code != 200 or not resp.text.strip():
                    break
            except Exception as exc:
                logger.warning("CafeF channel %s p%d failed: %s", cat_id, page, exc)
                break

            soup = BeautifulSoup(resp.text, "html.parser")
            items = soup.select("div.tlitem")
            if not items:
                break

            page_dates: List[date] = []
            new_on_page = 0
            for item in items:
                a_tag = item.select_one("h3 a") or item.select_one("h2 a")
                if not a_tag:
                    continue
                href = (a_tag.get("href") or "").strip()
                if not href:
                    continue
                full_url = urljoin("https://cafef.vn", href)
                if full_url in seen_urls:
                    continue

                title = _clean_text(a_tag.get_text(" ", strip=True), max_len=240)
                if not title:
                    continue

                t_el = item.select_one("span.time")
                raw_dt = ((t_el.get("title") or t_el.get_text(strip=True)) if t_el else "").strip()
                pub_date_obj: Optional[date] = None
                pub_iso = ""
                if len(raw_dt) >= 10:
                    try:
                        parsed_dt = datetime.fromisoformat(raw_dt.replace("Z", "+00:00"))
                        pub_date_obj = parsed_dt.date()
                        pub_iso = parsed_dt.isoformat()
                    except ValueError:
                        m_dt = re.match(r"(\d{4})-(\d{2})-(\d{2})", raw_dt)
                        if m_dt:
                            pub_date_obj = _safe_date(int(m_dt.group(1)), int(m_dt.group(2)), int(m_dt.group(3)))
                            if pub_date_obj:
                                pub_iso = f"{pub_date_obj.isoformat()}T00:00:00+00:00"

                if not pub_date_obj:
                    continue
                page_dates.append(pub_date_obj)
                seen_urls.add(full_url)
                new_on_page += 1
                if pub_date_obj < cutoff_dt:
                    continue

                sapo_el = item.select_one("p.sapo")
                short_content = _clean_text(sapo_el.get_text(" ", strip=True) if sapo_el else "", max_len=220)
                topic, matched_tickers = classify_banking_relevance(title, short_content)
                if not topic:
                    continue

                img_el = item.find("img")
                img_url = ""
                if img_el:
                    img_url = (img_el.get("data-src") or img_el.get("src") or "").strip()
                    if not img_url.startswith(("http://", "https://")):
                        img_url = ""

                rows.append(
                    {
                        "public_date": pub_date_obj.isoformat(),
                        "published_at": pub_iso,
                        "title": title,
                        "short_content": short_content,
                        "image_url": img_url,
                        "source_name": "CafeF",
                        "source_url": full_url,
                        "topic": topic,
                        "section_hint": section_hint,
                        "matched_tickers": matched_tickers,
                    }
                )

            if page_dates and min(page_dates) < cutoff_dt:
                stale_pages += 1
            else:
                stale_pages = 0
            if new_on_page == 0 or stale_pages >= 2:
                break
            time.sleep(0.12)

        logger.info("CafeF backfill cat=%s (%s): collected=%d total", cat_id, section_hint, len(rows))
    return rows


def _crawl_vnexpress_archive(
    session: requests.Session, cutoff_dt: date
) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    seen_urls: Set[str] = set()

    for url_tpl, section_hint, max_pages in VNEXPRESS_CHANNELS:
        prev_final_url = ""
        stale_pages = 0
        for page in range(1, max_pages + 1):
            url = url_tpl.format(page=page)
            try:
                resp = session.get(url, timeout=10, allow_redirects=True)
                if resp.status_code != 200 or not resp.text.strip():
                    break
                if page > 1 and resp.url == prev_final_url:
                    break
                prev_final_url = resp.url
            except Exception as exc:
                logger.warning("VnExpress %s failed: %s", url, exc)
                break

            soup = BeautifulSoup(resp.text, "html.parser")
            arts = soup.find_all("article")
            if not arts:
                break

            page_dates: List[date] = []
            new_on_page = 0
            for art in arts:
                h_tag = art.find(["h2", "h3"])
                a_tag = h_tag.find("a") if h_tag else None
                if not a_tag:
                    continue
                href = (a_tag.get("href") or "").strip()
                if not href or not href.startswith("http"):
                    continue
                if href in seen_urls:
                    continue

                img_el = art.find("img")
                img_url = ""
                if img_el:
                    img_url = (img_el.get("data-src") or img_el.get("src") or "").strip()
                    if not img_url.startswith(("http://", "https://")):
                        img_url = ""

                # VnExpress archive pages reliably encode exact publish date in vnecdn CDN image URL
                m_dt = _VNE_CDN_DATE_RX.search(img_url)
                if not m_dt:
                    continue
                pub_date_obj = _safe_date(int(m_dt.group(1)), int(m_dt.group(2)), int(m_dt.group(3)))
                if not pub_date_obj:
                    continue

                page_dates.append(pub_date_obj)
                seen_urls.add(href)
                new_on_page += 1
                if pub_date_obj < cutoff_dt:
                    continue

                title = _clean_text(a_tag.get_text(" ", strip=True), max_len=240)
                if not title:
                    continue
                desc_el = art.select_one("p.description") or art.find("p")
                short_content = _clean_text(desc_el.get_text(" ", strip=True) if desc_el else "", max_len=220)
                topic, matched_tickers = classify_banking_relevance(title, short_content)
                if not topic:
                    continue

                rows.append(
                    {
                        "public_date": pub_date_obj.isoformat(),
                        "published_at": f"{pub_date_obj.isoformat()}T00:00:00+00:00",
                        "title": title,
                        "short_content": short_content,
                        "image_url": img_url,
                        "source_name": "VnExpress",
                        "source_url": href,
                        "topic": topic,
                        "section_hint": section_hint,
                        "matched_tickers": matched_tickers,
                    }
                )

            if page_dates and max(page_dates) < cutoff_dt:
                stale_pages += 1
            else:
                stale_pages = 0
            if new_on_page == 0 or stale_pages >= 2:
                break
            time.sleep(0.15)

        logger.info("VnExpress backfill %s: collected=%d total", section_hint, len(rows))
    return rows


def _crawl_dantri_archive(
    session: requests.Session, cutoff_dt: date
) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    seen_urls: Set[str] = set()

    for url_tpl, section_hint, max_pages in DANTRI_CHANNELS:
        stale_pages = 0
        for page in range(1, max_pages + 1):
            url = url_tpl.format(page=page)
            try:
                resp = session.get(url, timeout=10)
                if resp.status_code != 200 or not resp.text.strip():
                    break
            except Exception as exc:
                logger.warning("Dantri %s failed: %s", url, exc)
                break

            soup = BeautifulSoup(resp.text, "html.parser")
            arts = soup.find_all("article")
            if not arts:
                break

            page_dates: List[date] = []
            new_on_page = 0
            for art in arts:
                h_tag = art.find(["h2", "h3"])
                a_tag = h_tag.find("a") if h_tag else None
                if not a_tag:
                    continue
                href = (a_tag.get("href") or "").strip()
                if not href:
                    continue
                full_url = urljoin("https://dantri.com.vn", href)
                if full_url in seen_urls:
                    continue

                m_dt = _DANTRI_URL_DATE_RX.search(full_url)
                if not m_dt:
                    continue
                pub_date_obj = _safe_date(int(m_dt.group(1)), int(m_dt.group(2)), int(m_dt.group(3)))
                if not pub_date_obj:
                    continue

                page_dates.append(pub_date_obj)
                seen_urls.add(full_url)
                new_on_page += 1
                if pub_date_obj < cutoff_dt:
                    continue

                title = _clean_text(a_tag.get_text(" ", strip=True), max_len=240)
                if not title:
                    continue
                desc_el = art.select_one("div.article-excerpt") or art.find("p")
                short_content = _clean_text(desc_el.get_text(" ", strip=True) if desc_el else "", max_len=220)
                topic, matched_tickers = classify_banking_relevance(title, short_content)
                if not topic:
                    continue

                img_el = art.find("img")
                img_url = ""
                if img_el:
                    img_url = (img_el.get("data-src") or img_el.get("src") or "").strip()
                    if not img_url.startswith(("http://", "https://")):
                        img_url = ""

                rows.append(
                    {
                        "public_date": pub_date_obj.isoformat(),
                        "published_at": f"{pub_date_obj.isoformat()}T00:00:00+00:00",
                        "title": title,
                        "short_content": short_content,
                        "image_url": img_url,
                        "source_name": "Dân trí",
                        "source_url": full_url,
                        "topic": topic,
                        "section_hint": section_hint,
                        "matched_tickers": matched_tickers,
                    }
                )

            if page_dates and max(page_dates) < cutoff_dt:
                stale_pages += 1
            else:
                stale_pages = 0
            if new_on_page == 0 or stale_pages >= 2:
                break
            time.sleep(0.15)

        logger.info("Dân trí backfill %s: collected=%d total", section_hint, len(rows))
    return rows


def backfill_news_archive(days: int = 90, save_snapshot: bool = True) -> pd.DataFrame:
    """Crawl 90-day archive across CafeF, VnExpress & Dân trí, merge with live RSS, deduplicate & save."""
    cutoff_dt = datetime.now(timezone.utc).date() - timedelta(days=days)
    session = requests.Session()
    session.headers.update(HTTP_HEADERS)

    archive_rows: List[Dict[str, Any]] = []
    archive_rows.extend(_crawl_cafef_archive(session, cutoff_dt))
    archive_rows.extend(_crawl_vnexpress_archive(session, cutoff_dt))
    archive_rows.extend(_crawl_dantri_archive(session, cutoff_dt))
    df_archive = pd.DataFrame(archive_rows)

    # Fetch live 10-feed RSS (VnEconomy, Vietstock, Tuổi Trẻ + fresh CafeF/VnExpress/Dân trí) without overwriting yet
    df_live = fetch_macro_banking_rss(save_snapshot=False)

    frames = [f for f in (df_live, df_archive) if not f.empty]
    if not frames:
        return df_live

    df_all = pd.concat(frames, ignore_index=True)
    # Re-validate all records cleanly & prefer entries with thumbnails and longer sapo
    valid_rows: List[Dict[str, Any]] = []
    for rec in df_all.to_dict(orient="records"):
        tp, tks = classify_banking_relevance(str(rec.get("title") or ""), str(rec.get("short_content") or ""))
        if not tp:
            continue
        rec["topic"] = tp
        rec["matched_tickers"] = tks
        valid_rows.append(rec)

    df_clean = pd.DataFrame(valid_rows)
    if df_clean.empty:
        return df_clean

    df_clean["_title_key"] = df_clean["title"].astype(str).str.strip().str.lower()
    df_clean["_rich"] = (
        df_clean["image_url"].astype(str).str.len().gt(0).astype(int) * 1000
        + df_clean["short_content"].astype(str).str.len()
    )
    df_clean = df_clean.sort_values(["public_date", "_rich"], ascending=[False, False])
    df_clean = df_clean.drop_duplicates(subset=["source_url"], keep="first")
    df_clean = df_clean.drop_duplicates(subset=["_title_key"], keep="first")
    df_clean = df_clean.drop(columns=["_title_key", "_rich"])

    keep_days = max(days, 180)
    dt_s = pd.to_datetime(df_clean["public_date"], errors="coerce")
    if dt_s.notna().any():
        win_cut = dt_s.max() - pd.Timedelta(days=keep_days)
        df_clean = df_clean[dt_s >= win_cut].copy()

    df_clean = df_clean.sort_values(["public_date", "published_at"], ascending=[False, False]).reset_index(drop=True)

    if save_snapshot:
        DATA_SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
        df_clean.to_parquet(RSS_SNAPSHOT_PATH, index=False)
        logger.info("Saved %d merged archive+RSS articles -> %s", len(df_clean), RSS_SNAPSHOT_PATH)

    return df_clean


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Backfill 90-day Banking & Macro News Archive")
    parser.add_argument("--days", type=int, default=90)
    args = parser.parse_args()
    df = backfill_news_archive(days=args.days, save_snapshot=True)
    print(f"ARCHIVE BACKFILL COMPLETE: {len(df)} total rows")
