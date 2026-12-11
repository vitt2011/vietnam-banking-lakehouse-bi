"""Macro & Banking RSS Ingestion + Enriched 27-Bank News Hub Snapshot Builder."""

from __future__ import annotations

import html
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

import pandas as pd
import requests

from stock_analysis.common.paths import DATA_LAKE_DIR, DATA_SNAPSHOT_DIR, setup_logger

logger = setup_logger("fetch_macro_banking_rss", "pipeline.log")

BRONZE_NEWS_PATH = DATA_LAKE_DIR / "01_bronze" / "02_unstructured" / "financial_news" / "banking_news_raw.jsonl"
RSS_SNAPSHOT_PATH = DATA_SNAPSHOT_DIR / "news_macro_rss.parquet"
HUB_SNAPSHOT_PATH = DATA_SNAPSHOT_DIR / "news_articles_hub.parquet"
DISCLOSURES_SNAPSHOT_PATH = DATA_SNAPSHOT_DIR / "disclosures_feed.parquet"

HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "application/rss+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
}

RSS_FEEDS: List[Tuple[str, str, str]] = [
    ("CafeF", "https://cafef.vn/tai-chinh-ngan-hang.rss", "Ngân hàng"),
    ("CafeF", "https://cafef.vn/vi-mo-dau-tu.rss", "Vĩ mô"),
    ("CafeF", "https://cafef.vn/thi-truong-chung-khoan.rss", "Chứng khoán"),
    ("VnEconomy", "https://vneconomy.vn/tai-chinh.rss", "Ngân hàng"),
    ("VnEconomy", "https://vneconomy.vn/chung-khoan.rss", "Chứng khoán"),
    ("Vietstock", "https://vietstock.vn/757/tai-chinh.rss", "Ngân hàng"),
    ("Vietstock", "https://vietstock.vn/830/chung-khoan.rss", "Chứng khoán"),
    ("VnExpress", "https://vnexpress.net/rss/kinh-doanh.rss", "Kinh doanh"),
    ("Dân trí", "https://dantri.com.vn/rss/kinh-doanh.rss", "Kinh doanh"),
    ("Tuổi Trẻ", "https://tuoitre.vn/rss/kinh-doanh.rss", "Kinh doanh"),
]

BANK_TICKER_RX = re.compile(
    r"\b(VCB|BID|CTG|TCB|MBB|VPB|ACB|HDB|STB|SHB|SSB|MSB|LPB|VIB|OCB|TPB|EIB|NAB|ABB|BAB|NVB|VAB|BVB|VBB|PGB|KLB|SGB)\b"
)

BANK_NAME_TO_TICKER: Dict[str, str] = {
    "vietcombank": "VCB",
    "ngân hàng ngoại thương": "VCB",
    "bidv": "BID",
    "vietinbank": "CTG",
    "ngân hàng công thương": "CTG",
    "techcombank": "TCB",
    "ngân hàng kỹ thương": "TCB",
    "mbbank": "MBB",
    "mb bank": "MBB",
    "ngân hàng quân đội": "MBB",
    "vpbank": "VPB",
    "ngân hàng thịnh vượng": "VPB",
    "ngân hàng việt nam thịnh vượng": "VPB",
    "ngân hàng á châu": "ACB",
    "hdbank": "HDB",
    "sacombank": "STB",
    "sài gòn - hà nội": "SHB",
    "ngân hàng sài gòn - hà nội": "SHB",
    "seabank": "SSB",
    "ngân hàng đông nam á": "SSB",
    "ngân hàng hàng hải": "MSB",
    "lpbank": "LPB",
    "ngân hàng lộc phát": "LPB",
    "ngân hàng liên việt": "LPB",
    "ngân hàng quốc tế": "VIB",
    "ngân hàng phương đông": "OCB",
    "tpbank": "TPB",
    "ngân hàng tiên phong": "TPB",
    "eximbank": "EIB",
    "ngân hàng xuất nhập khẩu": "EIB",
    "nam á bank": "NAB",
    "nam a bank": "NAB",
    "abbank": "ABB",
    "ngân hàng an bình": "ABB",
    "bắc á bank": "BAB",
    "bac a bank": "BAB",
    "ngân hàng bắc á": "BAB",
    "ngân hàng quốc dân": "NVB",
    "vietabank": "VAB",
    "ngân hàng việt á": "VAB",
    "bvbank": "BVB",
    "ngân hàng bản việt": "BVB",
    "vietbank": "VBB",
    "ngân hàng thương tín": "VBB",
    "pgbank": "PGB",
    "pg bank": "PGB",
    "ngân hàng thịnh vượng và phát triển": "PGB",
    "kienlongbank": "KLB",
    "ngân hàng kiên long": "KLB",
    "saigonbank": "SGB",
    "ngân hàng sài gòn công thương": "SGB",
}

TOPIC_KEYWORDS: List[Tuple[str, List[str]]] = [
    (
        "Lãi suất & NHNN",
        [
            "lãi suất", "nhnn", "ngân hàng nhà nước", "tái cấp vốn", "thị trường mở",
            "omo", "tín phiếu", "chính sách tiền tệ", "tiền gửi", "tiết kiệm",
            "huy động vốn", "biên lãi", "casa", "nim", "thanh khoản hệ thống", "liên ngân hàng",
        ],
    ),
    (
        "Tỷ giá & Vàng",
        [
            "tỷ giá", "usd/vnd", "đồng usd", "tỷ giá trung tâm", "dxy",
            "giá vàng", "vàng sjc", "vàng miếng", "vàng nhẫn", "vàng thế giới",
            "ngoại hối", "dự trữ ngoại hối", "fed", "cục dự trữ liên bang",
            "lợi suất trái phiếu mỹ", "đô la",
        ],
    ),
    (
        "Tín dụng & BĐS",
        [
            "tín dụng", "room tín dụng", "dư nợ", "cho vay", "giải ngân",
            "tăng trưởng tín dụng", "cho vay bất động sản", "nhà ở xã hội",
        ],
    ),
    (
        "Trái phiếu & Nợ xấu",
        [
            "trái phiếu doanh nghiệp", "tpdn", "trái phiếu ngân hàng", "nợ xấu",
            "trích lập dự phòng", "xử lý nợ", "tài sản đảm bảo", "basel",
            "an toàn vốn", "thông tư 11", "thông tư 41", "tái cơ cấu ngân hàng",
        ],
    ),
    (
        "Ngân hàng & Cổ phiếu",
        [
            "cổ phiếu ngân hàng", "nhóm ngân hàng", "ngành ngân hàng", "vnfin",
            "ngân hàng thương mại", "ngân hàng tmcp", "ceo ngân hàng", "chủ tịch ngân hàng",
            "lợi nhuận ngân hàng", "cổ tức ngân hàng", "tăng vốn ngân hàng", "ngân hàng số",
            "ngân hàng",
        ],
    ),
]

SOURCE_NORMALIZATION: Dict[str, str] = {
    "DTCK": "ĐTCK",
    "Đầu tư Chứng khoán": "ĐTCK",
    "VNE": "VnEconomy",
    "VnEconomy": "VnEconomy",
    "Báo đầu tư": "Báo Đầu tư",
    "Báo Đầu tư": "Báo Đầu tư",
    "FiinTrade": "FiinTrade",
    "NDH": "NDH",
    "CafeF": "CafeF",
    "HOSE": "HOSE",
    "HNX": "HNX",
    "Trí thức trẻ": "CafeF / TTT",
    "Vietnamnet": "VietNamNet",
    "Vietnamplus": "Vietnam+",
    "Người Lao động": "Người Lao Động",
    "NSTT": "Nhịp Sống Thị Trường",
    "BN": "Bnews",
    "TTVN": "Trí Thức Trẻ",
    "DDDN": "Diễn Đàn DN",
    "TBNH": "Thời Báo NH",
    "VNExpress": "VnExpress",
    "VNEPRESS": "VnExpress",
    "VnExpress": "VnExpress",
    "Vietstock": "Vietstock",
    "Dân trí": "Dân trí",
    "Tuổi Trẻ": "Tuổi Trẻ",
}

DOMAIN_SOURCE_MAP: List[Tuple[str, str]] = [
    ("hsx.vn", "HOSE"),
    ("hnx.vn", "HNX"),
    ("cafef.vn", "CafeF"),
    ("vneconomy.vn", "VnEconomy"),
    ("tinnhanhchungkhoan.vn", "ĐTCK"),
    ("baodautu.vn", "Báo Đầu tư"),
    ("vnexpress.net", "VnExpress"),
    ("vietstock.vn", "Vietstock"),
    ("ndh.vn", "NDH"),
    ("vietnamnet.vn", "VietNamNet"),
    ("dantri.com.vn", "Dân trí"),
    ("tuoitre.vn", "Tuổi Trẻ"),
    ("nld.com.vn", "Người Lao Động"),
    ("bnews.vn", "Bnews"),
]

AUTO_BOT_CATEGORIES = {"TSIG7", "TSIG8", "TSIG9", "TSIG10", "TSIG11"}


def _clean_text(raw: Optional[str], max_len: int = 220) -> str:
    if not raw:
        return ""
    txt = html.unescape(str(raw))
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    if len(txt) <= max_len:
        return txt
    cut = txt[:max_len].rsplit(" ", 1)[0].strip()
    return (cut or txt[:max_len]).rstrip(".,;:") + "..."


def _normalize_source_name(raw_src: Optional[str], url: Optional[str], is_official: bool) -> str:
    src = (raw_src or "").strip()
    if src in SOURCE_NORMALIZATION:
        return SOURCE_NORMALIZATION[src]
    if src and src.upper() not in ("UNKNOWN", "NAN", "NONE", "VIETCAP"):
        return src
    if url:
        host = urlparse(str(url)).netloc.lower()
        for dom, label in DOMAIN_SOURCE_MAP:
            if dom in host:
                return label
    return "Công bố NH" if is_official else "Báo chí"


def _extract_image_from_item(item: ET.Element, desc_raw: str) -> str:
    enc = item.find("enclosure")
    if enc is not None and enc.attrib.get("url"):
        u = html.unescape(enc.attrib["url"].strip())
        if u.startswith(("http://", "https://")):
            return u
    for child in item:
        tag = child.tag.lower()
        if tag.endswith("content") or tag.endswith("thumbnail"):
            u = html.unescape((child.attrib.get("url") or "").strip())
            if u.startswith(("http://", "https://")):
                return u
    m = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', desc_raw or "", re.IGNORECASE)
    if m:
        u = html.unescape(m.group(1).strip())
        if u.startswith(("http://", "https://")):
            return u
    return ""


def _parse_pub_date(raw_dt: Optional[str]) -> Tuple[str, str]:
    if not raw_dt:
        now = datetime.now(timezone.utc)
        return now.isoformat(), now.strftime("%Y-%m-%d")
    txt = raw_dt.strip()
    try:
        dt = parsedate_to_datetime(txt)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.isoformat(), dt.strftime("%Y-%m-%d")
    except Exception:
        pass
    try:
        dt = datetime.fromisoformat(txt.replace("Z", "+00:00"))
        return dt.isoformat(), dt.strftime("%Y-%m-%d")
    except Exception:
        now = datetime.now(timezone.utc)
        return now.isoformat(), now.strftime("%Y-%m-%d")


def classify_banking_relevance(title: str, short_content: str) -> Tuple[Optional[str], str]:
    """Return (topic, matched_tickers_csv). Returns (None, '') if off-topic."""
    raw_combined = f"{title or ''} {short_content or ''}"
    tickers = set(BANK_TICKER_RX.findall(raw_combined))
    low = raw_combined.lower()
    for name_kw, tk in BANK_NAME_TO_TICKER.items():
        if name_kw in low:
            tickers.add(tk)
    tickers_csv = ",".join(sorted(tickers))

    for topic_name, kw_list in TOPIC_KEYWORDS:
        if any(kw in low for kw in kw_list):
            return topic_name, tickers_csv

    if tickers_csv:
        return "Ngân hàng & Cổ phiếu", tickers_csv
    return None, ""


def fetch_macro_banking_rss(save_snapshot: bool = True) -> pd.DataFrame:
    """Fetch live RSS feeds, filter strictly for banking/monetary relevance, and save Parquet."""
    records: List[Dict[str, Any]] = []
    session = requests.Session()
    session.headers.update(HTTP_HEADERS)

    for source_name, feed_url, section_hint in RSS_FEEDS:
        try:
            resp = session.get(feed_url, timeout=10)
            if resp.status_code != 200 or not resp.content:
                logger.warning("RSS non-200 (%s) from %s", resp.status_code, feed_url)
                continue
            root = ET.fromstring(resp.content)
            items = root.findall(".//item")
            kept = 0
            for item in items:
                title = _clean_text(item.findtext("title"), max_len=240)
                link = (item.findtext("link") or "").strip()
                desc_raw = item.findtext("description") or ""
                short_content = _clean_text(desc_raw, max_len=220)
                if not title or not link.startswith(("http://", "https://")):
                    continue

                topic, matched_tickers = classify_banking_relevance(title, short_content)
                if not topic:
                    continue

                img_url = _extract_image_from_item(item, desc_raw)
                pub_iso, pub_date = _parse_pub_date(item.findtext("pubDate"))

                records.append(
                    {
                        "public_date": pub_date,
                        "published_at": pub_iso,
                        "title": title,
                        "short_content": short_content,
                        "image_url": img_url,
                        "source_name": source_name,
                        "source_url": link,
                        "topic": topic,
                        "section_hint": section_hint,
                        "matched_tickers": matched_tickers,
                    }
                )
                kept += 1
            logger.info("RSS %s (%s): %d/%d items relevant", source_name, section_hint, kept, len(items))
        except Exception as exc:
            logger.warning("RSS fetch failed for %s (%s): %s", source_name, feed_url, exc)

    df_new = pd.DataFrame(records)
    if RSS_SNAPSHOT_PATH.exists():
        try:
            df_old = pd.read_parquet(RSS_SNAPSHOT_PATH)
        except Exception:
            df_old = pd.DataFrame()
    else:
        df_old = pd.DataFrame()

    # Re-validate existing cached rows through updated banking/macro classifier so stale false-positives are purged
    if not df_old.empty:
        re_topics: List[Optional[str]] = []
        re_tickers: List[str] = []
        for _, r in df_old.iterrows():
            tp, tks = classify_banking_relevance(str(r.get("title") or ""), str(r.get("short_content") or ""))
            re_topics.append(tp)
            re_tickers.append(tks)
        df_old = df_old.copy()
        df_old["topic"] = re_topics
        df_old["matched_tickers"] = re_tickers
        df_old = df_old[df_old["topic"].notna()].reset_index(drop=True)

    if not df_new.empty or not df_old.empty:
        df_all = pd.concat([df_new, df_old], ignore_index=True)
        df_all["_title_key"] = df_all["title"].astype(str).str.strip().str.lower()
        df_all = df_all.drop_duplicates(subset=["source_url"], keep="first")
        df_all = df_all.drop_duplicates(subset=["_title_key"], keep="first").drop(columns=["_title_key"])

        # Keep rolling 180-day window of RSS items
        dt_s = pd.to_datetime(df_all["public_date"], errors="coerce")
        if dt_s.notna().any():
            cutoff = dt_s.max() - pd.Timedelta(days=180)
            df_all = df_all[dt_s >= cutoff].copy()

        df_all = df_all.sort_values(["public_date", "published_at"], ascending=[False, False]).reset_index(drop=True)
    else:
        df_all = pd.DataFrame(
            columns=[
                "public_date", "published_at", "title", "short_content",
                "image_url", "source_name", "source_url", "topic",
                "section_hint", "matched_tickers",
            ]
        )

    if save_snapshot:
        DATA_SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
        df_all.to_parquet(RSS_SNAPSHOT_PATH, index=False)
        logger.info("Saved %d macro/banking RSS articles -> %s", len(df_all), RSS_SNAPSHOT_PATH)
    return df_all


def build_news_articles_hub_snapshot(save_snapshot: bool = True) -> pd.DataFrame:
    """Enrich disclosures_feed.parquet with thumbnails, short sapo & normalized sources from Bronze JSONL."""
    from stock_analysis.sql_serving_loader.load_corporate_disclosures import CATEGORY_MAP

    df_disc = pd.read_parquet(DISCLOSURES_SNAPSHOT_PATH) if DISCLOSURES_SNAPSHOT_PATH.exists() else pd.DataFrame()
    dim_path = DATA_SNAPSHOT_DIR / "dim_bank.parquet"
    dim = pd.read_parquet(dim_path) if dim_path.exists() else pd.DataFrame()
    bank_meta = (
        dim.set_index("ticker")[["short_name", "tier_group"]].to_dict(orient="index")
        if not dim.empty
        else {}
    )

    by_url: Dict[str, Dict[str, Any]] = {}
    by_tk_title: Dict[Tuple[str, str], Dict[str, Any]] = {}
    raw_press_rows: List[Dict[str, Any]] = []

    if BRONZE_NEWS_PATH.exists():
        with BRONZE_NEWS_PATH.open("r", encoding="utf-8") as f:
            for line in f:
                try:
                    obj = json.loads(line)
                except Exception:
                    continue
                tk = str(obj.get("ticker") or obj.get("_target_ticker") or "").strip().upper()
                title = _clean_text(obj.get("newsTitle"), max_len=260)
                if not tk or not title:
                    continue
                pub_date = str(obj.get("publicDate") or "")[:10]
                img = str(obj.get("newsImageUrl") or obj.get("newsSmallImageUrl") or "").strip()
                if not img.startswith(("http://", "https://")):
                    img = ""
                short_c = _clean_text(obj.get("newsShortContent"), max_len=220)
                link = str(obj.get("newsSourceLink") or "").strip()
                if not link.startswith(("http://", "https://")):
                    link = ""
                cat_code = str(obj.get("newsCategoryCode") or "OAct").strip()
                raw_src = str(obj.get("newsSource") or "").strip()
                is_off = (raw_src.upper() in ("HOSE", "HNX", "UBCKNN")) or (
                    cat_code in ("BOD", "AGM", "IndTr", "OIss", "ManaC", "EAnno")
                )
                src_norm = _normalize_source_name(raw_src, link, is_off)
                info = {
                    "image_url": img,
                    "short_content": short_c,
                    "source_name": src_norm,
                    "source_url": link,
                    "category_code": cat_code,
                    "category_name": CATEGORY_MAP.get(cat_code, "Thông tin Doanh nghiệp & Thị trường"),
                    "is_official": is_off,
                }
                if link:
                    by_url[link] = info
                by_tk_title[(tk, title.lower())] = info

                # Keep press journalism (exclude auto-bot TSIG signals and exchange filings) from >= 2023
                if (
                    pub_date >= "2023-01-01"
                    and cat_code not in AUTO_BOT_CATEGORIES
                    and not is_off
                    and src_norm not in ("HOSE", "HNX", "FiinTrade", "Công bố NH")
                ):
                    b_inf = bank_meta.get(tk, {})
                    raw_press_rows.append(
                        {
                            "public_date": pub_date,
                            "ticker": tk,
                            "short_name": b_inf.get("short_name", tk),
                            "tier_group": b_inf.get("tier_group", ""),
                            "source_name": src_norm,
                            "source_url": link,
                            "title": title,
                            "short_content": short_c,
                            "image_url": img,
                            "category_name": info["category_name"],
                            "attachment_pdf_url": None,
                            "has_attachment_pdf": False,
                            "is_official_disclosure": False,
                            "stream_type": "press",
                        }
                    )

    hub_rows: List[Dict[str, Any]] = []
    if not df_disc.empty:
        for _, r in df_disc.iterrows():
            tk = str(r.get("ticker") or "").strip().upper()
            title = _clean_text(r.get("title"), max_len=260)
            url = str(r.get("source_url") or "").strip()
            if not url.startswith(("http://", "https://")):
                url = ""
            cat_code = str(r.get("category_code") or "").strip()
            if cat_code in AUTO_BOT_CATEGORIES:
                continue

            match = (by_url.get(url) if url else None) or by_tk_title.get((tk, title.lower()), {})
            pdf_url = r.get("attachment_pdf_url")
            has_pdf = bool(r.get("has_attachment_pdf")) and isinstance(pdf_url, str) and pdf_url.startswith("http")
            is_off = bool(r.get("is_official_disclosure"))
            raw_src = str(r.get("source_type") or "").strip()
            src_norm = _normalize_source_name(raw_src, url, is_off)
            if src_norm in ("Công bố NH", "Báo chí") and match.get("source_name"):
                src_norm = match["source_name"]

            stream_type = (
                "press"
                if (not is_off and not has_pdf and src_norm not in ("HOSE", "HNX", "FiinTrade", "Công bố NH"))
                else "disclosure"
            )
            hub_rows.append(
                {
                    "public_date": str(r.get("full_date") or "")[:10],
                    "ticker": tk,
                    "short_name": str(r.get("short_name") or tk),
                    "tier_group": str(r.get("tier_group") or ""),
                    "source_name": src_norm,
                    "source_url": url or match.get("source_url") or (str(pdf_url) if has_pdf else ""),
                    "title": title,
                    "short_content": match.get("short_content") or "",
                    "image_url": match.get("image_url") or "",
                    "category_name": str(r.get("category_name") or match.get("category_name") or "Thông tin Doanh nghiệp"),
                    "attachment_pdf_url": str(pdf_url) if has_pdf else None,
                    "has_attachment_pdf": has_pdf,
                    "is_official_disclosure": is_off,
                    "stream_type": stream_type,
                }
            )

    df_hub = pd.DataFrame(hub_rows + raw_press_rows)
    if not df_hub.empty:
        df_hub["_tkey"] = df_hub["title"].astype(str).str.strip().str.lower()
        # Prefer rows with image_url or short_content when deduplicating
        df_hub["_rich"] = (
            df_hub["image_url"].astype(str).str.len().gt(0).astype(int) * 2
            + df_hub["short_content"].astype(str).str.len().gt(0).astype(int)
        )
        df_hub = df_hub.sort_values(["public_date", "_rich"], ascending=[False, False])
        df_hub = df_hub.drop_duplicates(subset=["ticker", "_tkey"], keep="first")
        df_hub = df_hub.drop(columns=["_tkey", "_rich"]).sort_values("public_date", ascending=False).reset_index(drop=True)

    if save_snapshot:
        DATA_SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
        df_hub.to_parquet(HUB_SNAPSHOT_PATH, index=False)
        logger.info("Saved %d enriched hub records -> %s", len(df_hub), HUB_SNAPSHOT_PATH)
    return df_hub


def run_news_hub_refresh() -> Dict[str, int]:
    """Refresh both live Macro/Banking RSS and enriched 27-bank News Hub snapshots."""
    df_rss = fetch_macro_banking_rss(save_snapshot=True)
    df_hub = build_news_articles_hub_snapshot(save_snapshot=True)
    return {"macro_rss": len(df_rss), "hub_articles": len(df_hub)}


if __name__ == "__main__":
    res = run_news_hub_refresh()
    print(f"NEWS HUB REFRESH COMPLETE: {res}")
