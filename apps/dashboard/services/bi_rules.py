"""Shared Business Intelligence rules, YAML metric dictionary loader, and data-hygiene helpers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import streamlit as st
import yaml

try:
    from stock_analysis.common.paths import BRONZE_PDF_DIR, CODE_ROOT, CONFIG_DIR
except Exception:
    CODE_ROOT = Path(__file__).resolve().parents[3]
    CONFIG_DIR = CODE_ROOT / "config"
    BRONZE_PDF_DIR = CODE_ROOT.parent / "DataLake" / "01_bronze" / "02_unstructured" / "bctc_pdf"

METRICS_YAML_PATH = CONFIG_DIR / "contracts" / "metrics_dictionary.yaml"

PB_VALUATION_DATE_STR = "11/11/2026"
MISSING_QUARTER_2021Q2 = "2021Q2"
SMALL_GROUP_THRESHOLD = 5

# Canonical display labels for the 4 dim_bank tier_group segments
TIER_LABELS: Dict[str, str] = {
    "STATE_BIG4": "Quốc doanh niêm yết (3 NH)",
    "TIER1_PRIVATE": "TMCP Lớn (6 NH)",
    "TIER2_MIDCAP": "TMCP Trung bình (9 NH)",
    "TIER3_SMALL": "TMCP Nhỏ (9 NH)",
}
TIER_FULL_LABELS: Dict[str, str] = {
    "STATE_BIG4": "Quốc doanh niêm yết (3 NH: BID, VCB, CTG)",
    "TIER1_PRIVATE": "TMCP Lớn (6 NH)",
    "TIER2_MIDCAP": "TMCP Trung bình (9 NH)",
    "TIER3_SMALL": "TMCP Nhỏ (9 NH)",
}
TIER_ORDER: List[str] = ["STATE_BIG4", "TIER1_PRIVATE", "TIER2_MIDCAP", "TIER3_SMALL"]
TIER_COLORS: Dict[str, str] = {
    "STATE_BIG4": "#0F3D5E",
    "TIER1_PRIVATE": "#0D9488",
    "TIER2_MIDCAP": "#D97706",
    "TIER3_SMALL": "#64748B",
}

DISCLOSURE_KEYWORD_GROUPS: Dict[str, str] = {
    "Tất cả": "",
    "Tăng vốn & Phát hành": "tăng vốn|phát hành|chào bán|niêm yết bổ sung",
    "Cổ tức": "cổ tức|chia thưởng|chốt quyền",
    "Nhân sự": "bổ nhiệm|miễn nhiệm|từ nhiệm|nhân sự|hđqt|tổng giám đốc|chủ tịch",
    "Xử phạt": "xử phạt|vi phạm|nhắc nhở",
    "Trái phiếu": "trái phiếu",
    "BCTC & Giải trình": "báo cáo tài chính|bctc|giải trình|soát xét|kiểm toán",
}


def map_tier_label(tier_group: Any, full: bool = False) -> str:
    key = str(tier_group or "").strip()
    mapping = TIER_FULL_LABELS if full else TIER_LABELS
    return mapping.get(key, key or "Khác")


@st.cache_data(ttl=3600, show_spinner=False)
def load_metrics_dictionary() -> Dict[str, Dict[str, Any]]:
    """Load metrics metadata directly from config/contracts/metrics_dictionary.yaml."""
    if not METRICS_YAML_PATH.exists():
        return {}
    try:
        raw = yaml.safe_load(METRICS_YAML_PATH.read_text(encoding="utf-8")) or {}
        metrics = raw.get("metrics", {})
        return metrics if isinstance(metrics, dict) else {}
    except Exception:
        return {}


def get_metric_info(metric_key: str) -> Dict[str, Any]:
    d = load_metrics_dictionary()
    return d.get(metric_key.upper(), {})


def get_metric_tooltip(metric_key: str, fallback: str = "") -> str:
    info = get_metric_info(metric_key)
    if not info:
        return fallback
    parts = [info.get("description", "")]
    if info.get("formula"):
        parts.append(f"Công thức: {info['formula']}")
    if info.get("caveat"):
        parts.append(f"Lưu ý: {info['caveat']}")
    return " | ".join(p for p in parts if p)


def compute_waterfall_components(row: Dict[str, Any]) -> Dict[str, float]:
    """
    Compute exact non-double-counted P&L waterfall in Billion VND:
      NII + NFI + FX + Securities + other_true = TOI
      TOI - abs(OPEX) = PPOP
      PPOP - prov_signed = PBT (matches PBT to 0.0B including VAB 2026Q3 reversal)
    """
    def _bn(val: Any) -> float:
        if val is None or pd.isna(val):
            return 0.0
        return float(val) / 1e9

    nii = _bn(row.get("net_interest_income"))
    nfi = _bn(row.get("net_fee_income"))
    fx = _bn(row.get("net_gain_fx"))
    sec = _bn(row.get("net_gain_securities"))
    toi = _bn(row.get("total_operating_income"))
    other_true = toi - nii - nfi - fx - sec

    opex_abs = abs(_bn(row.get("general_and_admin_expenses")))
    ppop = toi - opex_abs
    pbt = _bn(row.get("net_profit_before_tax"))
    npat = _bn(row.get("net_profit_after_tax"))

    # Signed provision: positive = expense charge, negative = reversal (e.g. VAB 2026Q3)
    prov_signed_raw = row.get("provision_expense_signed")
    if prov_signed_raw is not None and pd.notna(prov_signed_raw):
        prov_signed = float(prov_signed_raw) / 1e9
        # Reconcile any minor rounding discrepancy so waterfall closes strictly on PBT
        if abs((ppop - prov_signed) - pbt) > 0.5:
            prov_signed = ppop - pbt
    else:
        prov_signed = ppop - pbt

    prov_to_ppop_pct = (prov_signed / ppop * 100.0) if ppop > 1e-6 else np.nan
    return {
        "nii": round(nii, 2),
        "nfi": round(nfi, 2),
        "fx": round(fx, 2),
        "sec": round(sec, 2),
        "other_true": round(other_true, 2),
        "toi": round(toi, 2),
        "opex_abs": round(opex_abs, 2),
        "ppop": round(ppop, 2),
        "prov_signed": round(prov_signed, 2),
        "pbt": round(pbt, 2),
        "npat": round(npat, 2),
        "prov_to_ppop_pct": round(prov_to_ppop_pct, 1) if pd.notna(prov_to_ppop_pct) else np.nan,
    }


def get_pdf_valid_mask(df: pd.DataFrame, verified_only: bool = False) -> pd.Series:
    """
    Return boolean mask for rows eligible to enter 2026Q3 consolidated PDF medians & flag quantiles.
    - Always excludes OCB (VERIFIED_H1_FALLBACK), TCB (VERIFIED_BANK_ONLY_SCOPE), QUARANTINED, NO_BCTC.
    - When verified_only=True, keeps strictly effective_dq_status == 'VERIFIED' (21 banks).
    """
    if df.empty or "effective_dq_status" not in df.columns:
        return pd.Series(False, index=df.index)
    status = df["effective_dq_status"].fillna("").astype(str).str.upper()
    if verified_only:
        return status == "VERIFIED"
    excluded = {"VERIFIED_H1_FALLBACK", "VERIFIED_BANK_ONLY_SCOPE", "QUARANTINED", "NO_BCTC", ""}
    return ~status.isin(excluded)


def format_pdf_status_badge(effective_dq_status: Any, effective_period: Any = "2026Q3") -> str:
    st_u = str(effective_dq_status or "").strip().upper()
    per_s = str(effective_period or "").strip().upper() or "2026Q3"
    if not st_u or st_u in ("NAN", "NONE"):
        return "Kỳ lịch sử"
    if st_u == "VERIFIED":
        return f"✓ {per_s}"
    if st_u == "WARNING":
        return f"⚠ {per_s} (WARNING)"
    if st_u in ("VERIFIED_H1_FALLBACK", "VERIFIED_PRIOR_FALLBACK"):
        return f"Fallback ({per_s})"
    if st_u == "VERIFIED_BANK_ONLY_SCOPE":
        return "NH Mẹ (TCB)"
    if st_u == "QUARANTINED":
        return "Cách ly"
    return st_u


def format_pdf_na(val: Any, suffix: str = "%", source_period: Any = None, digits: int = 2) -> str:
    """Format PDF disclosure metric preserving NULL as 'N/A (Không TM)' (NEVER 0%)."""
    if val is None or pd.isna(val):
        return "N/A (Không TM)"
    txt = f"{float(val):.{digits}f}{suffix}"
    sp = str(source_period or "").strip().upper()
    if sp.endswith("H1"):
        txt += f" [{sp}]"
    return txt


def resolve_local_pdf_path(ticker: str, doc_kind: str = "BCTC_Q3", period: str = "2026Q3") -> Optional[Path]:
    """
    Resolve synced local PDF under DataLake/01_bronze/02_unstructured/bctc_pdf.
    doc_kind: 'BCTC_Q3' | 'BCTC_H1' | 'GIAI_TRINH_Q3' | 'BCTC_PERIOD'
    """
    tk = str(ticker or "").strip().upper()
    if not tk or not BRONZE_PDF_DIR.exists():
        return None
    per = str(period or "2026Q3").strip().upper()
    if doc_kind == "BCTC_PERIOD":
        q_dir = BRONZE_PDF_DIR / per
        if q_dir.exists():
            matches = sorted(q_dir.glob(f"{tk}_{per}_BCTC_*.pdf"))
            if matches:
                return matches[0]
        if per == "2026Q2":
            p_h1 = BRONZE_PDF_DIR / "2026H1" / f"{tk}_2026H1_BCTC_6T_SOATXET.pdf"
            if p_h1.exists():
                return p_h1
        return None
    mapping = {
        "BCTC_Q3": BRONZE_PDF_DIR / "2026Q3" / f"{tk}_2026Q3_BCTC_Q3.pdf",
        "BCTC_H1": BRONZE_PDF_DIR / "2026H1" / f"{tk}_2026H1_BCTC_6T_SOATXET.pdf",
        "GIAI_TRINH_Q3": BRONZE_PDF_DIR / "2026Q3" / f"{tk}_2026Q3_GIAI_TRINH_Q3.pdf",
    }
    p = mapping.get(doc_kind)
    if p is not None and p.exists():
        return p
    return None


def compute_adtv_20d(ohlcv_df: pd.DataFrame) -> pd.DataFrame:
    """Compute latest 20-session Average Daily Trading Value (ADTV, Billion VND/session) per bank."""
    if ohlcv_df.empty:
        return pd.DataFrame(columns=["ticker", "adtv_20d_bn"])
    df = ohlcv_df.sort_values(["ticker", "trading_date"]).copy()
    if "turnover_vnd" not in df.columns:
        df["turnover_vnd"] = df["close_price"] * df["volume"]
    tail20 = df.groupby("ticker", observed=False).tail(20)
    out = (
        tail20.groupby("ticker", observed=False)["turnover_vnd"]
        .mean()
        .div(1e9)
        .round(2)
        .reset_index()
        .rename(columns={"turnover_vnd": "adtv_20d_bn"})
    )
    out["ticker"] = out["ticker"].astype(str)
    return out


def compute_ppop_yoy(fs_df: pd.DataFrame, fiscal_year: int, fiscal_quarter: int) -> pd.DataFrame:
    """Compute PPOP = TOI - abs(OPEX) and its YoY % change for a target quarter."""
    if fs_df.empty:
        return pd.DataFrame(columns=["ticker", "ppop_bn", "ppop_yoy_pct"])
    cur = fs_df[(fs_df["fiscal_year"] == fiscal_year) & (fs_df["fiscal_quarter"] == fiscal_quarter)].copy()
    prev = fs_df[(fs_df["fiscal_year"] == fiscal_year - 1) & (fs_df["fiscal_quarter"] == fiscal_quarter)].copy()
    if cur.empty:
        return pd.DataFrame(columns=["ticker", "ppop_bn", "ppop_yoy_pct"])
    cur["ppop_cur"] = cur["total_operating_income"] - cur["general_and_admin_expenses"].abs()
    prev["ppop_prev"] = prev["total_operating_income"] - prev["general_and_admin_expenses"].abs()
    m = cur[["ticker", "ppop_cur"]].merge(prev[["ticker", "ppop_prev"]], on="ticker", how="left")
    m["ppop_bn"] = (m["ppop_cur"] / 1e9).round(2)
    m["ppop_yoy_pct"] = np.where(
        m["ppop_prev"].abs() > 1e6,
        ((m["ppop_cur"] - m["ppop_prev"]) / m["ppop_prev"].abs() * 100.0).round(2),
        np.nan,
    )
    return m[["ticker", "ppop_bn", "ppop_yoy_pct"]]


def deduplicate_disclosures(df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate (ticker, full_date, title) disclosure entries cleanly."""
    if df.empty:
        return df
    out = df.copy()
    date_col = "full_date" if "full_date" in out.columns else "public_date"
    out["_d_key"] = out[date_col].astype(str).str.slice(0, 10)
    out["_t_key"] = out["title"].astype(str).str.strip().str.lower()
    out = out.drop_duplicates(subset=["ticker", "_d_key", "_t_key"], keep="first")
    return out.drop(columns=["_d_key", "_t_key"]).reset_index(drop=True)


def compute_attention_flags(
    panel_df: pd.DataFrame,
    ratios_all: pd.DataFrame,
    fs_all: pd.DataFrame,
    pdf_df: pd.DataFrame,
    quarter_str: str,
    verified_only_pdf: bool = False,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Compute calibrated 5 attention signals on the BI layer (zero composite score):
      BCTC (all quarters):
        F1 (NPL): (NPL > median & +0.5pp YoY) OR NPL >= 3.0%
        F2 (LLR): (LLR < 100% & -15pp YoY) OR LLR < 50%
        F3 (NPAT): Quarterly NPAT YoY <= -10%
      PDF (2026Q3 only, excluding OCB & TCB from quantiles; optional 21 VERIFIED-only):
        F4 (Nợ nhóm 2): effective_group_2_ratio_pct >= Q75
        F5 (Lãi dự thu): effective_accrued_interest_to_assets_pct >= Q75
    """
    if panel_df.empty:
        return pd.DataFrame(), {}

    yr, qtr = int(quarter_str[:4]), int(quarter_str[-1])
    is_pdf_q = (
        "effective_group_2_ratio_pct" in panel_df.columns
        and int(panel_df["effective_group_2_ratio_pct"].notna().sum()) >= 10
    )

    r_yoy = ratios_all[(ratios_all["fiscal_year"] == yr - 1) & (ratios_all["fiscal_quarter"] == qtr)][
        ["ticker", "npl_ratio", "loan_loss_reserve_to_npls"]
    ].rename(columns={"npl_ratio": "yoy_npl", "loan_loss_reserve_to_npls": "yoy_llr"})

    df = panel_df.merge(r_yoy, on="ticker", how="left").copy()
    df["npl_yoy_pp"] = (df["npl_ratio"] - df["yoy_npl"]) * 100.0
    df["llr_yoy_pp"] = (df["loan_loss_reserve_to_npls"] - df["yoy_llr"]) * 100.0

    npl_med = float(df["npl_pct"].median()) if df["npl_pct"].notna().any() else np.nan
    llr_med = float(df["llr_pct"].median()) if df["llr_pct"].notna().any() else np.nan

    df["f1_npl"] = ((df["npl_pct"] > npl_med) & (df["npl_yoy_pp"] >= 0.5)) | (df["npl_pct"] >= 3.0)
    df["f2_llr"] = ((df["llr_pct"] < 100.0) & (df["llr_yoy_pp"] <= -15.0)) | (df["llr_pct"] < 50.0)
    df["f3_npat"] = df["npat_yoy_pct"] <= -10.0

    # Keep missing explicitly separate from False
    df["f1_npl"] = df["f1_npl"].where(df["npl_pct"].notna(), np.nan)
    df["f2_llr"] = df["f2_llr"].where(df["llr_pct"].notna(), np.nan)
    df["f3_npat"] = df["f3_npat"].where(df["npat_yoy_pct"].notna(), np.nan)

    g2_q75 = np.nan
    ldt_q75 = np.nan
    n_pdf_sample = 0

    if is_pdf_q and not pdf_df.empty:
        valid_mask = get_pdf_valid_mask(df, verified_only=verified_only_pdf)
        n_pdf_sample = int(valid_mask.sum())
        if n_pdf_sample >= 4:
            g2_q75 = float(df.loc[valid_mask, "effective_group_2_ratio_pct"].quantile(0.75))
            ldt_q75 = float(df.loc[valid_mask, "effective_accrued_interest_to_assets_pct"].quantile(0.75))
        df["f4_g2"] = np.where(
            valid_mask & df["effective_group_2_ratio_pct"].notna(),
            df["effective_group_2_ratio_pct"] >= g2_q75,
            np.nan,
        )
        df["f5_ldt"] = np.where(
            valid_mask & df["effective_accrued_interest_to_assets_pct"].notna(),
            df["effective_accrued_interest_to_assets_pct"] >= ldt_q75,
            np.nan,
        )
    else:
        df["f4_g2"] = np.nan
        df["f5_ldt"] = np.nan

    flag_cols_bctc = ["f1_npl", "f2_llr", "f3_npat"]
    flag_cols_pdf = ["f4_g2", "f5_ldt"]
    df["bctc_flags_count"] = df[flag_cols_bctc].apply(lambda s: s.fillna(False).astype(bool)).sum(axis=1)
    df["pdf_flags_count"] = df[flag_cols_pdf].apply(lambda s: s.fillna(False).astype(bool)).sum(axis=1)
    df["total_flags"] = df["bctc_flags_count"] + df["pdf_flags_count"]

    def _fmt_flag(flag_val: Any, detail: str) -> str:
        if flag_val is None or pd.isna(flag_val):
            return "Chưa đánh giá"
        return f"⚑ {detail}" if bool(flag_val) else "—"

    df["f1_label"] = [_fmt_flag(f, f"NPL {v:.2f}%") if pd.notna(v) else "Chưa đánh giá" for f, v in zip(df["f1_npl"], df["npl_pct"])]
    df["f2_label"] = [_fmt_flag(f, f"LLR {v:.0f}%") if pd.notna(v) else "Chưa đánh giá" for f, v in zip(df["f2_llr"], df["llr_pct"])]
    df["f3_label"] = [_fmt_flag(f, f"LNST {v:+.1f}%") if pd.notna(v) else "Chưa đánh giá" for f, v in zip(df["f3_npat"], df["npat_yoy_pct"])]
    df["f4_label"] = [
        _fmt_flag(f, f"N2 {v:.2f}%") if (pd.notna(f) and pd.notna(v)) else ("Chưa đánh giá" if is_pdf_q else "Chưa có PDF")
        for f, v in zip(df["f4_g2"], df["effective_group_2_ratio_pct"])
    ]
    df["f5_label"] = [
        _fmt_flag(f, f"LDT {v:.2f}%") if (pd.notna(f) and pd.notna(v)) else ("Chưa đánh giá" if is_pdf_q else "Chưa có PDF")
        for f, v in zip(df["f5_ldt"], df["effective_accrued_interest_to_assets_pct"])
    ]

    meta = {
        "quarter": quarter_str,
        "is_pdf_quarter": is_pdf_q,
        "median_npl_pct": round(npl_med, 2) if pd.notna(npl_med) else None,
        "median_llr_pct": round(llr_med, 1) if pd.notna(llr_med) else None,
        "g2_q75_pct": round(g2_q75, 2) if pd.notna(g2_q75) else None,
        "ldt_q75_pct": round(ldt_q75, 2) if pd.notna(ldt_q75) else None,
        "n_pdf_sample": n_pdf_sample,
        "n_banks_ge2_flags": int((df["total_flags"] >= 2).sum()),
    }
    df = df.sort_values(["total_flags", "npl_pct"], ascending=[False, False]).reset_index(drop=True)
    return df, meta


def compute_bank_strengths_risks(ticker: str, panel_df: pd.DataFrame) -> Tuple[List[str], List[str]]:
    """
    Derive 3 quantitative strengths and 3 quantitative watch points directly from real 27-bank percentiles.
    Zero subjective/AI hallucinated claims.
    """
    if panel_df.empty:
        return [], []
    sub = panel_df[panel_df["ticker"] == ticker.upper()]
    if sub.empty:
        return [], []
    row = sub.iloc[0]

    checks = [
        ("roe_pct", "ROE (TTM)", True, "{:.1f}%"),
        ("nim_pct", "Biên lãi NIM", True, "{:.2f}%"),
        ("cir_pct", "Hiệu quả chi phí CIR", False, "{:.1f}%"),
        ("casa_pct", "Tỷ lệ vốn rẻ CASA", True, "{:.1f}%"),
        ("npl_pct", "Tỷ lệ nợ xấu NPL", False, "{:.2f}%"),
        ("llr_pct", "Bộ đệm bao phủ LLR", True, "{:.0f}%"),
        ("loan_growth_yoy", "Tăng trưởng tín dụng YoY", True, "{:.1%}"),
        ("effective_group_2_ratio_pct", "Nợ nhóm 2 (Thuyết minh)", False, "{:.2f}%"),
        ("effective_accrued_interest_to_assets_pct", "Lãi dự thu / TTS", False, "{:.2f}%"),
    ]
    scored: List[Tuple[float, str]] = []
    for col, label, higher_good, fmt in checks:
        if col not in panel_df.columns or pd.isna(row.get(col)):
            continue
        s = pd.to_numeric(panel_df[col], errors="coerce").dropna()
        if len(s) < 5:
            continue
        val = float(row[col])
        pct = float((s <= val).mean() * 100.0) if higher_good else float((s >= val).mean() * 100.0)
        rank_pos = int((s > val).sum() + 1) if higher_good else int((s < val).sum() + 1)
        val_txt = fmt.format(val)
        scored.append((pct, f"**{label}:** {val_txt} (hạng {rank_pos}/{len(s)})"))

    scored.sort(key=lambda x: x[0], reverse=True)
    strengths = [txt for pct, txt in scored[:3] if pct >= 50.0]
    risks = [txt for pct, txt in reversed(scored[-3:]) if pct < 45.0]
    if not strengths and scored:
        strengths = [scored[0][1]]
    return strengths[:3], risks[:3]
