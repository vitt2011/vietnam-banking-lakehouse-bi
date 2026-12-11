"""Macro Lead-Lag econometric study (1D/3D/5D & 1W/2W/4W) with Newey-West HAC & FDR-BH."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd
import statsmodels.api as sm

from stock_analysis.common.paths import DATA_SNAPSHOT_DIR, QUANT_CACHE_DIR, setup_logger

logger = setup_logger("macro_lag_engine", "pipeline.log")

MACRO_SPECS = [
    {"col": "usdvnd_rate", "label": "Tỷ giá USD/VND (%)", "diff_type": "pct"},
    {"col": "sbv_refinancing_rate", "label": "Lãi suất SBV (đpt %)", "diff_type": "diff"},
    {"col": "vnreal_close", "label": "Chỉ số BĐS VNREAL (%)", "diff_type": "pct"},
    {"col": "dxy_close", "label": "Chỉ số USD DXY (%)", "diff_type": "pct"},
    {"col": "us10y_yield", "label": "Lợi suất TP Mỹ 10Y (đpt %)", "diff_type": "diff"},
    {"col": "brent_close", "label": "Giá dầu Brent (%)", "diff_type": "pct"},
    {"col": "gold_close", "label": "Giá vàng Gold (%)", "diff_type": "pct"},
]


def _fdr_bh(pvals: List[float]) -> List[float]:
    n = len(pvals)
    if n == 0:
        return []
    arr = np.asarray(pvals, dtype=float)
    order = np.argsort(arr)
    ranked = arr[order]
    adj = np.empty(n)
    prev = 1.0
    for i in range(n - 1, -1, -1):
        val = min(prev, ranked[i] * n / (i + 1))
        adj[i] = val
        prev = val
    out = np.empty(n)
    out[order] = np.clip(adj, 0.0, 1.0)
    return [round(float(x), 4) for x in out]


def _transform_macro(series: pd.Series, diff_type: str) -> pd.Series:
    if diff_type == "pct":
        return series.pct_change(fill_method=None) * 100.0
    return series.diff()


def _run_lagged_hac(y: pd.Series, x: pd.Series, lag: int, hac_lags: int) -> Dict[str, Any] | None:
    df = pd.DataFrame({"y": y, "x_lag": x.shift(lag)}).dropna()
    if len(df) < 60 or df["x_lag"].std() < 1e-8 or df["y"].std() < 1e-8:
        return None
    # Standardize X so beta = % bank return per 1 SD shock in macro factor
    x_std = (df["x_lag"] - df["x_lag"].mean()) / df["x_lag"].std()
    X = sm.add_constant(x_std)
    model = sm.OLS(df["y"], X).fit(cov_type="HAC", cov_kwds={"maxlags": hac_lags})
    beta = float(model.params["x_lag"])
    se = float(model.bse["x_lag"])
    t_stat = float(model.tvalues["x_lag"])
    p_val = float(model.pvalues["x_lag"])
    return {
        "n_obs": int(len(df)),
        "beta": round(beta, 4),
        "se": round(se, 4),
        "ci_low_95": round(beta - 1.96 * se, 4),
        "ci_high_95": round(beta + 1.96 * se, 4),
        "t_stat": round(t_stat, 3),
        "p_value_raw": round(p_val, 4),
    }


def run_macro_lag_study(save_json: bool = True) -> Dict[str, Any]:
    """Compute lagged HAC regressions across 7 macro series for daily (1D,3D,5D) and weekly (1W,2W,4W) horizons."""
    ohlcv = pd.read_parquet(DATA_SNAPSHOT_DIR / "ohlcv_daily.parquet")
    macro = pd.read_parquet(DATA_SNAPSHOT_DIR / "macro_daily.parquet")
    ohlcv["trading_date"] = pd.to_datetime(ohlcv["trading_date"])
    macro["trading_date"] = pd.to_datetime(macro["trading_date"])

    # Equal-weight 27-bank daily return (%)
    bank_ew_d = ohlcv.groupby("trading_date")["return_daily_pct"].mean().sort_index() * 100.0
    macro_d = macro.sort_values("trading_date").set_index("trading_date")

    # Weekly W-FRI compounded sector return (%) and end-of-week macro levels
    bank_ew_w = ((1.0 + bank_ew_d / 100.0).resample("W-FRI").prod() - 1.0) * 100.0
    macro_w = macro_d.resample("W-FRI").last()

    daily_lags = [("1D", 1), ("3D", 3), ("5D", 5)]
    weekly_lags = [("1W", 1), ("2W", 2), ("4W", 4)]
    all_lag_cols = [l[0] for l in daily_lags] + [l[0] for l in weekly_lags]

    records: List[Dict[str, Any]] = []
    for spec in MACRO_SPECS:
        col = spec["col"]
        if col not in macro_d.columns:
            continue
        x_d = _transform_macro(macro_d[col], spec["diff_type"])
        for lag_label, k in daily_lags:
            res = _run_lagged_hac(bank_ew_d, x_d, k, hac_lags=5)
            if res is not None:
                records.append({"variable": col, "label": spec["label"], "lag": lag_label, "freq": "D", **res})

        x_w = _transform_macro(macro_w[col], spec["diff_type"])
        for lag_label, k in weekly_lags:
            res = _run_lagged_hac(bank_ew_w, x_w, k, hac_lags=2)
            if res is not None:
                records.append({"variable": col, "label": spec["label"], "lag": lag_label, "freq": "W", **res})

    qvals = _fdr_bh([r["p_value_raw"] for r in records])
    for r, q in zip(records, qvals):
        r["fdr_q_value"] = q
        r["significant_fdr_10pct"] = bool(q < 0.10)

    # Build Heatmap matrix & Forest plot list (pick strongest |t_stat| lag per variable, plus canonical 2W lag)
    heatmap_matrix = []
    forest_plot = []
    for spec in MACRO_SPECS:
        col = spec["col"]
        sub = [r for r in records if r["variable"] == col]
        if not sub:
            continue
        by_lag = {r["lag"]: r for r in sub}
        heatmap_matrix.append(
            {
                "variable": col,
                "label": spec["label"],
                "cells": {lag: by_lag.get(lag) for lag in all_lag_cols},
            }
        )
        best = max(sub, key=lambda r: abs(r["t_stat"]))
        forest_plot.append(
            {
                "variable": col,
                "label": spec["label"],
                "best_lag": best["lag"],
                "beta": best["beta"],
                "ci_low_95": best["ci_low_95"],
                "ci_high_95": best["ci_high_95"],
                "t_stat": best["t_stat"],
                "p_value_raw": best["p_value_raw"],
                "fdr_q_value": best["fdr_q_value"],
                "significant_fdr_10pct": best["significant_fdr_10pct"],
                "n_obs": best["n_obs"],
            }
        )

    sig_records = [r for r in records if r["significant_fdr_10pct"]]
    strongest_sig = max(sig_records, key=lambda r: abs(r["t_stat"])) if sig_records else None

    payload = {
        "metadata": {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "target_series": "Equal-Weight 27-Bank Index Return (%)",
            "estimator": "OLS with Newey-West HAC SE (standardized 1-SD macro shock -> % bank return)",
            "fdr_method": "Benjamini-Hochberg across all (variable, lag) pairs",
            "lag_columns": all_lag_cols,
            "total_tests": len(records),
            "significant_count_fdr10": len(sig_records),
            "strongest_significant": strongest_sig,
        },
        "heatmap_matrix": heatmap_matrix,
        "forest_plot": forest_plot,
        "all_tests": records,
    }

    if save_json:
        QUANT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        out_path = QUANT_CACHE_DIR / "macro_lag_study.json"
        out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
        logger.info("Wrote %s (%d tests, %d sig@FDR10%%)", out_path, len(records), len(sig_records))
    return payload
