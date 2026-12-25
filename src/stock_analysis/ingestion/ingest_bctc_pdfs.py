"""Automated BCTC & Variance Explanation PDF Crawler into Bronze DataLake.

Sources:
  1. Vietstock Document API (finance.vietstock.vn/data/getdocument) for full
     consolidated BCTC PDFs across all 27 Vietnamese listed banks (handles both
     direct .pdf and .zip archives containing PDFs).
  2. PostgreSQL mart_sentiment.fact_media_sentiment_daily (FiinGroup links) for
     official Q3/2026 LNST variance explanation PDFs (Công văn giải trình).
"""

from __future__ import annotations

import hashlib
import io
import json
import re
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pymupdf
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from stock_analysis.common.paths import (
    BRONZE_PDF_DIR,
    get_db_connection,
    load_bank_registry,
    setup_logger,
)

logger = setup_logger("ingest_bctc_pdfs")

VIETSTOCK_INIT_URL = "https://finance.vietstock.vn/VCB/tai-tai-lieu.htm?doctype=1"
VIETSTOCK_API_URL = "https://finance.vietstock.vn/data/getdocument"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8",
}


def _create_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(HEADERS)
    retries = Retry(
        total=4,
        backoff_factor=1.0,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "POST"],
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retries)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def _fetch_vietstock_token(session: requests.Session) -> str:
    resp = session.get(VIETSTOCK_INIT_URL, timeout=15)
    resp.raise_for_status()
    m = re.search(r'__RequestVerificationToken[^>]*value=([^\s"\'<>]+)', resp.text)
    if not m:
        raise RuntimeError("Could not extract __RequestVerificationToken from Vietstock")
    return m.group(1)


def _normalize_url(url: str) -> str:
    return url.strip().replace(" ", "%20")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _inspect_pdf(path: Path) -> Dict[str, Any]:
    doc = pymupdf.open(str(path))
    try:
        page_count = len(doc)
        first5_chars = sum(len(doc[i].get_text().strip()) for i in range(min(5, page_count)))
        text_pages = sum(1 for i in range(page_count) if len(doc[i].get_text().strip()) >= 80)
        is_scanned = (text_pages / page_count) < 0.70 if page_count > 0 else True
        return {
            "page_count": page_count,
            "file_size_kb": round(path.stat().st_size / 1024, 1),
            "first5p_chars": first5_chars,
            "text_pages": text_pages,
            "is_scanned": is_scanned,
        }
    finally:
        doc.close()


def _select_vietstock_doc(items: List[Dict[str, Any]], period: str) -> Optional[Dict[str, Any]]:
    """Select the best consolidated financial statement document for any YYYYQ[1-4], YYYYH1, or YYYYFY period."""
    m_q = re.match(r"^(\d{4})Q([1-4])$", period)
    m_h = re.match(r"^(\d{4})H1$", period)
    m_f = re.match(r"^(\d{4})FY$", period)
    if m_q:
        yr_str, q_num = m_q.group(1), int(m_q.group(2))
    elif m_h:
        yr_str, q_num = m_h.group(1), 2
    elif m_f:
        yr_str, q_num = m_f.group(1), 4
    else:
        return None

    candidates: List[Tuple[int, Dict[str, Any]]] = []
    for it in items:
        title = str(it.get("Title") or "").strip()
        url = str(it.get("Url") or "").strip()
        tl = title.lower()
        ul = url.lower()
        if not url:
            continue
        # Exclude parent-only, English, and pure notices
        if any(bad in tl for bad in ("công ty mẹ", "english", "tiếng anh", "gia hạn", "lựa chọn")):
            continue
        if any(bad in ul for bad in ("congtyme", "_en_", "/en/")):
            continue
        if yr_str not in tl:
            continue

        matched = False
        period_bonus = 0
        if q_num == 1:
            if "quý 1" in tl or "quy 1" in tl or f"q1" in ul:
                matched = True
        elif q_num == 2:
            if ("6 tháng" in tl or "bán niên" in tl) and "soát xét" in tl:
                matched = True
                period_bonus = 40  # Prefer reviewed H1 over unreviewed Q2
            elif "6 tháng" in tl or "bán niên" in tl or "quý 2" in tl or "quy 2" in tl or "q2" in ul:
                matched = True
        elif q_num == 3:
            if "quý 3" in tl or "quy 3" in tl or "q3" in ul:
                matched = True
        elif q_num == 4:
            if "kiểm toán" in tl and "6 tháng" not in tl and "bán niên" not in tl and "quý" not in tl:
                matched = True
                period_bonus = 45  # Prefer audited annual FY report over unreviewed Q4
            elif "quý 4" in tl or "quy 4" in tl or "q4" in ul:
                matched = True
        if not matched:
            continue

        score = period_bonus
        if "hợp nhất" in tl or "hopnhat" in ul:
            score += 50
        if "thuyết minh" in tl or "tmbctc" in ul or "đính chính" in tl or "dieuchinh" in ul:
            # Strongly prefer full BCTC (.pdf or .zip) over standalone notes/correction memos
            score -= 30
        else:
            score += 30
        if ul.split("?")[0].endswith(".pdf"):
            score += 10
        candidates.append((score, it))

    if not candidates:
        return None
    candidates.sort(key=lambda x: x[0], reverse=True)
    return candidates[0][1]


def _extract_pdf_from_zip(raw_bytes: bytes, dest_path: Path) -> Tuple[bool, str]:
    """Extract consolidated/notes PDF(s) from a Vietstock .zip archive into dest_path."""
    with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
        pdf_names = [
            n for n in zf.namelist()
            if n.lower().endswith(".pdf") and not n.startswith("__MACOSX")
        ]
        if not pdf_names:
            return False, f"Zip contains no PDF files: {zf.namelist()}"

        # Filter out parent-only or English PDFs if consolidated/VN exists
        filtered = [
            n for n in pdf_names
            if not any(
                b in n.lower()
                for b in (
                    "congtyme", "cong ty me", "rieng",
                    "_en", "-en", "en_", "english",
                    "tieng_anh", "tieng-anh", "tieng anh",
                    "-ta-", "_ta_", "-ta.", "_ta.",
                )
            )
        ]
        chosen = filtered if filtered else pdf_names

        if len(chosen) == 1:
            data = zf.read(chosen[0])
            if data[:4] != b"%PDF":
                return False, f"Entry {chosen[0]} is not valid PDF"
            dest_path.write_bytes(data)
            return True, f"extracted_single:{chosen[0]}"

        # Multiple PDFs (e.g., main statements + notes TMBCTC): merge cleanly in order
        # Put main BCTC before TMBCTC/notes
        chosen.sort(key=lambda n: (1 if ("tm" in n.lower() or "thuyet" in n.lower()) else 0, n.lower()))
        merged = pymupdf.open()
        kept_names = []
        try:
            for name in chosen:
                data = zf.read(name)
                if data[:4] != b"%PDF":
                    continue
                sub = pymupdf.open(stream=data, filetype="pdf")
                merged.insert_pdf(sub)
                sub.close()
                kept_names.append(name)
            if len(merged) == 0:
                return False, "No valid PDF entries inside zip"
            merged.save(str(dest_path))
        finally:
            merged.close()
        return True, f"merged_{len(kept_names)}:{'+'.join(kept_names)}"


def _download_pdf(
    session: requests.Session,
    url: str,
    dest_path: Path,
    referer: str = "https://finance.vietstock.vn/",
) -> Tuple[bool, str]:
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    clean_url = _normalize_url(url)
    resp = session.get(clean_url, headers={"Referer": referer}, timeout=45)
    if resp.status_code != 200:
        return False, f"HTTP {resp.status_code}"

    content = resp.content
    if content[:4] == b"%PDF":
        dest_path.write_bytes(content)
        return True, "direct_pdf"

    # Handle .zip archives from Vietstock
    is_zip = content[:2] == b"PK" or clean_url.split("?")[0].lower().endswith(".zip")
    if is_zip:
        return _extract_pdf_from_zip(content, dest_path)

    return False, f"Unsupported payload (first 16 bytes={content[:16]!r})"


def _query_giai_trinh_links(tickers: List[str]) -> Dict[str, Dict[str, Any]]:
    """Query latest Q3/2026 LNST variance explanation PDFs from PostgreSQL."""
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT b.ticker, m.date_sk, m.title, m.attachment_pdf_url
            FROM mart_sentiment.fact_media_sentiment_daily m
            JOIN master_data.dim_bank b ON m.bank_sk = b.bank_sk
            WHERE b.ticker = ANY(%s)
              AND m.attachment_pdf_url ILIKE '%%.pdf%%'
              AND m.date_sk >= 20261001
              AND (m.title ILIKE '%%giải trình%%' OR m.attachment_pdf_url ILIKE '%%giaitrinh%%')
            ORDER BY b.ticker,
                     CASE WHEN m.title ILIKE '%%hợp nhất%%' OR m.title ILIKE '%%hn%%' THEN 0 ELSE 1 END,
                     m.date_sk DESC
            """,
            (tickers,),
        )
        result: Dict[str, Dict[str, Any]] = {}
        for ticker, date_sk, title, url in cur.fetchall():
            if ticker not in result:
                result[ticker] = {
                    "date_sk": int(date_sk),
                    "title": str(title).strip(),
                    "url": str(url).strip(),
                }
        return result
    finally:
        conn.close()


def run_ingest(
    tickers: Optional[List[str]] = None,
    periods: Optional[List[str]] = None,
    include_giai_trinh: bool = True,
    force: bool = False,
) -> Dict[str, Any]:
    """Download BCTC PDFs (Vietstock) and Q3 variance explanation PDFs (FiinGroup) into Bronze."""
    registry = load_bank_registry()
    all_tickers = [b["ticker"] for b in registry]
    target_tickers = [t.upper() for t in tickers] if tickers else all_tickers
    target_periods = periods or ["2026Q3", "2026H1"]

    BRONZE_PDF_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = BRONZE_PDF_DIR / "manifest.json"
    existing_manifest: Dict[str, Any] = {}
    if manifest_path.exists():
        try:
            existing_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            existing_manifest = {}

    records_by_key: Dict[str, Dict[str, Any]] = {
        f"{r['ticker']}_{r['period']}_{r['doc_type']}": r
        for r in existing_manifest.get("documents", [])
    }

    session = _create_session()
    token = _fetch_vietstock_token(session)
    want_gt = include_giai_trinh and ("2026Q3" in target_periods)
    giai_trinh_map = _query_giai_trinh_links(target_tickers) if want_gt else {}

    def _doc_type_for_period(p: str) -> str:
        if p == "2026H1":
            return "BCTC_6T_SOATXET"
        if p.endswith("FY"):
            return "BCTC_NAM_KIEMTOAN"
        m = re.match(r"^\d{4}Q([1-4])$", p)
        if m:
            return f"BCTC_Q{m.group(1)}"
        return f"BCTC_{p}"

    failures: List[Dict[str, Any]] = []

    for idx, ticker in enumerate(target_tickers, start=1):
        logger.info("[%d/%d] Fetching document list for %s...", idx, len(target_tickers), ticker)
        items: List[Dict[str, Any]] = []
        seen_urls = set()
        api_failed = False
        for pg in (1, 2, 3):
            rp = session.post(
                VIETSTOCK_API_URL,
                data={"code": ticker, "page": pg, "type": 1, "__RequestVerificationToken": token},
                headers={
                    "Referer": f"https://finance.vietstock.vn/{ticker}/tai-tai-lieu.htm?doctype=1",
                    "X-Requested-With": "XMLHttpRequest",
                },
                timeout=15,
            )
            if rp.status_code != 200:
                if pg == 1:
                    logger.error("Vietstock API returned HTTP %s for %s", rp.status_code, ticker)
                    failures.append({"ticker": ticker, "period": "API", "error": f"HTTP {rp.status_code}"})
                    api_failed = True
                break
            page_items = rp.json()
            if not isinstance(page_items, list) or not page_items:
                break
            for it in page_items:
                u = str(it.get("Url") or "").strip()
                if u and u not in seen_urls:
                    seen_urls.add(u)
                    items.append(it)
            time.sleep(0.15)
        if api_failed:
            continue

        tasks: List[Tuple[str, str, str, str, str]] = []
        for period in target_periods:
            doc_type = _doc_type_for_period(period)
            doc = _select_vietstock_doc(items, period)
            if not doc:
                failures.append({"ticker": ticker, "period": period, "doc_type": doc_type, "error": "Not found on Vietstock"})
                logger.warning("Missing %s %s on Vietstock", ticker, period)
                continue
            tasks.append((period, doc_type, str(doc.get("Title") or "").strip(), str(doc.get("Url") or "").strip(), "https://finance.vietstock.vn/"))

        if want_gt and ticker in giai_trinh_map:
            gt = giai_trinh_map[ticker]
            tasks.append(("2026Q3", "GIAI_TRINH_Q3", gt["title"], gt["url"], "https://cmsv6.fiingroup.vn/"))

        for period, doc_type, title, url, referer in tasks:
            key = f"{ticker}_{period}_{doc_type}"
            dest_path = BRONZE_PDF_DIR / period / f"{ticker}_{period}_{doc_type}.pdf"

            if not force and dest_path.exists() and dest_path.stat().st_size > 1024:
                try:
                    info = _inspect_pdf(dest_path)
                    sha = _sha256_file(dest_path)
                    records_by_key[key] = {
                        "ticker": ticker,
                        "period": period,
                        "doc_type": doc_type,
                        "title": title,
                        "source_pdf_url": _normalize_url(url),
                        "local_path": str(dest_path),
                        "sha256": sha,
                        "ingest_method": records_by_key.get(key, {}).get("ingest_method", "cached"),
                        "ingested_at": records_by_key.get(key, {}).get("ingested_at", datetime.now(timezone.utc).isoformat()),
                        **info,
                    }
                    continue
                except Exception:
                    pass

            ok, method = _download_pdf(session, url, dest_path, referer=referer)
            if not ok:
                logger.error("Failed download %s: %s", key, method)
                failures.append({"ticker": ticker, "period": period, "doc_type": doc_type, "url": url, "error": method})
                continue

            try:
                info = _inspect_pdf(dest_path)
                sha = _sha256_file(dest_path)
            except Exception as exc:
                logger.error("Corrupted PDF %s: %s", dest_path, exc)
                dest_path.unlink(missing_ok=True)
                failures.append({"ticker": ticker, "period": period, "doc_type": doc_type, "url": url, "error": f"PyMuPDF error: {exc}"})
                continue

            records_by_key[key] = {
                "ticker": ticker,
                "period": period,
                "doc_type": doc_type,
                "title": title,
                "source_pdf_url": _normalize_url(url),
                "local_path": str(dest_path),
                "sha256": sha,
                "ingest_method": method,
                "ingested_at": datetime.now(timezone.utc).isoformat(),
                **info,
            }
            logger.info(
                "  Saved %s | %d pages | %.1f KB | %s (%s)",
                key,
                info["page_count"],
                info["file_size_kb"],
                "SCANNED" if info["is_scanned"] else "TEXT",
                method,
            )
            time.sleep(0.25)

    docs_list = sorted(records_by_key.values(), key=lambda x: (x["period"], x["doc_type"], x["ticker"]))
    manifest = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "total_documents": len(docs_list),
        "failures": failures,
        "documents": docs_list,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("Manifest saved: %d documents, %d failures -> %s", len(docs_list), len(failures), manifest_path)
    return manifest
