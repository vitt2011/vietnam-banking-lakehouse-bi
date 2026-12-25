"""Smart PDF Router & Gemini Multimodal Extraction (Bronze -> Silver).

Handles both Text PDFs (selective page slicing by Vietnamese financial note
keywords with page-number remapping) and Scanned PDFs (full upload via Gemini
Files API resumable upload + strict JSON responseSchema + automatic cleanup).
"""

from __future__ import annotations

import base64
import json
import os
import re
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pymupdf
import requests

from stock_analysis.common.paths import (
    BRONZE_PDF_DIR,
    SILVER_PDF_DIR,
    load_project_env,
    setup_logger,
)

logger = setup_logger("extract_pdf_gemini")

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
GEMINI_UPLOAD_URL = "https://generativelanguage.googleapis.com/upload/v1beta/files"

NOTE_KEYWORDS = [
    "phân loại nợ",
    "chất lượng nợ",
    "nhóm 2",
    "nợ cần chú ý",
    "nợ nghi ngờ",
    "lãi và phí phải thu",
    "chứng khoán đầu tư",
    "tổ chức kinh tế trong nước",
    "trái phiếu doanh nghiệp",
    "theo ngành",
    "kinh doanh bất động sản",
    "an toàn vốn",
    "car",
    "ý kiến kiểm toán",
    "báo cáo soát xét",
    "kiểm toán độc lập",
    "cho vay khách hàng",
    "bảng cân đối kế toán",
]

# Strict Gemini responseSchema for BCTC financial statements / notes
BCTC_RESPONSE_SCHEMA: Dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "reported_unit": {
            "type": "STRING",
            "enum": ["VND", "THOUSAND_VND", "MILLION_VND", "BILLION_VND", "UNKNOWN"],
        },
        "unit_quote": {"type": "STRING", "nullable": True},
        "report_scope": {
            "type": "STRING",
            "enum": ["CONSOLIDATED", "STANDALONE", "UNKNOWN"],
        },
        "loan_quality_tt11": {
            "type": "OBJECT",
            "properties": {
                "group_1_standard": {"type": "NUMBER", "nullable": True},
                "group_2_special_mention": {"type": "NUMBER", "nullable": True},
                "group_3_substandard": {"type": "NUMBER", "nullable": True},
                "group_4_doubtful": {"type": "NUMBER", "nullable": True},
                "group_5_loss": {"type": "NUMBER", "nullable": True},
                "total_customer_loans_classified": {"type": "NUMBER", "nullable": True},
                "page_number": {"type": "INTEGER", "nullable": True},
                "verbatim_quote": {"type": "STRING", "nullable": True},
            },
        },
        "accrued_interest_receivable": {
            "type": "OBJECT",
            "properties": {
                "value": {"type": "NUMBER", "nullable": True},
                "page_number": {"type": "INTEGER", "nullable": True},
                "verbatim_quote": {"type": "STRING", "nullable": True},
            },
        },
        "corporate_bonds": {
            "type": "OBJECT",
            "properties": {
                "total_corporate_bonds": {"type": "NUMBER", "nullable": True},
                "corporate_bonds_provision": {"type": "NUMBER", "nullable": True},
                "page_number": {"type": "INTEGER", "nullable": True},
                "verbatim_quote": {"type": "STRING", "nullable": True},
            },
        },
        "real_estate_lending": {
            "type": "OBJECT",
            "properties": {
                "real_estate_loans": {"type": "NUMBER", "nullable": True},
                "construction_loans": {"type": "NUMBER", "nullable": True},
                "total_loans_by_sector": {"type": "NUMBER", "nullable": True},
                "page_number": {"type": "INTEGER", "nullable": True},
                "verbatim_quote": {"type": "STRING", "nullable": True},
            },
        },
        "capital_adequacy_car": {
            "type": "OBJECT",
            "properties": {
                "car_consolidated_pct": {"type": "NUMBER", "nullable": True},
                "car_tier1_pct": {"type": "NUMBER", "nullable": True},
                "page_number": {"type": "INTEGER", "nullable": True},
                "verbatim_quote": {"type": "STRING", "nullable": True},
            },
        },
        "auditor_info": {
            "type": "OBJECT",
            "properties": {
                "auditor_firm": {"type": "STRING", "nullable": True},
                "opinion_type": {
                    "type": "STRING",
                    "enum": [
                        "UNQUALIFIED",
                        "EMPHASIS_OF_MATTER",
                        "QUALIFIED",
                        "NOT_AUDITED_QUARTERLY",
                        "UNKNOWN",
                    ],
                },
                "emphasis_summary": {"type": "STRING", "nullable": True},
                "page_number": {"type": "INTEGER", "nullable": True},
                "verbatim_quote": {"type": "STRING", "nullable": True},
            },
        },
    },
    "required": [
        "reported_unit",
        "report_scope",
        "loan_quality_tt11",
        "accrued_interest_receivable",
        "corporate_bonds",
        "real_estate_lending",
        "capital_adequacy_car",
        "auditor_info",
    ],
}

GIAI_TRINH_RESPONSE_SCHEMA: Dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "lnst_yoy_direction": {
            "type": "STRING",
            "enum": ["INCREASE", "DECREASE", "FLAT", "UNKNOWN"],
        },
        "lnst_change_pct": {"type": "NUMBER", "nullable": True},
        "key_reasons": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
        "page_number": {"type": "INTEGER", "nullable": True},
        "verbatim_quote": {"type": "STRING", "nullable": True},
    },
    "required": ["lnst_yoy_direction", "key_reasons"],
}


def _build_bctc_prompt(ticker: str, period: str, doc_type: str, page_map_note: str) -> str:
    return f"""Bạn là chuyên gia kiểm toán ngân hàng Việt Nam. Hãy đọc file PDF Báo cáo tài chính của ngân hàng {ticker} (kỳ {period}, loại {doc_type}) và trích xuất CHÍNH XÁC các chỉ tiêu HỢP NHẤT tại CỘT SỐ CUỐI KỲ (Closing Balance — KHÔNG lấy số đầu năm).

QUY TẮC NGHIÊM NGẶT (ANTI-HALLUCINATION):
1. Chỉ trích xuất số liệu thật xuất hiện rõ ràng trong file PDF. Nếu một chỉ tiêu KHÔNG được thuyết minh trong file này, BẮT BUỘC trả về null — tuyệt đối KHÔNG ước lượng hay tự bịa.
2. Ghi đúng số nguyên bản như in trên bảng theo `reported_unit` (ví dụ bảng ghi "Đơn vị tính: Triệu đồng" thì chọn `MILLION_VND` và giữ nguyên số triệu đồng trên bảng; "Tỷ đồng" -> `BILLION_VND`; "Nghìn đồng" -> `THOUSAND_VND`; "Đồng" -> `VND`).
   LƯU Ý ĐỊNH DẠNG SỐ VIỆT NAM: Bảng BCTC dùng dấu chấm (.) phân cách hàng nghìn và dấu phẩy (,) cho phần thập phân (VD: `1.180.939.478` triệu đồng là 1 tỷ 180 triệu...). Khi xuất JSON NUMBER, PHẢI XÓA HẾT dấu chấm hàng nghìn thành `1180939478`, TUYỆT ĐỐI KHÔNG biến dấu chấm cuối cùng thành dấu thập phân (`1180939.478` là SAI!).
3. Đối với `loan_quality_tt11` (Phân tích chất lượng nợ cho vay khách hàng theo Thông tư 11 — 5 nhóm nợ):
   - Tìm bảng thuyết minh "Phân tích chất lượng nợ cho vay" / "Cho vay khách hàng theo nhóm nợ" (thường nằm ở mục Thuyết minh Cho vay khách hàng hoặc Quản lý rủi ro tín dụng).
   - Lấy đúng 5 nhóm nợ: Nhóm 1 (Nợ đủ tiêu chuẩn), Nhóm 2 (Nợ cần chú ý), Nhóm 3 (Nợ dưới tiêu chuẩn), Nhóm 4 (Nợ nghi ngờ), Nhóm 5 (Nợ có khả năng mất vốn), và dòng Tổng cộng cho vay khách hàng.
4. Đối với `accrued_interest_receivable`: lấy mục "Lãi và phí phải thu" trên Bảng cân đối kế toán hợp nhất (thường nằm trong Tài sản Có khác).
5. Đối với `corporate_bonds`: tìm mục "Chứng khoán đầu tư" (Sẵn sàng để bán + Giữ đến ngày đáo hạn) trong Thuyết minh.
   - CHỈ lấy và cộng tổng đúng các dòng **"Chứng khoán nợ / Trái phiếu do các TỔ CHỨC KINH TẾ trong nước (TCKT) phát hành"** (cộng phần Sẵn sàng để bán + Giữ đến ngày đáo hạn nếu đều có).
   - **CẢNH BÁO QUAN TRỌNG VỀ OCR:** TUYỆT ĐỐI PHÂN BIỆT **"TCTD khác"** (*Tổ chức tín dụng khác trong nước* — trái phiếu ngân hàng/công ty tài chính, **BẮT BUỘC LOẠI TRỪ**) với **"TCKT"** (*Tổ chức kinh tế trong nước* — trái phiếu doanh nghiệp, **CHỈ LẤY DÒNG NÀY**). KHÔNG cộng Trái phiếu Chính phủ, KHÔNG cộng Chứng khoán nợ do các TCTD khác phát hành, KHÔNG lấy tổng toàn bộ "Chứng khoán đầu tư".
   - Trong `verbatim_quote`, trích **nguyên văn** tên từng dòng TCKT đã cộng và số tiền tương ứng để kiểm chứng. Nếu bảng không tách riêng dòng TCKT, trả về null.
6. Đối với `real_estate_lending`: tìm bảng "Cho vay khách hàng theo ngành kinh tế / lĩnh vực", lấy dư nợ ngành "Kinh doanh bất động sản" (và "Xây dựng" nếu có), cùng tổng dư nợ theo ngành. Nếu BCTC quý này không tách theo ngành thì trả null.
7. Đối với `capital_adequacy_car`: tìm tỷ lệ an toàn vốn tối thiểu (CAR hợp nhất theo Thông tư 41, đơn vị %, ví dụ 11.5) trong báo cáo soát xét/kiểm toán hoặc thuyết minh nếu có công bố; không có trả null.
8. Đối với `auditor_info`: nếu là BCTC quý không kiểm toán -> chọn `NOT_AUDITED_QUARTERLY` và `auditor_firm: null`. Nếu có Báo cáo kiểm toán / Soát xét độc lập -> ghi tên công ty kiểm toán (VD: PwC, KPMG, EY, Deloitte...), loại ý kiến, và tóm tắt ngắn vấn đề nhấn mạnh (nếu có).
9. Mọi trường tìm thấy (đặc biệt `loan_quality_tt11` khi có 5 nhóm nợ) BẮT BUỘC kèm `page_number` là số nguyên dương (số trang vật lý trong PDF đang đọc) và `verbatim_quote` (trích nguyên văn 1 dòng ngắn từ bảng/văn bản để kiểm chứng). Không được để `page_number` là null nếu đã trích được số liệu.
{page_map_note}
"""


def _build_giai_trinh_prompt(ticker: str, period: str) -> str:
    return f"""Đọc Công văn giải trình biến động Lợi nhuận sau thuế (LNST) kỳ {period} của ngân hàng {ticker}.
Trích xuất chính xác:
- `lnst_yoy_direction`: INCREASE (tăng), DECREASE (giảm), FLAT (đi ngang), hoặc UNKNOWN.
- `lnst_change_pct`: % thay đổi LNST hợp nhất so với cùng kỳ năm trước (số dương nếu tăng, âm nếu giảm; nếu không ghi rõ thì null).
- `key_reasons`: danh sách 2 đến 4 gạch đầu dòng ngắn gọn bằng tiếng Việt nêu đúng nguyên nhân ngân hàng giải trình (nếu có số liệu đi kèm thì giữ nguyên).
- `page_number` và `verbatim_quote`: số trang và 1 câu trích nguyên văn từ công văn.
Tuyệt đối không suy diễn ngoài văn bản."""


def _is_true_text_pdf(src_path: Path) -> bool:
    """Return True only if >= 70% of pages have real selectable text (>= 80 chars)."""
    doc = pymupdf.open(str(src_path))
    try:
        total = len(doc)
        if total == 0:
            return False
        text_pages = sum(1 for i in range(total) if len(doc[i].get_text().strip()) >= 80)
        return (text_pages / total) >= 0.70
    finally:
        doc.close()


def _slice_text_pdf(src_path: Path) -> Tuple[Path, bool, Optional[List[int]]]:
    """For true Text PDFs, slice key pages (balance sheet + relevant note pages) to cut tokens."""
    if not _is_true_text_pdf(src_path):
        return src_path, False, None

    doc = pymupdf.open(str(src_path))
    try:
        total_pages = len(doc)
        if total_pages <= 15:
            return src_path, False, None

        hit_pages = set(range(min(8, total_pages)))  # Always keep first 8 pages (auditor report + BS + IS)
        for pno in range(total_pages):
            txt = doc[pno].get_text().lower()
            if any(kw in txt for kw in NOTE_KEYWORDS):
                for adj in (pno - 1, pno, pno + 1):
                    if 0 <= adj < total_pages:
                        hit_pages.add(adj)

        selected = sorted(hit_pages)
        if len(selected) < 12 or len(selected) >= int(total_pages * 0.75) or len(selected) > 40:
            return src_path, False, None

        tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
        tmp_path = Path(tmp.name)
        tmp.close()

        sub = pymupdf.open()
        try:
            for pno in selected:
                sub.insert_pdf(doc, from_page=pno, to_page=pno)
            sub.save(str(tmp_path))
        finally:
            sub.close()

        # Return 1-based original page numbers for remapping
        return tmp_path, True, [p + 1 for p in selected]
    finally:
        doc.close()


def _upload_file_to_gemini(api_key: str, file_path: Path, display_name: str) -> Dict[str, Any]:
    """Upload PDF via Gemini Files API resumable upload and wait until ACTIVE."""
    file_size = file_path.stat().st_size
    init_headers = {
        "X-Goog-Upload-Protocol": "resumable",
        "X-Goog-Upload-Command": "start",
        "X-Goog-Upload-Header-Content-Length": str(file_size),
        "X-Goog-Upload-Header-Content-Type": "application/pdf",
        "Content-Type": "application/json",
    }
    r_init = requests.post(
        f"{GEMINI_UPLOAD_URL}?key={api_key}",
        headers=init_headers,
        json={"file": {"display_name": display_name}},
        timeout=30,
    )
    r_init.raise_for_status()
    upload_url = r_init.headers.get("X-Goog-Upload-URL")
    if not upload_url:
        raise RuntimeError("Missing X-Goog-Upload-URL from Gemini Files API")

    with file_path.open("rb") as f:
        r_up = requests.post(
            upload_url,
            headers={
                "Content-Length": str(file_size),
                "X-Goog-Upload-Offset": "0",
                "X-Goog-Upload-Command": "upload, finalize",
            },
            data=f,
            timeout=180,
        )
    r_up.raise_for_status()
    file_info = r_up.json().get("file", {})
    file_name = file_info.get("name")
    if not file_name:
        raise RuntimeError(f"Unexpected upload response: {r_up.text[:300]}")

    # Poll until ACTIVE
    for _ in range(30):
        state = file_info.get("state")
        if state == "ACTIVE":
            return file_info
        if state == "FAILED":
            raise RuntimeError(f"Gemini file processing FAILED: {file_info}")
        time.sleep(2)
        rg = requests.get(f"{GEMINI_BASE_URL}/{file_name}?key={api_key}", timeout=20)
        rg.raise_for_status()
        file_info = rg.json()

    raise TimeoutError(f"Gemini file {file_name} did not become ACTIVE in time")


def _delete_gemini_file(api_key: str, file_name: str) -> None:
    try:
        requests.delete(f"{GEMINI_BASE_URL}/{file_name}?key={api_key}", timeout=15)
    except Exception:
        pass


def _call_gemini_with_file(
    api_key: str,
    prompt: str,
    schema: Dict[str, Any],
    pdf_path: Path,
    display_name: str,
    models: Optional[List[str]] = None,
) -> Tuple[Dict[str, Any], str]:
    """Call Gemini generateContent with inline base64 (<=8MB) or Files API (>8MB), with retry & model fallback."""
    raw_models = models or ["gemini-3-flash-preview", "gemini-3.5-flash-lite", "gemini-3.5-flash"]
    candidate_models = list(dict.fromkeys(m for m in raw_models if m))
    file_size = pdf_path.stat().st_size
    uploaded_info: Optional[Dict[str, Any]] = None

    try:
        if file_size <= 8 * 1024 * 1024:
            b64_data = base64.b64encode(pdf_path.read_bytes()).decode("ascii")
            file_part = {"inline_data": {"mime_type": "application/pdf", "data": b64_data}}
        else:
            uploaded_info = _upload_file_to_gemini(api_key, pdf_path, display_name)
            file_part = {"file_data": {"mime_type": "application/pdf", "file_uri": uploaded_info["uri"]}}

        payload = {
            "contents": [{"role": "user", "parts": [file_part, {"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.0,
                "responseMimeType": "application/json",
                "responseSchema": schema,
            },
        }

        last_err = None
        for model in candidate_models:
            for attempt in range(1, 3):
                try:
                    resp = requests.post(
                        f"{GEMINI_BASE_URL}/models/{model}:generateContent?key={api_key}",
                        json=payload,
                        timeout=90,
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        cands = data.get("candidates", [])
                        if not cands:
                            raise RuntimeError(f"No candidates returned: {resp.text[:300]}")
                        raw_text = cands[0]["content"]["parts"][0]["text"]
                        return json.loads(raw_text), model
                    if resp.status_code in (429, 500, 503):
                        wait_s = 4 * attempt
                        logger.warning("Gemini %s HTTP %s, sleeping %ss...", model, resp.status_code, wait_s)
                        time.sleep(wait_s)
                        last_err = f"HTTP {resp.status_code}: {resp.text[:250]}"
                        continue
                    last_err = f"HTTP {resp.status_code}: {resp.text[:250]}"
                    logger.warning("Gemini %s error: %s", model, last_err)
                    break
                except Exception as exc:
                    last_err = str(exc)
                    logger.warning("Gemini %s exception (attempt %d): %s", model, attempt, exc)
                    time.sleep(3 * attempt)

        raise RuntimeError(f"All Gemini attempts failed: {last_err}")
    finally:
        if uploaded_info and uploaded_info.get("name"):
            _delete_gemini_file(api_key, uploaded_info["name"])


def _remap_pages(extracted: Dict[str, Any], orig_pages: Optional[List[int]]) -> None:
    """Remap sliced 1-based page numbers back to original PDF page numbers."""
    if not orig_pages:
        return

    def _fix(obj: Any) -> None:
        if isinstance(obj, dict):
            p = obj.get("page_number")
            if isinstance(p, int) and 1 <= p <= len(orig_pages):
                obj["page_number"] = orig_pages[p - 1]
            for v in obj.values():
                _fix(v)
        elif isinstance(obj, list):
            for it in obj:
                _fix(it)

    _fix(extracted)


def _extract_one_doc(
    doc: Dict[str, Any],
    api_key: str,
    force: bool,
    sleep_seconds: float,
) -> Optional[Path]:
    ticker = doc["ticker"]
    period = doc["period"]
    doc_type = doc["doc_type"]
    sha8 = doc["sha256"][:8]
    out_path = SILVER_PDF_DIR / f"{ticker}_{period}_{doc_type}_{sha8}.json"
    if out_path.exists() and not force:
        logger.info("Cache hit (skip Gemini): %s", out_path.name)
        return out_path

    src_path = Path(doc["local_path"])
    if not src_path.exists():
        alt_path = BRONZE_PDF_DIR / period / src_path.name
        if alt_path.exists():
            src_path = alt_path
        else:
            logger.warning("Missing local PDF: %s (and fallback %s)", src_path, alt_path)
            return None

    tmp_to_cleanup: Optional[Path] = None
    orig_pages: Optional[List[int]] = None
    try:
        if doc_type == "GIAI_TRINH_Q3":
            send_path = src_path
            prompt = _build_giai_trinh_prompt(ticker, period)
            schema = GIAI_TRINH_RESPONSE_SCHEMA
        else:
            send_path, is_tmp, orig_pages = _slice_text_pdf(src_path)
            if is_tmp:
                tmp_to_cleanup = send_path
            page_note = (
                f"\n(Lưu ý: file gửi đã được rút gọn gồm {len(orig_pages)} trang chọn lọc từ bản gốc {doc.get('page_count')} trang; hãy ghi `page_number` theo đúng số thứ tự trang trong file đang đọc từ 1 đến {len(orig_pages)})."
                if orig_pages
                else ""
            )
            prompt = _build_bctc_prompt(ticker, period, doc_type, page_note)
            schema = BCTC_RESPONSE_SCHEMA

        logger.info(
            "Extracting %s_%s_%s (%.1f MB, %d pages, %s)...",
            ticker,
            period,
            doc_type,
            send_path.stat().st_size / 1024 / 1024,
            doc.get("page_count", 0),
            f"SLICED_{len(orig_pages)}p" if orig_pages else ("SCANNED" if doc.get("is_scanned") else "FULL_TEXT"),
        )
        extracted, model_used = _call_gemini_with_file(
            api_key=api_key,
            prompt=prompt,
            schema=schema,
            pdf_path=send_path,
            display_name=f"{ticker}_{period}_{doc_type}",
        )
        _remap_pages(extracted, orig_pages)

        record = {
            "_meta": {
                "ticker": ticker,
                "period": period,
                "doc_type": doc_type,
                "title": doc.get("title"),
                "source_pdf_url": doc.get("source_pdf_url"),
                "local_path": doc.get("local_path"),
                "sha256": doc.get("sha256"),
                "page_count": doc.get("page_count"),
                "is_scanned": doc.get("is_scanned"),
                "sliced_original_pages": orig_pages,
                "model_used": model_used,
                "extracted_at": datetime.now(timezone.utc).isoformat(),
            },
            "data": extracted,
        }
        out_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        logger.info("  Wrote Silver JSON -> %s (model=%s)", out_path.name, model_used)
        time.sleep(sleep_seconds)
        return out_path
    except Exception as exc:
        logger.error("FAILED extracting %s_%s_%s: %s", ticker, period, doc_type, exc)
        return None
    finally:
        if tmp_to_cleanup and tmp_to_cleanup.exists():
            tmp_to_cleanup.unlink(missing_ok=True)


def run_extract(
    tickers: Optional[List[str]] = None,
    periods: Optional[List[str]] = None,
    force: bool = False,
    sleep_seconds: float = 2.0,
    workers: int = 3,
) -> List[Path]:
    """Extract structured financial notes from Bronze PDFs into Silver JSONs."""
    load_project_env()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in .env")

    manifest_path = BRONZE_PDF_DIR / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Bronze manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    SILVER_PDF_DIR.mkdir(parents=True, exist_ok=True)
    target_tickers = {t.upper() for t in tickers} if tickers else None
    target_periods = set(periods) if periods else None

    docs = [
        doc
        for doc in manifest.get("documents", [])
        if (not target_tickers or doc["ticker"] in target_tickers)
        and (not target_periods or doc["period"] in target_periods)
    ]

    written: List[Path] = []
    if workers <= 1:
        for doc in docs:
            res = _extract_one_doc(doc, api_key, force, sleep_seconds)
            if res:
                written.append(res)
        return written

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = []
        for idx, doc in enumerate(docs):
            futures.append(pool.submit(_extract_one_doc, doc, api_key, force, sleep_seconds))
            if idx < workers:
                time.sleep(0.5)
        for fut in as_completed(futures):
            res = fut.result()
            if res:
                written.append(res)

    return written
