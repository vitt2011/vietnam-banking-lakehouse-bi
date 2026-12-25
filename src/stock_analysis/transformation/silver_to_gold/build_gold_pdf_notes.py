"""Merge validated Silver PDF extractions into Gold Parquet, snapshot, audit report, and PostgreSQL."""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from stock_analysis.common.paths import (
    DATA_SNAPSHOT_DIR,
    GOLD_PDF_DIR,
    SILVER_PDF_DIR,
    get_db_connection,
    load_bank_registry,
    setup_logger,
)

logger = setup_logger("build_gold_pdf_notes")

DDL_SQL = """
CREATE SCHEMA IF NOT EXISTS mart_camels;

CREATE TABLE IF NOT EXISTS mart_camels.fact_pdf_financial_notes (
    bank_sk INTEGER NOT NULL,
    ticker VARCHAR(10) NOT NULL,
    fiscal_year INTEGER NOT NULL,
    fiscal_quarter INTEGER NOT NULL,
    period_name VARCHAR(16) NOT NULL,
    dq_status VARCHAR(36) NOT NULL,
    loan_diff_pct NUMERIC(8,3),
    group_1_bn NUMERIC(18,3),
    group_2_bn NUMERIC(18,3),
    group_3_bn NUMERIC(18,3),
    group_4_bn NUMERIC(18,3),
    group_5_bn NUMERIC(18,3),
    pdf_loans_sum_bn NUMERIC(18,3),
    db_gross_loans_bn NUMERIC(18,3),
    group_2_ratio_pct NUMERIC(8,3),
    npl_pdf_ratio_pct NUMERIC(8,3),
    accrued_interest_bn NUMERIC(18,3),
    accrued_interest_to_assets_pct NUMERIC(8,3),
    corporate_bonds_bn NUMERIC(18,3),
    corp_bond_to_loans_pct NUMERIC(8,3),
    real_estate_loans_bn NUMERIC(18,3),
    re_lending_ratio_pct NUMERIC(8,3),
    car_consolidated_pct NUMERIC(8,3),
    car_tier1_pct NUMERIC(8,3),
    car_source_period VARCHAR(16),
    auditor_firm VARCHAR(120),
    auditor_opinion VARCHAR(40),
    emphasis_summary TEXT,
    auditor_source_period VARCHAR(16),
    lnst_yoy_direction VARCHAR(20),
    lnst_change_pct NUMERIC(8,2),
    lnst_variance_reasons JSONB,
    citations JSONB,
    source_pdf_url TEXT,
    auditor_pdf_url TEXT,
    explanation_pdf_url TEXT,
    model_used VARCHAR(64),
    effective_period VARCHAR(16),
    effective_dq_status VARCHAR(36),
    effective_group_2_ratio_pct NUMERIC(8,3),
    effective_npl_pdf_ratio_pct NUMERIC(8,3),
    effective_accrued_interest_to_assets_pct NUMERIC(8,3),
    effective_corp_bond_to_loans_pct NUMERIC(8,3),
    corp_bond_source_period VARCHAR(16),
    effective_re_lending_ratio_pct NUMERIC(8,3),
    re_lending_source_period VARCHAR(16),
    h1_corp_bond_to_loans_pct NUMERIC(8,3),
    h1_re_lending_ratio_pct NUMERIC(8,3),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (bank_sk, fiscal_year, fiscal_quarter)
);
"""

EFFECTIVE_COLUMNS_ALTER_SQL = """
ALTER TABLE mart_camels.fact_pdf_financial_notes
    ADD COLUMN IF NOT EXISTS effective_period VARCHAR(16),
    ADD COLUMN IF NOT EXISTS effective_dq_status VARCHAR(36),
    ADD COLUMN IF NOT EXISTS effective_group_2_ratio_pct NUMERIC(8,3),
    ADD COLUMN IF NOT EXISTS effective_npl_pdf_ratio_pct NUMERIC(8,3),
    ADD COLUMN IF NOT EXISTS effective_accrued_interest_to_assets_pct NUMERIC(8,3),
    ADD COLUMN IF NOT EXISTS effective_corp_bond_to_loans_pct NUMERIC(8,3),
    ADD COLUMN IF NOT EXISTS corp_bond_source_period VARCHAR(16),
    ADD COLUMN IF NOT EXISTS effective_re_lending_ratio_pct NUMERIC(8,3),
    ADD COLUMN IF NOT EXISTS re_lending_source_period VARCHAR(16),
    ADD COLUMN IF NOT EXISTS h1_corp_bond_to_loans_pct NUMERIC(8,3),
    ADD COLUMN IF NOT EXISTS h1_re_lending_ratio_pct NUMERIC(8,3);
"""


def _resolve_metric_with_h1_fallback(
    q3_val: Optional[float],
    h1_val: Optional[float],
    q3_quarantined: bool,
    primary_period: str,
    audit_period: str,
) -> tuple[Optional[float], Optional[str]]:
    """Use Q3 metric if Q3 is non-quarantined & present; else cleanly fall back to H1."""
    if not q3_quarantined and q3_val is not None:
        return q3_val, primary_period
    if h1_val is not None:
        return h1_val, audit_period
    return None, None


def _parse_q(period: str) -> Optional[tuple[int, int]]:
    if not period:
        return None
    p = str(period).strip().upper()
    if p.endswith("H1") and len(p) == 6 and p[:4].isdigit():
        return int(p[:4]), 2
    if p.endswith("FY") and len(p) == 6 and p[:4].isdigit():
        return int(p[:4]), 4
    if "Q" in p:
        parts = p.split("Q")
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            return int(parts[0]), int(parts[1])
    return None


def _q_name(fy: int, fq: int) -> str:
    return f"{fy}Q{fq}"


def _build_one_gold_row(
    bank_info: Dict[str, Any],
    ticker: str,
    fy: int,
    fq: int,
    primary_rec: Optional[Dict[str, Any]],
    fallback_rec: Optional[Dict[str, Any]],
    fallback_period_label: Optional[str],
    auditor_fallback_rec: Optional[Dict[str, Any]],
    auditor_fallback_label: Optional[str],
    gt_rec: Optional[Dict[str, Any]],
) -> Optional[Dict[str, Any]]:
    if not primary_rec and not fallback_rec and not gt_rec:
        return None

    primary_period = _q_name(fy, fq)
    base = primary_rec if primary_rec else fallback_rec
    norm = (base or {}).get("normalized_bn", {})
    dq = (base or {}).get("dq", {})
    meta = (base or {}).get("_meta", {})
    data = (base or {}).get("data", {})

    raw_dq_status = dq.get("dq_status", "NO_BCTC") if primary_rec else "NO_BCTC"
    q_quarantined = raw_dq_status == "QUARANTINED"

    fb_norm = (fallback_rec or {}).get("normalized_bn", {})
    fb_dq = (fallback_rec or {}).get("dq", {})
    fb_data = (fallback_rec or {}).get("data", {})
    fb_meta = (fallback_rec or {}).get("_meta", {})
    fb_verified = fallback_rec is not None and fb_dq.get("dq_status") in ("VERIFIED", "VERIFIED_BANK_ONLY_SCOPE")
    fb_label = fallback_period_label or (fb_meta.get("period") if fallback_rec else None)

    # Effective fallback layer (never hides raw quarantine)
    if q_quarantined and fb_verified and fb_label:
        effective_period = fb_label
        effective_dq_status = "VERIFIED_H1_FALLBACK" if fb_label.endswith("H1") else "VERIFIED_PRIOR_FALLBACK"
        eff_g2 = fb_norm.get("group_2_ratio_pct")
        eff_npl = fb_norm.get("npl_pdf_ratio_pct")
        eff_accrued = fb_norm.get("accrued_interest_to_assets_pct")
    else:
        effective_period = primary_period if primary_rec else (fb_label or primary_period)
        effective_dq_status = raw_dq_status
        eff_g2 = norm.get("group_2_ratio_pct")
        eff_npl = norm.get("npl_pdf_ratio_pct")
        eff_accrued = norm.get("accrued_interest_to_assets_pct")

    if fb_label:
        eff_corp_bond, corp_bond_src = _resolve_metric_with_h1_fallback(
            norm.get("corp_bond_to_loans_pct"),
            fb_norm.get("corp_bond_to_loans_pct"),
            q3_quarantined=q_quarantined,
            primary_period=primary_period,
            audit_period=fb_label,
        )
        eff_re_loan, re_loan_src = _resolve_metric_with_h1_fallback(
            norm.get("re_lending_ratio_pct"),
            fb_norm.get("re_lending_ratio_pct"),
            q3_quarantined=q_quarantined,
            primary_period=primary_period,
            audit_period=fb_label,
        )
    else:
        eff_corp_bond = None if q_quarantined else norm.get("corp_bond_to_loans_pct")
        corp_bond_src = primary_period if eff_corp_bond is not None else None
        eff_re_loan = None if q_quarantined else norm.get("re_lending_ratio_pct")
        re_loan_src = primary_period if eff_re_loan is not None else None

    # CAR & Auditor: prefer current filing if disclosed/audited, else supplement from prior reviewed/audited filing
    car_pct = None if q_quarantined else norm.get("car_consolidated_pct")
    car_t1 = None if q_quarantined else norm.get("car_tier1_pct")
    car_period = primary_period if car_pct is not None else None

    if car_pct is None and fb_label and fb_norm.get("car_consolidated_pct") is not None:
        car_pct = fb_norm.get("car_consolidated_pct")
        car_t1 = fb_norm.get("car_tier1_pct")
        car_period = fb_label

    q_aud = data.get("auditor_info") or {}
    aud_fb_rec = auditor_fallback_rec if auditor_fallback_rec is not None else fallback_rec
    aud_fb_lbl = auditor_fallback_label if auditor_fallback_rec is not None else fb_label
    aud_fb_data = (aud_fb_rec or {}).get("data", {})
    aud_fb_meta = (aud_fb_rec or {}).get("_meta", {})
    h_aud = aud_fb_data.get("auditor_info") or {}

    if q_aud.get("auditor_firm") and q_aud.get("opinion_type") not in (None, "NOT_AUDITED_QUARTERLY", "UNKNOWN"):
        aud_firm = q_aud.get("auditor_firm")
        aud_op = q_aud.get("opinion_type")
        aud_emph = q_aud.get("emphasis_summary")
        aud_period = meta.get("period") or primary_period
        aud_url = meta.get("source_pdf_url")
        aud_cit_src = q_aud
    elif h_aud and h_aud.get("auditor_firm"):
        aud_firm = h_aud.get("auditor_firm")
        aud_op = h_aud.get("opinion_type")
        aud_emph = h_aud.get("emphasis_summary")
        aud_period = aud_fb_lbl or aud_fb_meta.get("period")
        aud_url = aud_fb_meta.get("source_pdf_url")
        aud_cit_src = h_aud
    else:
        aud_firm, aud_op, aud_emph, aud_period, aud_url, aud_cit_src = None, "UNKNOWN", None, None, None, {}

    gt_data = (gt_rec or {}).get("data", {})
    gt_meta = (gt_rec or {}).get("_meta", {})

    citations = {
        "loan_quality_tt11": {
            "page": (data.get("loan_quality_tt11") or {}).get("page_number"),
            "quote": (data.get("loan_quality_tt11") or {}).get("verbatim_quote"),
            "period": meta.get("period") or primary_period,
        },
        "accrued_interest": {
            "page": (data.get("accrued_interest_receivable") or {}).get("page_number"),
            "quote": (data.get("accrued_interest_receivable") or {}).get("verbatim_quote"),
        },
        "corporate_bonds": {
            "page": (fb_data.get("corporate_bonds") or {}).get("page_number")
            if (fb_label and corp_bond_src == fb_label)
            else (data.get("corporate_bonds") or {}).get("page_number"),
            "quote": (fb_data.get("corporate_bonds") or {}).get("verbatim_quote")
            if (fb_label and corp_bond_src == fb_label)
            else (data.get("corporate_bonds") or {}).get("verbatim_quote"),
            "period": corp_bond_src,
        },
        "real_estate_lending": {
            "page": (fb_data.get("real_estate_lending") or {}).get("page_number")
            if (fb_label and re_loan_src == fb_label)
            else (data.get("real_estate_lending") or {}).get("page_number"),
            "quote": (fb_data.get("real_estate_lending") or {}).get("verbatim_quote")
            if (fb_label and re_loan_src == fb_label)
            else (data.get("real_estate_lending") or {}).get("verbatim_quote"),
            "period": re_loan_src,
        },
        "car": {
            "page": (fb_data.get("capital_adequacy_car") or {}).get("page_number")
            if (fb_label and car_period == fb_label)
            else (data.get("capital_adequacy_car") or {}).get("page_number"),
            "quote": (fb_data.get("capital_adequacy_car") or {}).get("verbatim_quote")
            if (fb_label and car_period == fb_label)
            else (data.get("capital_adequacy_car") or {}).get("verbatim_quote"),
            "period": car_period,
        },
        "auditor": {
            "page": aud_cit_src.get("page_number"),
            "quote": aud_cit_src.get("verbatim_quote"),
            "period": aud_period,
        },
        "explanation": {
            "page": gt_data.get("page_number"),
            "quote": gt_data.get("verbatim_quote"),
        },
        "h1_fallback_note": {
            "effective_period": effective_period,
            "effective_dq_status": effective_dq_status,
            "h1_group_2_ratio_pct": fb_norm.get("group_2_ratio_pct"),
            "h1_npl_pdf_ratio_pct": fb_norm.get("npl_pdf_ratio_pct"),
        },
    }

    return {
        "bank_sk": int(bank_info["bank_sk"]),
        "ticker": ticker,
        "fiscal_year": int(fy),
        "fiscal_quarter": int(fq),
        "period_name": primary_period,
        "dq_status": raw_dq_status,
        "loan_diff_pct": dq.get("loan_diff_pct"),
        "group_1_bn": norm.get("group_1_bn"),
        "group_2_bn": norm.get("group_2_bn"),
        "group_3_bn": norm.get("group_3_bn"),
        "group_4_bn": norm.get("group_4_bn"),
        "group_5_bn": norm.get("group_5_bn"),
        "pdf_loans_sum_bn": norm.get("pdf_loans_sum_bn"),
        "db_gross_loans_bn": dq.get("db_gross_loans_bn"),
        "group_2_ratio_pct": norm.get("group_2_ratio_pct"),
        "npl_pdf_ratio_pct": norm.get("npl_pdf_ratio_pct"),
        "accrued_interest_bn": norm.get("accrued_interest_bn"),
        "accrued_interest_to_assets_pct": norm.get("accrued_interest_to_assets_pct"),
        "corporate_bonds_bn": norm.get("corporate_bonds_bn"),
        "corp_bond_to_loans_pct": norm.get("corp_bond_to_loans_pct"),
        "real_estate_loans_bn": norm.get("real_estate_loans_bn"),
        "re_lending_ratio_pct": norm.get("re_lending_ratio_pct"),
        "car_consolidated_pct": car_pct,
        "car_tier1_pct": car_t1,
        "car_source_period": car_period,
        "auditor_firm": aud_firm,
        "auditor_opinion": aud_op,
        "emphasis_summary": aud_emph,
        "auditor_source_period": aud_period,
        "lnst_yoy_direction": gt_data.get("lnst_yoy_direction"),
        "lnst_change_pct": gt_data.get("lnst_change_pct"),
        "lnst_variance_reasons_json": json.dumps(gt_data.get("key_reasons") or [], ensure_ascii=False),
        "citations_json": json.dumps(citations, ensure_ascii=False),
        "source_pdf_url": meta.get("source_pdf_url"),
        "auditor_pdf_url": aud_url,
        "explanation_pdf_url": gt_meta.get("source_pdf_url"),
        "model_used": meta.get("model_used"),
        "effective_period": effective_period,
        "effective_dq_status": effective_dq_status,
        "effective_group_2_ratio_pct": eff_g2,
        "effective_npl_pdf_ratio_pct": eff_npl,
        "effective_accrued_interest_to_assets_pct": eff_accrued,
        "effective_corp_bond_to_loans_pct": eff_corp_bond,
        "corp_bond_source_period": corp_bond_src,
        "effective_re_lending_ratio_pct": eff_re_loan,
        "re_lending_source_period": re_loan_src,
        "h1_corp_bond_to_loans_pct": fb_norm.get("corp_bond_to_loans_pct"),
        "h1_re_lending_ratio_pct": fb_norm.get("re_lending_ratio_pct"),
    }


def build_gold(
    tickers: Optional[List[str]] = None,
    primary_period: str = "2026Q3",
    audit_period: str = "2026H1",
    load_db: bool = False,
) -> pd.DataFrame:
    """Consolidate multi-quarter validated Silver PDF extractions (2024Q4-2026Q3) into Gold Parquet & PG."""
    GOLD_PDF_DIR.mkdir(parents=True, exist_ok=True)
    registry = load_bank_registry()
    bank_map = {b["ticker"]: b for b in registry}
    target_tickers = [t.upper() for t in tickers] if tickers else [b["ticker"] for b in registry]

    by_q: Dict[tuple[str, int, int], Dict[str, Any]] = {}
    gt_by_key: Dict[tuple[str, int, int], Dict[str, Any]] = {}
    h1_2026_by_tk: Dict[str, Dict[str, Any]] = {}

    for vp in sorted(SILVER_PDF_DIR.glob("*_validated.json")):
        rec = json.loads(vp.read_text(encoding="utf-8"))
        m = rec.get("_meta", {})
        tk = str(m.get("ticker") or "").upper()
        per = str(m.get("period") or "")
        dt = str(m.get("doc_type") or "")
        parsed = _parse_q(per)
        if not tk or not parsed:
            continue
        fy, fq = parsed
        if dt.startswith("GIAI_TRINH"):
            gt_by_key[(tk, fy, fq)] = rec
            continue
        if per == audit_period or dt == "BCTC_6T_SOATXET":
            h1_2026_by_tk[tk] = rec
            # Also store as (tk, 2026, 2) if no explicit Q2 exists
            if (tk, fy, fq) not in by_q:
                by_q[(tk, fy, fq)] = rec
        else:
            # Prefer newer extraction if duplicates exist
            by_q[(tk, fy, fq)] = rec

    all_quarters = sorted({(fy, fq) for (tk, fy, fq) in by_q.keys() if tk in target_tickers})
    # Ensure primary_period is included even if only gt/h1 exists
    pp_parsed = _parse_q(primary_period)
    if pp_parsed and pp_parsed not in all_quarters:
        all_quarters.append(pp_parsed)
        all_quarters.sort()

    rows: List[Dict[str, Any]] = []
    for ticker in target_tickers:
        bank_info = bank_map.get(ticker, {"bank_sk": -1})
        # Track most recent audited/reviewed filing for Q1/Q3 unaudited auditor fallback
        last_audited_rec: Optional[Dict[str, Any]] = None
        last_audited_label: Optional[str] = None
        for fy, fq in all_quarters:
            rec = by_q.get((ticker, fy, fq))
            gt_rec = gt_by_key.get((ticker, fy, fq))
            fb_rec: Optional[Dict[str, Any]] = None
            fb_label: Optional[str] = None
            if (fy, fq) == (2026, 3) and ticker in h1_2026_by_tk:
                fb_rec = h1_2026_by_tk[ticker]
                fb_label = audit_period
            elif fq in (1, 3) and last_audited_rec is not None:
                fb_rec = last_audited_rec if fq == 3 else None
                fb_label = last_audited_label if fq == 3 else None

            row = _build_one_gold_row(
                bank_info=bank_info,
                ticker=ticker,
                fy=fy,
                fq=fq,
                primary_rec=rec,
                fallback_rec=fb_rec,
                fallback_period_label=fb_label,
                auditor_fallback_rec=h1_2026_by_tk.get(ticker) if (fy, fq) == (2026, 3) else last_audited_rec,
                auditor_fallback_label=audit_period if (fy, fq) == (2026, 3) else last_audited_label,
                gt_rec=gt_rec,
            )
            if row is not None:
                rows.append(row)

            # Update last audited/reviewed reference if this filing has an auditor opinion
            if rec is not None:
                aud_i = (rec.get("data") or {}).get("auditor_info") or {}
                if aud_i.get("auditor_firm") and aud_i.get("opinion_type") not in (None, "NOT_AUDITED_QUARTERLY", "UNKNOWN"):
                    last_audited_rec = rec
                    last_audited_label = (rec.get("_meta") or {}).get("period") or _q_name(fy, fq)

    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.sort_values(["ticker", "fiscal_year", "fiscal_quarter"]).reset_index(drop=True)

    # When running for a subset of tickers, merge into existing Parquet instead of wiping other banks
    parquet_path = GOLD_PDF_DIR / "pdf_financial_notes.parquet"
    if tickers and parquet_path.exists() and not df.empty:
        existing = pd.read_parquet(parquet_path)
        existing = existing[~existing["ticker"].isin(target_tickers)]
        df = pd.concat([existing, df], ignore_index=True).sort_values(["ticker", "fiscal_year", "fiscal_quarter"]).reset_index(drop=True)

    df.to_parquet(parquet_path, index=False)
    logger.info("Wrote Gold Parquet (%d rows, %d quarters) -> %s", len(df), df["period_name"].nunique() if not df.empty else 0, parquet_path)

    DATA_SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    snap_path = DATA_SNAPSHOT_DIR / "pdf_financial_notes.parquet"
    shutil.copy2(parquet_path, snap_path)
    logger.info("Synced snapshot Parquet -> %s", snap_path)

    _write_coverage_report(df, GOLD_PDF_DIR / "coverage_and_dq_report.md")

    if load_db and not df.empty:
        _upsert_to_postgres(df)

    return df


def _write_coverage_report(df: pd.DataFrame, out_path: Path) -> None:
    lines = [
        "# BÁO CÁO KIỂM TOÁN CHẤT LƯỢNG & ĐỘ PHỦ PDF BCTC (GOLD)",
        f"> Cập nhật: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} | Tổng số bản ghi: {len(df)}",
        "",
    ]
    if df.empty:
        lines.append("Chưa có bản ghi nào.")
    else:
        q_counts = df.groupby("period_name")["ticker"].nunique().to_dict()
        lines.append(f"- **Số ngân hàng theo kỳ ({len(q_counts)} kỳ):** {q_counts}")
        latest_p = sorted(df["period_name"].unique())[-1]
        d_lat = df[df["period_name"] == latest_p].copy()
        lines.append(f"- **Trạng thái DQ gốc ({latest_p}):** {d_lat['dq_status'].value_counts().to_dict()}")
        lines.append(f"- **Trạng thái Effective ({latest_p}):** {d_lat['effective_dq_status'].value_counts().to_dict()}")
        for col, label in [
            ("effective_group_2_ratio_pct", "Nợ nhóm 2 (Effective)"),
            ("effective_accrued_interest_to_assets_pct", "Lãi & phí phải thu (Effective)"),
            ("effective_corp_bond_to_loans_pct", "Trái phiếu doanh nghiệp (Effective)"),
            ("effective_re_lending_ratio_pct", "Dư nợ Bất động sản (Effective)"),
            ("car_consolidated_pct", "CAR hợp nhất"),
            ("auditor_firm", "Công ty kiểm toán / soát xét"),
            ("explanation_pdf_url", "Công văn giải trình LNST"),
        ]:
            cov = int(d_lat[col].notna().sum())
            lines.append(f"- **{label} ({latest_p}):** {cov}/{len(d_lat)} ngân hàng")

        lines.extend(["", "## Độ phủ theo từng kỳ", ""])
        lines.append("| Kỳ | Số NH | VERIFIED | WARNING | FALLBACK/SCOPE | QUARANTINED | Nợ N2 | LDT | TPDN | BĐS |")
        lines.append("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
        for per in sorted(df["period_name"].unique()):
            dp = df[df["period_name"] == per]
            vc = dp["effective_dq_status"].value_counts()
            n_fb = int(vc.get("VERIFIED_H1_FALLBACK", 0) + vc.get("VERIFIED_PRIOR_FALLBACK", 0) + vc.get("VERIFIED_BANK_ONLY_SCOPE", 0))
            lines.append(
                f"| {per} | {len(dp)} | {int(vc.get('VERIFIED', 0))} | {int(vc.get('WARNING', 0))} | "
                f"{n_fb} | {int(vc.get('QUARANTINED', 0))} | "
                f"{int(dp['effective_group_2_ratio_pct'].notna().sum())} | "
                f"{int(dp['effective_accrued_interest_to_assets_pct'].notna().sum())} | "
                f"{int(dp['effective_corp_bond_to_loans_pct'].notna().sum())} | "
                f"{int(dp['effective_re_lending_ratio_pct'].notna().sum())} |"
            )

        lines.extend(["", f"## Bảng chi tiết từng ngân hàng ({latest_p})", ""])
        lines.append("| Ticker | DQ Gốc | Effective DQ | Diff % | N2 Eff (%) | LDT Eff (%) | TPDN Eff (%) [Src] | BĐS Eff (%) [Src] | CAR (%) | Kiểm toán |")
        lines.append("| :--- | :--- | :--- | ---: | ---: | ---: | :--- | :--- | ---: | :--- |")
        for _, r in d_lat.iterrows():
            tp_str = f"{r['effective_corp_bond_to_loans_pct']} [{r['corp_bond_source_period']}]" if pd.notna(r["effective_corp_bond_to_loans_pct"]) else "Chưa TM"
            re_str = f"{r['effective_re_lending_ratio_pct']} [{r['re_lending_source_period']}]" if pd.notna(r["effective_re_lending_ratio_pct"]) else "Chưa TM"
            lines.append(
                f"| {r['ticker']} | {r['dq_status']} | {r['effective_dq_status']} | "
                f"{r['loan_diff_pct'] if pd.notna(r['loan_diff_pct']) else '-'} | "
                f"{r['effective_group_2_ratio_pct'] if pd.notna(r['effective_group_2_ratio_pct']) else '-'} | "
                f"{r['effective_accrued_interest_to_assets_pct'] if pd.notna(r['effective_accrued_interest_to_assets_pct']) else '-'} | "
                f"{tp_str} | {re_str} | "
                f"{r['car_consolidated_pct'] if pd.notna(r['car_consolidated_pct']) else '-'} | "
                f"{r['auditor_firm'] or '-'} ({r['auditor_opinion'] or '-'}) |"
            )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    logger.info("Wrote audit report -> %s", out_path)


def _upsert_to_postgres(df: pd.DataFrame) -> None:
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute(DDL_SQL)
        cur.execute(EFFECTIVE_COLUMNS_ALTER_SQL)
        sql = """
        INSERT INTO mart_camels.fact_pdf_financial_notes (
            bank_sk, ticker, fiscal_year, fiscal_quarter, period_name, dq_status, loan_diff_pct,
            group_1_bn, group_2_bn, group_3_bn, group_4_bn, group_5_bn, pdf_loans_sum_bn, db_gross_loans_bn,
            group_2_ratio_pct, npl_pdf_ratio_pct, accrued_interest_bn, accrued_interest_to_assets_pct,
            corporate_bonds_bn, corp_bond_to_loans_pct, real_estate_loans_bn, re_lending_ratio_pct,
            car_consolidated_pct, car_tier1_pct, car_source_period,
            auditor_firm, auditor_opinion, emphasis_summary, auditor_source_period,
            lnst_yoy_direction, lnst_change_pct, lnst_variance_reasons, citations,
            source_pdf_url, auditor_pdf_url, explanation_pdf_url, model_used,
            effective_period, effective_dq_status,
            effective_group_2_ratio_pct, effective_npl_pdf_ratio_pct, effective_accrued_interest_to_assets_pct,
            effective_corp_bond_to_loans_pct, corp_bond_source_period,
            effective_re_lending_ratio_pct, re_lending_source_period,
            h1_corp_bond_to_loans_pct, h1_re_lending_ratio_pct, updated_at
        ) VALUES (
            %(bank_sk)s, %(ticker)s, %(fiscal_year)s, %(fiscal_quarter)s, %(period_name)s, %(dq_status)s, %(loan_diff_pct)s,
            %(group_1_bn)s, %(group_2_bn)s, %(group_3_bn)s, %(group_4_bn)s, %(group_5_bn)s, %(pdf_loans_sum_bn)s, %(db_gross_loans_bn)s,
            %(group_2_ratio_pct)s, %(npl_pdf_ratio_pct)s, %(accrued_interest_bn)s, %(accrued_interest_to_assets_pct)s,
            %(corporate_bonds_bn)s, %(corp_bond_to_loans_pct)s, %(real_estate_loans_bn)s, %(re_lending_ratio_pct)s,
            %(car_consolidated_pct)s, %(car_tier1_pct)s, %(car_source_period)s,
            %(auditor_firm)s, %(auditor_opinion)s, %(emphasis_summary)s, %(auditor_source_period)s,
            %(lnst_yoy_direction)s, %(lnst_change_pct)s, %(lnst_variance_reasons_json)s::jsonb, %(citations_json)s::jsonb,
            %(source_pdf_url)s, %(auditor_pdf_url)s, %(explanation_pdf_url)s, %(model_used)s,
            %(effective_period)s, %(effective_dq_status)s,
            %(effective_group_2_ratio_pct)s, %(effective_npl_pdf_ratio_pct)s, %(effective_accrued_interest_to_assets_pct)s,
            %(effective_corp_bond_to_loans_pct)s, %(corp_bond_source_period)s,
            %(effective_re_lending_ratio_pct)s, %(re_lending_source_period)s,
            %(h1_corp_bond_to_loans_pct)s, %(h1_re_lending_ratio_pct)s, NOW()
        )
        ON CONFLICT (bank_sk, fiscal_year, fiscal_quarter) DO UPDATE SET
            dq_status = EXCLUDED.dq_status,
            loan_diff_pct = EXCLUDED.loan_diff_pct,
            group_1_bn = EXCLUDED.group_1_bn,
            group_2_bn = EXCLUDED.group_2_bn,
            group_3_bn = EXCLUDED.group_3_bn,
            group_4_bn = EXCLUDED.group_4_bn,
            group_5_bn = EXCLUDED.group_5_bn,
            pdf_loans_sum_bn = EXCLUDED.pdf_loans_sum_bn,
            db_gross_loans_bn = EXCLUDED.db_gross_loans_bn,
            group_2_ratio_pct = EXCLUDED.group_2_ratio_pct,
            npl_pdf_ratio_pct = EXCLUDED.npl_pdf_ratio_pct,
            accrued_interest_bn = EXCLUDED.accrued_interest_bn,
            accrued_interest_to_assets_pct = EXCLUDED.accrued_interest_to_assets_pct,
            corporate_bonds_bn = EXCLUDED.corporate_bonds_bn,
            corp_bond_to_loans_pct = EXCLUDED.corp_bond_to_loans_pct,
            real_estate_loans_bn = EXCLUDED.real_estate_loans_bn,
            re_lending_ratio_pct = EXCLUDED.re_lending_ratio_pct,
            car_consolidated_pct = EXCLUDED.car_consolidated_pct,
            car_tier1_pct = EXCLUDED.car_tier1_pct,
            car_source_period = EXCLUDED.car_source_period,
            auditor_firm = EXCLUDED.auditor_firm,
            auditor_opinion = EXCLUDED.auditor_opinion,
            emphasis_summary = EXCLUDED.emphasis_summary,
            auditor_source_period = EXCLUDED.auditor_source_period,
            lnst_yoy_direction = EXCLUDED.lnst_yoy_direction,
            lnst_change_pct = EXCLUDED.lnst_change_pct,
            lnst_variance_reasons = EXCLUDED.lnst_variance_reasons,
            citations = EXCLUDED.citations,
            source_pdf_url = EXCLUDED.source_pdf_url,
            auditor_pdf_url = EXCLUDED.auditor_pdf_url,
            explanation_pdf_url = EXCLUDED.explanation_pdf_url,
            model_used = EXCLUDED.model_used,
            effective_period = EXCLUDED.effective_period,
            effective_dq_status = EXCLUDED.effective_dq_status,
            effective_group_2_ratio_pct = EXCLUDED.effective_group_2_ratio_pct,
            effective_npl_pdf_ratio_pct = EXCLUDED.effective_npl_pdf_ratio_pct,
            effective_accrued_interest_to_assets_pct = EXCLUDED.effective_accrued_interest_to_assets_pct,
            effective_corp_bond_to_loans_pct = EXCLUDED.effective_corp_bond_to_loans_pct,
            corp_bond_source_period = EXCLUDED.corp_bond_source_period,
            effective_re_lending_ratio_pct = EXCLUDED.effective_re_lending_ratio_pct,
            re_lending_source_period = EXCLUDED.re_lending_source_period,
            h1_corp_bond_to_loans_pct = EXCLUDED.h1_corp_bond_to_loans_pct,
            h1_re_lending_ratio_pct = EXCLUDED.h1_re_lending_ratio_pct,
            updated_at = NOW();
        """
        for rec in df.to_dict(orient="records"):
            clean_rec = {k: (None if pd.isna(v) else v) for k, v in rec.items()}
            cur.execute(sql, clean_rec)
        conn.commit()
        logger.info("Upserted %d rows into mart_camels.fact_pdf_financial_notes", len(df))
    finally:
        conn.close()
