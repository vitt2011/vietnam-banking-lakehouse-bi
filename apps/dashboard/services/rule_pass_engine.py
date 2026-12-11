"""
Rule-Pass Scorecard Engine (0-8 Boolean Rules, NO subjective 0-100 weights) & Gordon Growth Simulator.
Enforces strict NaN safety and historical < 2026 PDF exclusion.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

STRATEGY_PRESETS: Dict[str, Dict[str, float]] = {
    "value_safe": {
        "max_ols_residual": -5.0,
        "max_pb": 1.60,
        "min_roe": 15.0,
        "min_nim": 3.0,
        "min_casa": 20.0,
        "max_npl": 2.2,
        "max_g2": 2.5,
        "min_llr": 80.0,
        "max_ldr": 95.0,
        "max_accrued": 1.8,
        "max_risk_expo": 30.0,
    },
    "growth_quality": {
        "max_ols_residual": 10.0,
        "max_pb": 2.20,
        "min_roe": 18.0,
        "min_nim": 3.5,
        "min_casa": 22.0,
        "max_npl": 2.0,
        "max_g2": 2.2,
        "min_llr": 90.0,
        "max_ldr": 98.0,
        "max_accrued": 1.6,
        "max_risk_expo": 30.0,
    },
    "deep_discount": {
        "max_ols_residual": -15.0,
        "max_pb": 1.15,
        "min_roe": 10.0,
        "min_nim": 2.5,
        "min_casa": 12.0,
        "max_npl": 3.0,
        "max_g2": 3.0,
        "min_llr": 60.0,
        "max_ldr": 105.0,
        "max_accrued": 2.2,
        "max_risk_expo": 35.0,
    },
}

PRESET_LABELS: Dict[str, str] = {
    "value_safe": "Rẻ & An toàn",
    "growth_quality": "Tăng trưởng Chất lượng",
    "deep_discount": "Chiết khấu Sâu",
    "custom": "Tùy chỉnh",
}


def safe_float(val: Any, default: Optional[float] = None) -> Optional[float]:
    """Explicit NaN/None guard; never uses truthy `val or 0.0`."""
    if val is None or pd.isna(val):
        return default
    return float(val)


def _pillar_badge(passed: int, total: int) -> str:
    if total == 1:
        return "🟢 1/1" if passed == 1 else "🔴 0/1"
    if passed >= 2:
        return "🟢 2/2"
    if passed == 1:
        return "🟡 1/2"
    return "🔴 0/2"


def evaluate_rule_pass(
    df_panel: pd.DataFrame,
    thresholds: Dict[str, float],
    fiscal_year: int,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Score each bank with boolean rules (NO arbitrary 0-100 weights):
    - 2026+: 8 rules across 4 pillars (2 rules/pillar). NULL PDF notes never unfairly fail R5/R7/R8.
    - < 2026: 7 historical quantitative rules (R1..R6 + R7_quant LDR) with clear pre-2026 note.
    """
    if df_panel.empty:
        return df_panel.copy(), {"pdf_available": fiscal_year >= 2026, "max_rules": 8 if fiscal_year >= 2026 else 7}

    pdf_available = fiscal_year >= 2026
    max_rules = 8 if pdf_available else 7
    rows: List[Dict[str, Any]] = []

    for _, r in df_panel.iterrows():
        ols_diff = safe_float(r.get("ols_residual_pct"))
        pb = safe_float(r.get("pb_ratio"))
        roe_pct = safe_float(r.get("roe_pct"))
        nim_pct = safe_float(r.get("nim_pct"))
        casa_pct = safe_float(r.get("casa_pct"))
        npl_pct = safe_float(r.get("npl_pct"))
        llr_pct = safe_float(r.get("llr_pct"))
        ldr_pct = safe_float(r.get("ldr_pct"))

        r1 = (ols_diff is not None) and (ols_diff <= thresholds["max_ols_residual"])
        r2 = (pb is not None) and (pb <= thresholds["max_pb"])
        r3 = (roe_pct is not None) and (roe_pct >= thresholds["min_roe"])
        r4 = ((nim_pct is not None) and (nim_pct >= thresholds["min_nim"])) or (
            (casa_pct is not None) and (casa_pct >= thresholds["min_casa"])
        )
        r6 = (llr_pct is not None) and (llr_pct >= thresholds["min_llr"])

        if pdf_available:
            eff_g2 = safe_float(r.get("effective_group_2_ratio_pct"))
            eff_acc = safe_float(r.get("effective_accrued_interest_to_assets_pct"))
            eff_tpbn = safe_float(r.get("effective_corp_bond_to_loans_pct"))
            eff_re = safe_float(r.get("effective_re_lending_ratio_pct"))
            eff_dq = str(r.get("effective_dq_status") or r.get("dq_status") or "NO_BCTC")
            eff_period = str(r.get("effective_period") or "2026Q3")
            tpbn_src = r.get("corp_bond_source_period")
            re_src = r.get("re_lending_source_period")

            # NULL-safe PDF rule checks (User Note #2)
            r5 = (npl_pct is not None) and (npl_pct <= thresholds["max_npl"]) and (
                eff_g2 is None or eff_g2 <= thresholds["max_g2"]
            )
            r7 = (ldr_pct is not None) and (ldr_pct <= thresholds["max_ldr"]) and (
                eff_acc is None or eff_acc <= thresholds["max_accrued"]
            )

            disclosed_parts = [v for v in (eff_tpbn, eff_re) if v is not None]
            disclosed_risk_sum = sum(disclosed_parts) if disclosed_parts else None
            r8 = (eff_dq != "QUARANTINED") and (
                disclosed_risk_sum is None or disclosed_risk_sum <= thresholds["max_risk_expo"]
            )

            if eff_tpbn is None and eff_re is None:
                risk_expo_label = "Chưa thuyết minh"
            else:
                src_tag = " (H1)" if ("2026H1" in (str(tpbn_src), str(re_src)) or eff_period == "2026H1") else ""
                risk_expo_label = f"{disclosed_risk_sum:.1f}%{src_tag}"

            g2_label = f"{eff_g2:.2f}%" if eff_g2 is not None else "Chưa thuyết minh"
            p1_cnt = int(r1) + int(r2)
            p2_cnt = int(r3) + int(r4)
            p3_cnt = int(r5) + int(r6)
            p4_cnt = int(r7) + int(r8)
            pass_cnt = p1_cnt + p2_cnt + p3_cnt + p4_cnt
            p4_badge = _pillar_badge(p4_cnt, 2)
        else:
            r5 = (npl_pct is not None) and (npl_pct <= thresholds["max_npl"])
            r7 = (ldr_pct is not None) and (ldr_pct <= thresholds["max_ldr"])
            r8 = None
            eff_g2 = None
            eff_dq = "PDF chỉ từ 2026"
            risk_expo_label = "PDF chỉ từ 2026"
            g2_label = "PDF chỉ từ 2026"
            p1_cnt = int(r1) + int(r2)
            p2_cnt = int(r3) + int(r4)
            p3_cnt = int(r5) + int(r6)
            p4_cnt = int(r7)
            pass_cnt = p1_cnt + p2_cnt + p3_cnt + p4_cnt
            p4_badge = _pillar_badge(p4_cnt, 1)

        # Valuation quadrant tag for Q2.1 Master cross-filter
        med_roe = safe_float(df_panel["roe_pct"].median(), 15.0) or 15.0
        is_cheap = (ols_diff is not None) and (ols_diff <= 0.0)
        is_strong_roe = (roe_pct is not None) and (roe_pct >= med_roe)
        if is_cheap and is_strong_roe:
            quadrant = "Rẻ + ROE Khỏe"
        elif (not is_cheap) and is_strong_roe:
            quadrant = "Đắt + ROE Khỏe"
        elif is_cheap and (not is_strong_roe):
            quadrant = "Rẻ + ROE Yếu"
        else:
            quadrant = "Đắt + ROE Yếu"

        row_dict = r.to_dict()
        row_dict.update(
            {
                "rule_r1": r1,
                "rule_r2": r2,
                "rule_r3": r3,
                "rule_r4": r4,
                "rule_r5": r5,
                "rule_r6": r6,
                "rule_r7": r7,
                "rule_r8": r8,
                "pass_count": pass_cnt,
                "max_rules": max_rules,
                "score_label": f"{pass_cnt}/{max_rules}",
                "badge_valuation": _pillar_badge(p1_cnt, 2),
                "badge_profit": _pillar_badge(p2_cnt, 2),
                "badge_asset": _pillar_badge(p3_cnt, 2),
                "badge_liquidity_pdf": p4_badge,
                "g2_display": g2_label,
                "risk_expo_display": risk_expo_label,
                "dq_display": eff_dq,
                "quadrant": quadrant,
            }
        )
        rows.append(row_dict)

    out = pd.DataFrame(rows)
    out = out.sort_values(
        ["pass_count", "ols_residual_pct"],
        ascending=[False, True],
        na_position="last",
    ).reset_index(drop=True)

    meta = {
        "pdf_available": pdf_available,
        "max_rules": max_rules,
        "historical_note": (
            None
            if pdf_available
            else "Lưu ý kỳ lịch sử: Dữ liệu Thuyết minh PDF chỉ có từ 2026 — Scorecard đang chấm trên 7 tiêu chí định lượng lịch sử."
        ),
    }
    return out, meta


def compute_gordon_sensitivity(
    roe_pct: Optional[float],
    actual_pb: Optional[float],
    ke_center: float = 14.0,
    g_center: float = 6.0,
) -> Dict[str, Any]:
    """
    Gordon Growth valuation: Fair P/B = (ROE - g) / (Ke - g).
    Returns None / 'N/A' cleanly whenever ROE/PB is NaN/None, ROE <= g, or Ke <= g + 1.0.
    """
    ke_grid = [round(ke_center + d, 1) for d in (-2.0, -1.0, 0.0, 1.0, 2.0)]
    g_grid = [round(g_center + d, 1) for d in (-2.0, -1.0, 0.0, 1.0, 2.0)]

    roe_clean = safe_float(roe_pct)
    pb_clean = safe_float(actual_pb)
    if roe_clean is None or pb_clean is None:
        return {
            "fair_pb": None,
            "margin_of_safety_pct": None,
            "ke_grid": ke_grid,
            "g_grid": g_grid,
            "z_matrix": [[None] * len(g_grid) for _ in ke_grid],
            "text_matrix": [["N/A"] * len(g_grid) for _ in ke_grid],
            "na_reason": "N/A (Thiếu dữ liệu ROE hoặc P/B)",
        }

    def _fair(roe: float, ke: float, g: float) -> Optional[float]:
        if ke <= g + 1.0 or roe <= g:
            return None
        return round((roe - g) / (ke - g), 3)

    fair_pb = _fair(roe_clean, ke_center, g_center)
    mos_pct = (
        round((fair_pb - pb_clean) / fair_pb * 100.0, 1)
        if (fair_pb is not None and fair_pb > 0 and pb_clean > 0)
        else None
    )

    z_matrix: List[List[Optional[float]]] = []
    text_matrix: List[List[str]] = []
    for ke_val in ke_grid:
        z_row: List[Optional[float]] = []
        t_row: List[str] = []
        for g_val in g_grid:
            fp = _fair(roe_clean, ke_val, g_val)
            if fp is None:
                z_row.append(None)
                t_row.append("N/A")
            else:
                z_row.append(fp)
                t_row.append(f"{fp:.2f}x")
        z_matrix.append(z_row)
        text_matrix.append(t_row)

    return {
        "fair_pb": fair_pb,
        "margin_of_safety_pct": mos_pct,
        "ke_grid": ke_grid,
        "g_grid": g_grid,
        "z_matrix": z_matrix,
        "text_matrix": text_matrix,
        "na_reason": None if fair_pb is not None else "N/A (ROE <= g hoặc Ke - g <= 1%)",
    }
