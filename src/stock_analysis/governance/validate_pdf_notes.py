"""Cross-Check Data Quality Validator for Gemini-extracted PDF Notes (Silver DQ).

Normalizes all monetary metrics to Billion VND (Tỷ VND), cross-checks loan
classification totals against PostgreSQL mart_camels.fact_quarterly_financial_statements,
validates domain bounds & citations, and quarantines failed records.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from stock_analysis.common.paths import (
    QUARANTINE_PDF_DIR,
    SILVER_PDF_DIR,
    get_db_connection,
    setup_logger,
)

logger = setup_logger("validate_pdf_notes")

UNIT_TO_BILLION_DIVISOR = {
    "VND": 1e9,
    "THOUSAND_VND": 1e6,
    "MILLION_VND": 1e3,
    "BILLION_VND": 1.0,
}


def _parse_period(period: str) -> Tuple[int, int]:
    m = re.match(r"^(\d{4})Q([1-4])$", period)
    if m:
        return int(m.group(1)), int(m.group(2))
    m = re.match(r"^(\d{4})H1$", period)
    if m:
        return int(m.group(1)), 2
    m = re.match(r"^(\d{4})FY$", period)
    if m:
        return int(m.group(1)), 4
    raise ValueError(f"Unsupported period format: {period}")


def _to_bn(val: Optional[float], unit: str) -> Optional[float]:
    if val is None:
        return None
    div = UNIT_TO_BILLION_DIVISOR.get(unit)
    if not div:
        return None
    return round(float(val) / div, 3)


def _fetch_db_loan_benchmarks() -> Dict[Tuple[str, int, int], Dict[str, float]]:
    """Fetch net_loans, gross_loans, total_assets (in Billion VND) from PostgreSQL."""
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT b.ticker,
                   f.fiscal_year,
                   f.fiscal_quarter,
                   f.loans_to_customers,
                   f.provision_for_credit_losses,
                   f.total_assets
            FROM mart_camels.fact_quarterly_financial_statements f
            JOIN master_data.dim_bank b ON f.bank_sk = b.bank_sk
            WHERE f.fiscal_year >= 2024
            """
        )
        bench: Dict[Tuple[str, int, int], Dict[str, float]] = {}
        for ticker, fy, fq, net_loans, prov_bs, assets in cur.fetchall():
            net_bn = float(net_loans) / 1e9 if net_loans is not None else 0.0
            prov_abs_bn = abs(float(prov_bs)) / 1e9 if prov_bs is not None else 0.0
            gross_bn = net_bn + prov_abs_bn
            assets_bn = float(assets) / 1e9 if assets is not None else 0.0
            bench[(ticker, int(fy), int(fq))] = {
                "net_loans_db_bn": round(net_bn, 3),
                "gross_loans_db_bn": round(gross_bn, 3),
                "total_assets_db_bn": round(assets_bn, 3),
            }
        return bench
    finally:
        conn.close()


def _infer_unit_from_db(raw_total: Optional[float], db_gross_bn: float) -> Optional[str]:
    """Fallback unit check if reported_unit is UNKNOWN or obviously mislabeled by 10^3."""
    if not raw_total or raw_total <= 0 or db_gross_bn <= 0:
        return None
    best_unit = None
    best_err = 999.0
    for unit, div in UNIT_TO_BILLION_DIVISOR.items():
        val_bn = raw_total / div
        err = abs(val_bn - db_gross_bn) / db_gross_bn
        if err < best_err:
            best_err = err
            best_unit = unit
    return best_unit if best_err <= 0.15 else None


def validate_silver_records(
    tickers: Optional[List[str]] = None,
    periods: Optional[List[str]] = None,
) -> List[Dict[str, Any]]:
    """Validate all Silver JSON files, attach DQ metrics & normalized Billion VND values."""
    QUARANTINE_PDF_DIR.mkdir(parents=True, exist_ok=True)
    target_tickers = {t.upper() for t in tickers} if tickers else None
    target_periods = set(periods) if periods else None
    bench = _fetch_db_loan_benchmarks()

    validated: List[Dict[str, Any]] = []
    for p in sorted(SILVER_PDF_DIR.glob("*.json")):
        if p.name.endswith("_validated.json"):
            continue
        raw_rec = json.loads(p.read_text(encoding="utf-8"))
        meta = raw_rec.get("_meta", {})
        data = raw_rec.get("data", {})
        ticker = meta.get("ticker", "")
        period = meta.get("period", "")
        doc_type = meta.get("doc_type", "")
        if target_tickers and ticker not in target_tickers:
            continue
        if target_periods and period not in target_periods:
            continue

        if doc_type == "GIAI_TRINH_Q3":
            reasons = data.get("key_reasons") or []
            url = meta.get("source_pdf_url", "")
            ok_url = url.startswith("http")
            dq_status = "VERIFIED" if (reasons and ok_url) else "WARNING"
            validated_rec = {
                "_meta": meta,
                "data": data,
                "dq": {
                    "dq_status": dq_status,
                    "issues": [] if dq_status == "VERIFIED" else ["Empty reasons or invalid URL"],
                },
            }
            out_v = SILVER_PDF_DIR / f"{p.stem}_validated.json"
            out_v.write_text(json.dumps(validated_rec, ensure_ascii=False, indent=2), encoding="utf-8")
            validated.append(validated_rec)
            continue

        fy, fq = _parse_period(period)
        db_ref = bench.get((ticker, fy, fq), {})
        db_gross_bn = db_ref.get("gross_loans_db_bn", 0.0)
        db_net_bn = db_ref.get("net_loans_db_bn", 0.0)
        db_assets_bn = db_ref.get("total_assets_db_bn", 0.0)

        lq = data.get("loan_quality_tt11") or {}
        unit = data.get("reported_unit", "UNKNOWN")
        groups = [
            lq.get("group_1_standard"),
            lq.get("group_2_special_mention"),
            lq.get("group_3_substandard"),
            lq.get("group_4_doubtful"),
            lq.get("group_5_loss"),
        ]
        raw_sum = sum(g for g in groups if g is not None) if any(g is not None for g in groups) else None
        raw_total = lq.get("total_customer_loans_classified") or raw_sum

        issues: List[str] = []
        # Check if Gemini unit was misclassified or Vietnamese thousands-dot caused 1000x shift
        if raw_total and db_gross_bn > 0:
            if unit == "UNKNOWN":
                inferred = _infer_unit_from_db(raw_total, db_gross_bn)
                if inferred:
                    issues.append(f"Unit inferred as {inferred} from UNKNOWN")
                    unit = inferred
            else:
                cur_val_bn = _to_bn(raw_total, unit)
                if cur_val_bn and abs(cur_val_bn - db_gross_bn) / db_gross_bn > 0.50:
                    inferred = _infer_unit_from_db(raw_total, db_gross_bn)
                    if inferred and inferred != unit:
                        issues.append(f"Auto-corrected unit scale from {unit} to {inferred} (VN dot-separator check)")
                        unit = inferred

        g1 = _to_bn(lq.get("group_1_standard"), unit)
        g2 = _to_bn(lq.get("group_2_special_mention"), unit)
        g3 = _to_bn(lq.get("group_3_substandard"), unit)
        g4 = _to_bn(lq.get("group_4_doubtful"), unit)
        g5 = _to_bn(lq.get("group_5_loss"), unit)
        pdf_total_bn = _to_bn(raw_total, unit)
        pdf_sum_bn = round(sum(x for x in (g1, g2, g3, g4, g5) if x is not None), 3) if any(
            x is not None for x in (g1, g2, g3, g4, g5)
        ) else None

        accrued_bn = _to_bn((data.get("accrued_interest_receivable") or {}).get("value"), unit)
        corp_bonds_bn = _to_bn((data.get("corporate_bonds") or {}).get("total_corporate_bonds"), unit)
        corp_bonds_prov_bn = _to_bn((data.get("corporate_bonds") or {}).get("corporate_bonds_provision"), unit)
        re_loans_bn = _to_bn((data.get("real_estate_lending") or {}).get("real_estate_loans"), unit)
        const_loans_bn = _to_bn((data.get("real_estate_lending") or {}).get("construction_loans"), unit)
        sector_total_bn = _to_bn((data.get("real_estate_lending") or {}).get("total_loans_by_sector"), unit)

        car_pct = (data.get("capital_adequacy_car") or {}).get("car_consolidated_pct")
        car_t1_pct = (data.get("capital_adequacy_car") or {}).get("car_tier1_pct")

        # Cross-check against DB loans
        compare_val = pdf_sum_bn or pdf_total_bn
        diff_pct: Optional[float] = None
        matched_against = None
        if compare_val and db_gross_bn > 0:
            err_gross = abs(compare_val - db_gross_bn) / db_gross_bn * 100.0
            err_net = abs(compare_val - db_net_bn) / db_net_bn * 100.0 if db_net_bn > 0 else 999.0
            if err_gross <= err_net:
                diff_pct = round(err_gross, 3)
                matched_against = "gross_loans_db_bn"
            else:
                diff_pct = round(err_net, 3)
                matched_against = "net_loans_db_bn"

        # Ratios
        denom_loans = pdf_sum_bn or pdf_total_bn or db_gross_bn
        g2_ratio = round(g2 / denom_loans * 100.0, 3) if (g2 is not None and denom_loans) else None
        npl_sum = (
            sum(x for x in (g3, g4, g5) if x is not None)
            if any(x is not None for x in (g3, g4, g5))
            else None
        )
        npl_ratio_pdf = round(npl_sum / denom_loans * 100.0, 3) if (npl_sum is not None and denom_loans) else None
        accrued_ratio = round(accrued_bn / db_assets_bn * 100.0, 3) if (accrued_bn is not None and db_assets_bn > 0) else None
        corp_bond_ratio = round(corp_bonds_bn / denom_loans * 100.0, 3) if (corp_bonds_bn is not None and denom_loans) else None
        re_denom = sector_total_bn or denom_loans
        re_ratio = round(re_loans_bn / re_denom * 100.0, 3) if (re_loans_bn is not None and re_denom) else None

        # DQ Gate rules
        dq_status = "VERIFIED"
        if not str(meta.get("source_pdf_url", "")).startswith("http"):
            issues.append("Missing valid source_pdf_url")
            dq_status = "QUARANTINED"

        if compare_val is None:
            issues.append("Loan quality TT11 missing in PDF extraction")
            if dq_status != "QUARANTINED":
                dq_status = "WARNING"
        elif diff_pct is not None:
            # Legitimate consolidated subsidiary scope difference (e.g. bank TT11 loans exclude margin lending at securities subsidiary)
            sector_matches = (
                sector_total_bn is not None
                and compare_val > 0
                and abs(sector_total_bn - compare_val) / compare_val <= 0.015
            )
            sum_matches_total = (
                pdf_sum_bn is not None
                and pdf_total_bn is not None
                and pdf_total_bn > 0
                and abs(pdf_sum_bn - pdf_total_bn) / pdf_total_bn <= 0.010
            )
            if compare_val < db_net_bn and 2.5 < diff_pct <= 12.0 and (sector_matches or sum_matches_total):
                issues.append(
                    f"Bank-only TT11 credit classification scope (excludes non-bank subsidiary lending such as securities margin loans; diff={diff_pct:.2f}%)"
                )
                if dq_status == "VERIFIED":
                    dq_status = "VERIFIED_BANK_ONLY_SCOPE"
            elif compare_val > db_gross_bn * 1.05 or diff_pct > 12.0:
                issues.append(
                    f"Loan total mismatch vs DB: PDF={compare_val:,.1f}B vs DB_gross={db_gross_bn:,.1f}B (diff={diff_pct:.2f}%)"
                )
                dq_status = "QUARANTINED"
            elif diff_pct > 5.0:
                issues.append(
                    f"Loan total mismatch vs DB: PDF={compare_val:,.1f}B vs DB_gross={db_gross_bn:,.1f}B (diff={diff_pct:.2f}%)"
                )
                dq_status = "QUARANTINED"
            elif diff_pct > 2.5:
                issues.append(f"Minor loan diff vs DB: {diff_pct:.2f}%")
                if dq_status == "VERIFIED":
                    dq_status = "WARNING"

        if g2_ratio is not None and not (0.0 <= g2_ratio <= 15.0):
            issues.append(f"Group 2 ratio out of bounds [0, 15]%: {g2_ratio}%")
            dq_status = "QUARANTINED"

        if car_pct is not None and not (6.0 <= float(car_pct) <= 35.0):
            issues.append(f"CAR out of bounds [6, 35]%: {car_pct}%")
            dq_status = "QUARANTINED"

        if accrued_ratio is not None and not (0.0 <= float(accrued_ratio) <= 25.0):
            issues.append(f"Accrued interest/assets out of bounds [0, 25]%: {accrued_ratio}% (cleared)")
            accrued_bn = None
            accrued_ratio = None

        if corp_bond_ratio is not None and float(corp_bond_ratio) > 50.0:
            issues.append(f"Corp bond/loans extreme ({corp_bond_ratio:.2f}% > 50%): cleared for manual review")
            corp_bonds_bn = None
            corp_bond_ratio = None
        elif corp_bond_ratio is not None and float(corp_bond_ratio) > 30.0:
            issues.append(f"High corporate bond ratio ({corp_bond_ratio:.2f}% > 30%): verify TCKT vs TCTD lines on source PDF")

        if re_ratio is not None and not (0.0 <= float(re_ratio) <= 100.0):
            issues.append(f"Real estate ratio out of bounds [0, 100]%: {re_ratio}% (cleared)")
            re_loans_bn = None
            re_ratio = None

        if g2 is not None and not lq.get("page_number"):
            issues.append("Missing page_number citation for loan_quality_tt11")
            if dq_status == "VERIFIED":
                dq_status = "WARNING"

        normalized = {
            "unit_normalized": "BILLION_VND",
            "group_1_bn": g1,
            "group_2_bn": g2,
            "group_3_bn": g3,
            "group_4_bn": g4,
            "group_5_bn": g5,
            "pdf_loans_sum_bn": pdf_sum_bn,
            "pdf_loans_total_bn": pdf_total_bn,
            "accrued_interest_bn": accrued_bn,
            "corporate_bonds_bn": corp_bonds_bn,
            "corporate_bonds_provision_bn": corp_bonds_prov_bn,
            "real_estate_loans_bn": re_loans_bn,
            "construction_loans_bn": const_loans_bn,
            "car_consolidated_pct": car_pct,
            "car_tier1_pct": car_t1_pct,
            "group_2_ratio_pct": g2_ratio,
            "npl_pdf_ratio_pct": npl_ratio_pdf,
            "accrued_interest_to_assets_pct": accrued_ratio,
            "corp_bond_to_loans_pct": corp_bond_ratio,
            "re_lending_ratio_pct": re_ratio,
        }

        validated_rec = {
            "_meta": meta,
            "data": data,
            "normalized_bn": normalized,
            "dq": {
                "dq_status": dq_status,
                "db_gross_loans_bn": db_gross_bn,
                "db_net_loans_bn": db_net_bn,
                "db_total_assets_bn": db_assets_bn,
                "matched_against": matched_against,
                "loan_diff_pct": diff_pct,
                "issues": issues,
            },
        }

        out_v = SILVER_PDF_DIR / f"{p.stem}_validated.json"
        out_v.write_text(json.dumps(validated_rec, ensure_ascii=False, indent=2), encoding="utf-8")

        if dq_status == "QUARANTINED":
            q_path = QUARANTINE_PDF_DIR / f"{p.stem}_quarantine.json"
            q_path.write_text(json.dumps(validated_rec, ensure_ascii=False, indent=2), encoding="utf-8")
            logger.warning("QUARANTINED %s: %s", p.stem, "; ".join(issues))
        else:
            logger.info(
                "Validated %s -> %s (diff=%.2f%%, G2=%.2f%%)",
                p.stem,
                dq_status,
                diff_pct if diff_pct is not None else -1.0,
                g2_ratio if g2_ratio is not None else -1.0,
            )

        validated.append(validated_rec)

    return validated
