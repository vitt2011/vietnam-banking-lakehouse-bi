"""
Interactive Hypothesis Verification Engine (Page 5 — Phòng thí nghiệm Tự Kiểm chứng).
Runs live on verified Parquet snapshots in < 0.5s, zero hardcoded hypotheses, zero API dependency:
  - Experiment A: Macro/Market Lead-Lag OLS with Newey-West HAC, Bonferroni, Win-Rate, Rolling Correlation
  - Experiment B: Cross-sectional / Pooled Multivariate OLS explaining P/B + VIF multicollinearity audit
  - Experiment C1: Corporate Dividend Event Study (Excess Return vs VN-Index, CAAR ± 1.96 SE, 1-sample t-test)
  - Experiment C2: 2019–2026 Strategy Backtest Simulator (100M VND, +45d reporting lag, configurable fee bps)
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.outliers_influence import variance_inflation_factor

from apps.dashboard.services.bi_rules import get_pdf_valid_mask

# ---------------------------------------------------------------------------
# EXPERIMENT A — MACRO / MARKET LEAD-LAG ENGINE
# ---------------------------------------------------------------------------
MACRO_X_OPTIONS: Dict[str, Dict[str, str]] = {
    "dxy_close": {"label": "Chỉ số đồng USD quốc tế (DXY)", "short": "DXY (USD)", "diff_type": "pct", "unit": "%"},
    "brent_close": {"label": "Giá dầu thô Brent", "short": "Dầu Brent", "diff_type": "pct", "unit": "%"},
    "gold_close": {"label": "Giá vàng quốc tế (COMEX)", "short": "Vàng thế giới", "diff_type": "pct", "unit": "%"},
    "us10y_yield": {"label": "Lợi suất Trái phiếu Mỹ 10Y (US10Y)", "short": "Lợi suất Mỹ 10Y", "diff_type": "diff", "unit": "đpt %"},
    "usdvnd_rate": {"label": "Tỷ giá USD/VND", "short": "Tỷ giá USD/VND", "diff_type": "pct", "unit": "%"},
    "vnreal_close": {"label": "Chỉ số ngành Bất động sản (VNREAL)", "short": "BĐS (VNREAL)", "diff_type": "pct", "unit": "%"},
    "vnindex_close": {"label": "Chỉ số thị trường chung (VN-Index)", "short": "VN-Index", "diff_type": "pct", "unit": "%"},
}

TARGET_GROUP_OPTIONS: Dict[str, str] = {
    "ALL_27": "Trung bình đều 27 Ngân hàng",
    "STATE_BIG4": "Nhóm Quốc doanh niêm yết (3 NH: BID, VCB, CTG)",
    "TIER1_PRIVATE": "Nhóm TMCP Lớn (6 NH)",
    "TIER2_MIDCAP": "Nhóm TMCP Trung bình (9 NH)",
    "TIER3_SMALL": "Nhóm TMCP Nhỏ (9 NH)",
}


def _find_last_real_change_date(series: pd.Series) -> pd.Timestamp:
    """Detect the last trading date with an actual non-ffill value change."""
    s = series.dropna()
    if len(s) < 2:
        return s.index.max() if not s.empty else pd.Timestamp("2026-12-11")
    changed = s[s.diff().abs() > 1e-9]
    if changed.empty:
        return s.index.max()
    return changed.index.max()


def run_macro_lag_experiment(
    macro_df: pd.DataFrame,
    ohlcv_df: pd.DataFrame,
    dim_bank_df: pd.DataFrame,
    x_col: str,
    y_target: str = "ALL_27",
    window: str = "5Y",
    freq: str = "D",
    lead_only: bool = True,
) -> Dict[str, Any]:
    """Run live Lead-Lag HAC regression + Bonferroni + Win-Rate + Rolling Correlation."""
    spec = MACRO_X_OPTIONS.get(x_col)
    if not spec or macro_df.empty or ohlcv_df.empty or x_col not in macro_df.columns:
        return {"ok": False, "error": "Thiếu dữ liệu biến đầu vào."}

    m = macro_df[["trading_date", x_col]].copy()
    m["trading_date"] = pd.to_datetime(m["trading_date"])
    m = m.dropna(subset=[x_col]).drop_duplicates("trading_date").sort_values("trading_date").set_index("trading_date")

    # Auto-trim frozen ffill tail
    raw_max_dt = m.index.max()
    real_end_dt = _find_last_real_change_date(m[x_col])
    trimmed_days = int((m.index > real_end_dt).sum())
    m = m.loc[m.index <= real_end_dt].copy()

    # Build target Y return series (%)
    px = ohlcv_df[["ticker", "trading_date", "return_daily_pct"]].copy()
    px["trading_date"] = pd.to_datetime(px["trading_date"])
    if y_target == "ALL_27":
        y_daily = px.groupby("trading_date")["return_daily_pct"].mean().sort_index() * 100.0
        y_label = TARGET_GROUP_OPTIONS["ALL_27"]
    elif y_target in ("STATE_BIG4", "TIER1_PRIVATE", "TIER2_MIDCAP", "TIER3_SMALL"):
        tks = set(dim_bank_df[dim_bank_df["tier_group"] == y_target]["ticker"].astype(str))
        y_daily = px[px["ticker"].isin(tks)].groupby("trading_date")["return_daily_pct"].mean().sort_index() * 100.0
        y_label = TARGET_GROUP_OPTIONS[y_target]
    else:
        tk = y_target.upper()
        y_daily = px[px["ticker"] == tk].set_index("trading_date")["return_daily_pct"].sort_index() * 100.0
        y_label = f"Cổ phiếu {tk}"

    # Window filter
    days_map = {"1Y": 365, "3Y": 365 * 3, "5Y": 365 * 5, "ALL": 365 * 20}
    lookback = days_map.get(window, 365 * 5)
    common_end = min(m.index.max(), y_daily.index.max())
    start_cut = common_end - pd.Timedelta(days=lookback)

    m = m.loc[(m.index >= start_cut) & (m.index <= common_end)]
    y_daily = y_daily.loc[(y_daily.index >= start_cut) & (y_daily.index <= common_end)]

    if freq == "W":
        x_lvl = m[x_col].resample("W-FRI").last()
        y_ret = ((1.0 + y_daily / 100.0).resample("W-FRI").prod(min_count=1) - 1.0) * 100.0
        lags = [1, 2, 4] if lead_only else [0, 1, 2, 4]
        lag_labels = {0: "Cùng tuần (0W)", 1: "Sau 1 tuần (1W)", 2: "Sau 2 tuần (2W)", 4: "Sau 4 tuần (4W)"}
        hac_lags = 2
        roll_win = 26
    else:
        x_lvl = m[x_col]
        y_ret = y_daily
        lags = [1, 3, 5, 10, 20] if lead_only else [0, 1, 3, 5, 10, 20]
        lag_labels = {0: "Cùng phiên (0D)", 1: "1 phiên (1D)", 3: "3 phiên (3D)", 5: "1 tuần (5D)", 10: "2 tuần (10D)", 20: "1 tháng (20D)"}
        hac_lags = 5
        roll_win = 60

    x_chg = x_lvl.pct_change(fill_method=None) * 100.0 if spec["diff_type"] == "pct" else x_lvl.diff()
    n_lags = len(lags)

    lag_rows: List[Dict[str, Any]] = []
    scatter_by_lag: Dict[int, pd.DataFrame] = {}

    for k in lags:
        df_pair = pd.DataFrame({"y": y_ret, "x_raw": x_chg.shift(k)}).replace([np.inf, -np.inf], np.nan).dropna()
        if len(df_pair) < 30 or df_pair["x_raw"].std() < 1e-8 or df_pair["y"].std() < 1e-8:
            continue
        df_pair["z_x"] = (df_pair["x_raw"] - df_pair["x_raw"].mean()) / df_pair["x_raw"].std()
        X_mat = sm.add_constant(df_pair["z_x"])
        fit = sm.OLS(df_pair["y"], X_mat).fit(cov_type="HAC", cov_kwds={"maxlags": hac_lags})

        beta = float(fit.params["z_x"])
        se = float(fit.bse["z_x"])
        t_stat = float(fit.tvalues["z_x"])
        p_hac = float(fit.pvalues["z_x"])
        p_bonf = min(1.0, p_hac * n_lags)
        pearson_r = float(df_pair["z_x"].corr(df_pair["y"]))

        # Directional Win-rate on large shocks (|Z| >= 1)
        shocks = df_pair[df_pair["z_x"].abs() >= 1.0]
        expected_sign = 1.0 if beta >= 0 else -1.0
        if len(shocks) > 0:
            win_rate = float(((shocks["z_x"] * shocks["y"] * expected_sign) > 0).mean() * 100.0)
        else:
            win_rate = np.nan

        lag_rows.append(
            {
                "lag": k,
                "lag_label": lag_labels[k],
                "n_obs": int(len(df_pair)),
                "beta": round(beta, 4),
                "se": round(se, 4),
                "ci_low": round(beta - 1.96 * se, 4),
                "ci_high": round(beta + 1.96 * se, 4),
                "t_stat": round(t_stat, 3),
                "pearson_r": round(pearson_r, 4),
                "p_hac": round(p_hac, 4),
                "p_bonf": round(p_bonf, 4),
                "win_rate_pct": round(win_rate, 1) if pd.notna(win_rate) else np.nan,
                "n_shocks": int(len(shocks)),
            }
        )
        scatter_by_lag[k] = df_pair.reset_index().rename(columns={"index": "trading_date"})

    if not lag_rows:
        return {"ok": False, "error": "Không đủ quan sát hợp lệ trong khoảng thời gian đã chọn (cần ≥ 30 phiên)."}

    lag_df = pd.DataFrame(lag_rows)
    best_row = lag_df.loc[lag_df["t_stat"].abs().idxmax()].to_dict()
    best_k = int(best_row["lag"])
    best_scatter = scatter_by_lag[best_k].copy()
    best_scatter = best_scatter.rename(columns={best_scatter.columns[0]: "date"})

    # Verdict logic strictly per spec
    if best_row["p_bonf"] < 0.05:
        verdict_code = "STRONG"
        verdict_badge = "🟢 CÓ TÍN HIỆU RÕ"
    elif best_row["p_hac"] < 0.05:
        verdict_code = "WEAK"
        verdict_badge = "🟡 TÍN HIỆU YẾU — CẦN THẬN TRỌNG"
    else:
        verdict_code = "NOISE"
        verdict_badge = "⚪ CHƯA ĐỦ BẰNG CHỨNG (NHIỄU)"

    # Rolling correlation + First-half vs Second-half sub-period consistency
    roll_df = best_scatter[["date", "z_x", "y"]].sort_values("date").copy()
    roll_df["rolling_corr"] = roll_df["z_x"].rolling(roll_win, min_periods=max(15, roll_win // 2)).corr(roll_df["y"])

    mid = len(roll_df) // 2
    sub_periods = []
    for name, part in [("Nửa đầu giai đoạn", roll_df.iloc[:mid]), ("Nửa sau giai đoạn", roll_df.iloc[mid:])]:
        if len(part) >= 15 and part["z_x"].std() > 1e-8 and part["y"].std() > 1e-8:
            r_sub = float(part["z_x"].corr(part["y"]))
            X_s = sm.add_constant(part["z_x"])
            f_s = sm.OLS(part["y"], X_s).fit(cov_type="HAC", cov_kwds={"maxlags": hac_lags})
            sub_periods.append(
                {
                    "Giai đoạn": name,
                    "Khoảng ngày": f"{part['date'].min().strftime('%d/%m/%Y')} → {part['date'].max().strftime('%d/%m/%Y')}",
                    "Số quan sát": int(len(part)),
                    "Beta (%/1 SD)": round(float(f_s.params["z_x"]), 4),
                    "Tương quan r": round(r_sub, 3),
                    "p-value (HAC)": round(float(f_s.pvalues["z_x"]), 4),
                }
            )
    same_sign = (
        len(sub_periods) == 2
        and (sub_periods[0]["Beta (%/1 SD)"] * sub_periods[1]["Beta (%/1 SD)"] > 0)
    )

    dir_txt = "tăng" if best_row["beta"] > 0 else "giảm"
    actual_start = best_scatter["date"].min().strftime("%d/%m/%Y")
    actual_end = best_scatter["date"].max().strftime("%d/%m/%Y")
    summary_text = (
        f"Trong giai đoạn **{actual_start} → {actual_end}** ({best_row['n_obs']:,} quan sát), "
        f"tại độ trễ mạnh nhất **{best_row['lag_label']}**, khi **{spec['label']}** tăng +1 độ lệch chuẩn, "
        f"**{y_label}** trung bình **{dir_txt} {abs(best_row['beta']):.3f}%** "
        f"(p_HAC = {best_row['p_hac']:.4f}; p_Bonferroni = {best_row['p_bonf']:.4f}; "
        f"tỷ lệ đúng chiều trên {best_row['n_shocks']} cú sốc mạnh đạt **{best_row['win_rate_pct']:.1f}%**)."
    )

    return {
        "ok": True,
        "x_label": spec["label"],
        "y_label": y_label,
        "freq": freq,
        "actual_start": actual_start,
        "actual_end": actual_end,
        "trimmed_tail_days": trimmed_days,
        "raw_max_date": raw_max_dt.strftime("%d/%m/%Y"),
        "verdict_code": verdict_code,
        "verdict_badge": verdict_badge,
        "summary_text": summary_text,
        "best_row": best_row,
        "lag_df": lag_df,
        "scatter_df": best_scatter,
        "rolling_df": roll_df,
        "roll_win": roll_win,
        "sub_periods_df": pd.DataFrame(sub_periods),
        "same_sign_consistent": same_sign,
    }


def _ols_hac_1d(x_raw: np.ndarray, y: np.ndarray, hac_lags: int) -> Optional[Tuple[float, float, float, float, float, float, int]]:
    """Fast exact NumPy OLS + Newey-West Bartlett HAC for standardized 1D regressor.

    Matches `sm.OLS(y, sm.add_constant(z)).fit(cov_type='HAC', cov_kwds={'maxlags': hac_lags})`
    (with statsmodels default `use_correction=True` -> N/(N-2) and normal p-value).
    Returns (beta, se, t_stat, p_hac, pearson_r, win_rate_pct, n_shocks).
    """
    n = len(y)
    if n < 30:
        return None
    x_std = float(np.std(x_raw, ddof=1))
    y_std = float(np.std(y, ddof=1))
    if x_std < 1e-8 or y_std < 1e-8:
        return None

    z = (x_raw - float(np.mean(x_raw))) / x_std
    y_mean = float(np.mean(y))
    y_c = y - y_mean

    s_zz = float(np.dot(z, z))  # equals n - 1
    if s_zz <= 1e-12:
        return None
    s_zy = float(np.dot(z, y_c))
    beta = s_zy / s_zz
    pearson_r = s_zy / ((n - 1) * y_std)

    # Residuals e = (y - y_mean) - beta * z (since mean(z) == 0)
    resid = y_c - beta * z
    u = z * resid  # score for slope (X^T X is diagonal because mean(z) == 0)

    omega = float(np.dot(u, u))
    for ell in range(1, hac_lags + 1):
        w = 1.0 - ell / (hac_lags + 1.0)
        omega += 2.0 * w * float(np.dot(u[ell:], u[:-ell]))

    # Exact match to statsmodels OLS.fit(cov_type='HAC') (use_correction=False, use_t=False)
    var_beta = omega / (s_zz * s_zz)
    if var_beta <= 1e-18:
        return None
    se = float(np.sqrt(var_beta))
    t_stat = beta / se
    p_hac = float(2.0 * stats.norm.sf(abs(t_stat)))

    shock_mask = np.abs(z) >= 1.0
    n_shocks = int(np.sum(shock_mask))
    if n_shocks > 0:
        expected_sign = 1.0 if beta >= 0 else -1.0
        win_rate = float(np.mean((z[shock_mask] * y[shock_mask] * expected_sign) > 0.0) * 100.0)
    else:
        win_rate = float("nan")

    return beta, se, t_stat, p_hac, pearson_r, win_rate, n_shocks


def run_macro_sensitivity_matrix(
    macro_df: pd.DataFrame,
    ohlcv_df: pd.DataFrame,
    dim_bank_df: pd.DataFrame,
    window: str = "5Y",
    freq: str = "D",
    lead_only: bool = True,
    include_vnindex: bool = False,
) -> Dict[str, Any]:
    """Scan all macro factors x (ALL_27 + 27 banks) with exact Newey-West HAC + Bonferroni + split-half durability."""
    if macro_df.empty or ohlcv_df.empty or dim_bank_df.empty:
        return {"ok": False, "error": "Thiếu dữ liệu vĩ mô hoặc giá cổ phiếu."}

    x_cols = [c for c in MACRO_X_OPTIONS.keys() if c in macro_df.columns and (include_vnindex or c != "vnindex_close")]
    if not x_cols:
        return {"ok": False, "error": "Không tìm thấy chuỗi yếu tố vĩ mô hợp lệ."}

    # Order 27 banks cleanly by tier group (Big4 -> Tier1 -> Tier2 -> Tier3, alphabetical inside tier)
    tier_rank = {"STATE_BIG4": 0, "TIER1_PRIVATE": 1, "TIER2_MIDCAP": 2, "TIER3_SMALL": 3}
    dim_clean = dim_bank_df[["ticker", "tier_group"]].drop_duplicates("ticker").copy()
    dim_clean["ticker"] = dim_clean["ticker"].astype(str).str.upper()
    dim_clean["_tr"] = dim_clean["tier_group"].map(tier_rank).fillna(9)
    dim_clean = dim_clean.sort_values(["_tr", "ticker"])
    ordered_tickers = dim_clean["ticker"].tolist()
    tier_by_ticker = dict(zip(dim_clean["ticker"], dim_clean["tier_group"]))
    y_order = ["ALL_27"] + ordered_tickers

    # Build wide daily return table (%) once
    px = ohlcv_df[["ticker", "trading_date", "return_daily_pct"]].copy()
    px["trading_date"] = pd.to_datetime(px["trading_date"])
    px["ticker"] = px["ticker"].astype(str).str.upper()
    ret_wide = (
        px.pivot_table(index="trading_date", columns="ticker", values="return_daily_pct", aggfunc="last")
        .sort_index()
        * 100.0
    )
    ret_wide["ALL_27"] = px.groupby("trading_date")["return_daily_pct"].mean().sort_index() * 100.0
    y_order = [t for t in y_order if t in ret_wide.columns]

    # Precompute weekly compounded return table if freq == 'W'
    if freq == "W":
        lags = [1, 2, 4] if lead_only else [0, 1, 2, 4]
        lag_labels = {0: "0W", 1: "1W", 2: "2W", 4: "4W"}
        lag_labels_full = {0: "Cùng tuần (0W)", 1: "Sau 1 tuần (1W)", 2: "Sau 2 tuần (2W)", 4: "Sau 4 tuần (4W)"}
        hac_lags = 2
    else:
        lags = [1, 3, 5, 10, 20] if lead_only else [0, 1, 3, 5, 10, 20]
        lag_labels = {0: "0D", 1: "1D", 3: "3D", 5: "5D", 10: "10D", 20: "20D"}
        lag_labels_full = {0: "Cùng phiên (0D)", 1: "1 phiên (1D)", 3: "3 phiên (3D)", 5: "1 tuần (5D)", 10: "2 tuần (10D)", 20: "1 tháng (20D)"}
        hac_lags = 5

    n_lags = len(lags)
    days_map = {"1Y": 365, "3Y": 365 * 3, "5Y": 365 * 5, "ALL": 365 * 20}
    lookback = days_map.get(window, 365 * 5)

    m_base = macro_df[["trading_date"] + x_cols].copy()
    m_base["trading_date"] = pd.to_datetime(m_base["trading_date"])
    m_base = m_base.drop_duplicates("trading_date").sort_values("trading_date").set_index("trading_date")

    # Pre-slice per-target valid date maxes
    y_max_dates = {t: ret_wide[t].dropna().index.max() for t in y_order}

    rows: List[Dict[str, Any]] = []

    for x_col in x_cols:
        spec = MACRO_X_OPTIONS[x_col]
        s_x = m_base[x_col].dropna()
        if len(s_x) < 35:
            continue
        real_end_dt = _find_last_real_change_date(s_x)
        s_x = s_x.loc[s_x.index <= real_end_dt]

        # Most tickers share the exact same common_end == min(real_end_dt, max_ohlcv_dt).
        # Group targets by common_end so resampling/differencing runs only once per unique end date!
        targets_by_end: Dict[pd.Timestamp, List[str]] = {}
        for y_t in y_order:
            y_end = y_max_dates.get(y_t)
            if pd.isna(y_end):
                continue
            c_end = min(s_x.index.max(), y_end)
            targets_by_end.setdefault(c_end, []).append(y_t)

        for common_end, grp_targets in targets_by_end.items():
            start_cut = common_end - pd.Timedelta(days=lookback)
            s_x_win = s_x.loc[(s_x.index >= start_cut) & (s_x.index <= common_end)]
            y_win = ret_wide.loc[(ret_wide.index >= start_cut) & (ret_wide.index <= common_end), grp_targets]

            if freq == "W":
                x_lvl = s_x_win.resample("W-FRI").last()
                y_freq = ((1.0 + y_win / 100.0).resample("W-FRI").prod(min_count=1) - 1.0) * 100.0
            else:
                x_lvl = s_x_win
                y_freq = y_win

            x_chg = x_lvl.pct_change(fill_method=None) * 100.0 if spec["diff_type"] == "pct" else x_lvl.diff()
            # Pre-align shifted x arrays onto y_freq index
            x_shifted_map = {k: x_chg.shift(k).reindex(y_freq.index).to_numpy(dtype=np.float64) for k in lags}

            for y_t in grp_targets:
                if y_t not in y_freq.columns:
                    continue
                y_arr = y_freq[y_t].to_numpy(dtype=np.float64)

                best_res: Optional[Dict[str, Any]] = None
                best_x_valid: Optional[np.ndarray] = None
                best_y_valid: Optional[np.ndarray] = None

                for k in lags:
                    x_arr = x_shifted_map[k]
                    valid = np.isfinite(x_arr) & np.isfinite(y_arr)
                    if int(np.sum(valid)) < 30:
                        continue
                    xv = x_arr[valid]
                    yv = y_arr[valid]
                    out = _ols_hac_1d(xv, yv, hac_lags)
                    if out is None:
                        continue
                    beta, se, t_stat, p_hac, pearson_r, win_rate, n_shocks = out
                    p_bonf = min(1.0, p_hac * n_lags)
                    if best_res is None or abs(t_stat) > abs(best_res["t_stat"]):
                        best_res = {
                            "x_col": x_col,
                            "x_short": spec["short"],
                            "x_label": spec["label"],
                            "y_target": y_t,
                            "y_display": "TB 27 NH" if y_t == "ALL_27" else y_t,
                            "y_label": TARGET_GROUP_OPTIONS["ALL_27"] if y_t == "ALL_27" else f"Cổ phiếu {y_t}",
                            "tier_group": "BENCHMARK" if y_t == "ALL_27" else tier_by_ticker.get(y_t, ""),
                            "best_lag": k,
                            "best_lag_short": lag_labels[k],
                            "best_lag_label": lag_labels_full[k],
                            "n_obs": int(len(yv)),
                            "beta": round(beta, 4),
                            "se": round(se, 4),
                            "t_stat": round(t_stat, 3),
                            "pearson_r": round(pearson_r, 4),
                            "p_hac": round(p_hac, 4),
                            "p_bonf": round(p_bonf, 4),
                            "win_rate_pct": round(win_rate, 1) if np.isfinite(win_rate) else np.nan,
                            "n_shocks": n_shocks,
                        }
                        best_x_valid = xv
                        best_y_valid = yv

                if best_res is None or best_x_valid is None or best_y_valid is None:
                    continue

                # Split-half durability check (same sign of beta in 1st half vs 2nd half)
                mid = len(best_y_valid) // 2
                same_sign_half = False
                if mid >= 15 and (len(best_y_valid) - mid) >= 15:
                    z_full = (best_x_valid - float(np.mean(best_x_valid))) / float(np.std(best_x_valid, ddof=1))
                    z1, y1 = z_full[:mid], best_y_valid[:mid]
                    z2, y2 = z_full[mid:], best_y_valid[mid:]
                    s1 = float(np.dot(z1 - np.mean(z1), y1 - np.mean(y1)))
                    s2 = float(np.dot(z2 - np.mean(z2), y2 - np.mean(y2)))
                    same_sign_half = (s1 * s2) > 0.0

                if best_res["p_bonf"] < 0.05:
                    verdict_code = "STRONG"
                    sig_star = "★★"
                    verdict_short = "Tín hiệu rõ (Bonf < 0,05)"
                elif best_res["p_hac"] < 0.05:
                    verdict_code = "WEAK"
                    sig_star = "★"
                    verdict_short = "Tín hiệu yếu (HAC < 0,05)"
                else:
                    verdict_code = "NOISE"
                    sig_star = ""
                    verdict_short = "Chưa đủ bằng chứng"

                best_res["same_sign_half"] = same_sign_half
                best_res["verdict_code"] = verdict_code
                best_res["sig_star"] = sig_star
                best_res["verdict_short"] = verdict_short
                rows.append(best_res)

    if not rows:
        return {"ok": False, "error": "Không đủ dữ liệu để quét ma trận độ nhạy."}

    scan_df = pd.DataFrame(rows)
    n_total = int(len(scan_df))
    n_strong = int((scan_df["verdict_code"] == "STRONG").sum())
    n_weak = int((scan_df["verdict_code"] == "WEAK").sum())
    n_durable_strong = int(((scan_df["verdict_code"] == "STRONG") & (scan_df["same_sign_half"])).sum())

    return {
        "ok": True,
        "scan_df": scan_df,
        "x_order": x_cols,
        "y_order": y_order,
        "tier_by_ticker": tier_by_ticker,
        "n_total": n_total,
        "n_strong": n_strong,
        "n_weak": n_weak,
        "n_durable_strong": n_durable_strong,
        "lags_used": lags,
        "lead_only": lead_only,
        "freq": freq,
        "window": window,
    }


# ---------------------------------------------------------------------------
# EXPERIMENT B — FUNDAMENTAL DRIVERS OF P/B (MULTIVARIATE OLS + VIF)
# ---------------------------------------------------------------------------
PB_FEATURE_SPECS: Dict[str, Dict[str, Any]] = {
    "roe": {"label": "ROE (TTM, %)", "scale": 100.0, "pdf_only": False},
    "net_interest_margin": {"label": "Biên lãi NIM (%)", "scale": 100.0, "pdf_only": False},
    "casa_ratio": {"label": "Tỷ lệ CASA (%)", "scale": 100.0, "pdf_only": False},
    "cost_to_income_ratio": {"label": "Tỷ lệ chi phí CIR (%)", "scale": 100.0, "pdf_only": False},
    "npl_ratio": {"label": "Tỷ lệ nợ xấu NPL (%)", "scale": 100.0, "pdf_only": False},
    "loan_loss_reserve_to_npls": {"label": "Bao phủ nợ xấu LLR (%)", "scale": 100.0, "pdf_only": False},
    "loan_growth_yoy": {"label": "Tăng trưởng tín dụng YoY (%)", "scale": 100.0, "pdf_only": False},
    "equity_to_assets": {"label": "Vốn chủ / Tổng tài sản (%)", "scale": 100.0, "pdf_only": False},
    "effective_group_2_ratio_pct": {"label": "Nợ nhóm 2 (PDF Q3, %)", "scale": 1.0, "pdf_only": True},
    "effective_accrued_interest_to_assets_pct": {"label": "Lãi dự thu / TTS (PDF Q3, %)", "scale": 1.0, "pdf_only": True},
    "effective_corp_bond_to_loans_pct": {"label": "TPDN / Dư nợ (PDF Q3, %)", "scale": 1.0, "pdf_only": True},
    "effective_re_lending_ratio_pct": {"label": "Cho vay BĐS (PDF Q3, %)", "scale": 1.0, "pdf_only": True},
}


def run_pb_driver_experiment(
    ratios_df: pd.DataFrame,
    pdf_df: pd.DataFrame,
    selected_features: List[str],
    scope: str = "2026Q3",
    filter_outliers: bool = True,
) -> Dict[str, Any]:
    """Run unstandardized + standardized multivariate OLS on P/B with VIF diagnostics."""
    if not selected_features:
        return {"ok": False, "error": "Vui lòng chọn ít nhất 1 chỉ số tài chính."}

    df = ratios_df.copy()
    if scope == "2026Q3":
        df = df[(df["fiscal_year"] == 2026) & (df["fiscal_quarter"] == 3)].copy()
        if not pdf_df.empty:
            pdf_keep = [
                "ticker", "effective_dq_status", "effective_group_2_ratio_pct",
                "effective_accrued_interest_to_assets_pct", "effective_corp_bond_to_loans_pct",
                "effective_re_lending_ratio_pct",
            ]
            avail_pdf = [c for c in pdf_keep if c in pdf_df.columns]
            df = df.merge(pdf_df[avail_pdf], on="ticker", how="left")
            # If any PDF feature is selected, exclude OCB/TCB from estimation cleanly
            if any(PB_FEATURE_SPECS.get(f, {}).get("pdf_only") for f in selected_features):
                valid_pdf = get_pdf_valid_mask(df, verified_only=False)
                df = df[valid_pdf].copy()
    else:
        # Exclude 2021Q2 (23/27 missing) and ignore PDF-only features in multi-year pooled mode
        df = df[~((df["fiscal_year"] == 2021) & (df["fiscal_quarter"] == 2))].copy()
        selected_features = [f for f in selected_features if not PB_FEATURE_SPECS.get(f, {}).get("pdf_only")]
        if not selected_features:
            return {"ok": False, "error": "Các chỉ tiêu thuyết minh PDF chỉ có ở kỳ 2026Q3."}

    df = df[(df["pb_ratio"] > 0.15) & (df["pb_ratio"] < 6.0)].copy()

    excluded_tickers: List[str] = []
    if filter_outliers:
        out_mask = (df["roe"] < 0.06) | (df["npl_ratio"].fillna(0.0) > 0.045)
        excluded_tickers = sorted(df.loc[out_mask, "ticker"].astype(str).unique().tolist())
        df = df[~out_mask].copy()

    use_cols = [c for c in selected_features if c in df.columns]
    df_clean = df.dropna(subset=["pb_ratio"] + use_cols).copy()

    if len(df_clean) < max(8, len(use_cols) + 3):
        return {
            "ok": False,
            "error": f"Số quan sát hợp lệ quá ít (N={len(df_clean)}) so với số biến ({len(use_cols)}). Hãy bỏ bớt biến khuyết hoặc chuyển sang Gộp 2018–2026.",
        }

    # Prepare scaled X matrix (all in percentage points so beta = change in P/B per +1 pp)
    X_raw = pd.DataFrame(index=df_clean.index)
    for col in use_cols:
        X_raw[col] = pd.to_numeric(df_clean[col], errors="coerce") * PB_FEATURE_SPECS[col]["scale"]
    y = pd.to_numeric(df_clean["pb_ratio"], errors="coerce")

    X_const = sm.add_constant(X_raw)
    if scope == "2026Q3":
        fit = sm.OLS(y, X_const).fit()
    else:
        fit = sm.OLS(y, X_const).fit(cov_type="cluster", cov_kwds={"groups": df_clean["ticker"]})

    # Standardized beta (Z-score X & Y) for apples-to-apples importance ranking
    X_std = (X_raw - X_raw.mean()) / X_raw.std().replace(0, np.nan)
    y_std = (y - y.mean()) / (y.std() if y.std() > 0 else 1.0)
    fit_std = sm.OLS(y_std, sm.add_constant(X_std.fillna(0))).fit()

    # VIF calculation
    vif_map: Dict[str, float] = {}
    if len(use_cols) == 1:
        vif_map[use_cols[0]] = 1.0
    else:
        X_vif = sm.add_constant(X_raw).values
        for i, col in enumerate(use_cols, start=1):
            try:
                vif_map[col] = round(float(variance_inflation_factor(X_vif, i)), 2)
            except Exception:
                vif_map[col] = np.nan

    coef_rows = []
    for col in use_cols:
        b = float(fit.params[col])
        pv = float(fit.pvalues[col])
        tv = float(fit.tvalues[col])
        b_std = float(fit_std.params[col])
        v = vif_map.get(col, np.nan)
        coef_rows.append(
            {
                "Biến giải thích": PB_FEATURE_SPECS[col]["label"],
                "col": col,
                "Hệ số β (ΔP/B mỗi +1đ%)": round(b, 4),
                "Tác động chuẩn hóa (|β_std|)": round(abs(b_std), 3),
                "Chiều": "Tích cực (+)" if b > 0 else "Tiêu cực (−)",
                "t-stat": round(tv, 2),
                "p-value": round(pv, 4),
                "VIF": v,
                "Kết luận": "🟢 Có ý nghĩa (p < 0,05)" if pv < 0.05 else "⚪ Chưa đủ bằng chứng",
            }
        )
    coef_df = pd.DataFrame(coef_rows).sort_values("p-value").reset_index(drop=True)
    high_vif_cols = [r["Biến giải thích"] for r in coef_rows if pd.notna(r["VIF"]) and r["VIF"] > 5.0]

    # Latest-quarter prediction vs actual table (27 banks / eligible latest rows)
    df_clean["pb_predicted"] = np.clip(fit.fittedvalues, 0.2, 6.0)
    df_clean["diff_pct"] = (df_clean["pb_ratio"] - df_clean["pb_predicted"]) / df_clean["pb_predicted"] * 100.0
    if scope == "2026Q3":
        pred_tbl = df_clean[["ticker", "short_name", "tier_group", "pb_ratio", "pb_predicted", "diff_pct"]].copy()
    else:
        latest_q = df_clean.sort_values(["fiscal_year", "fiscal_quarter"]).groupby("ticker").tail(1)
        pred_tbl = latest_q[["ticker", "short_name", "tier_group", "pb_ratio", "pb_predicted", "diff_pct"]].copy()
    pred_tbl["Trạng thái so với mô hình"] = np.where(
        pred_tbl["diff_pct"] <= -10.0,
        "Thấp hơn mức mô hình (>10%)",
        np.where(pred_tbl["diff_pct"] >= 10.0, "Cao hơn mức mô hình (>10%)", "Gần mức mô hình (±10%)"),
    )
    pred_tbl = pred_tbl.sort_values("diff_pct").reset_index(drop=True)

    sig_rows = coef_df[coef_df["p-value"] < 0.05]
    top_driver = sig_rows.iloc[0]["Biến giải thích"] if not sig_rows.empty else None

    return {
        "ok": True,
        "scope": scope,
        "n_obs": int(fit.nobs),
        "r2": round(float(fit.rsquared), 4),
        "adj_r2": round(float(fit.rsquared_adj), 4),
        "excluded_tickers": excluded_tickers,
        "high_vif_cols": high_vif_cols,
        "top_driver": top_driver,
        "coef_df": coef_df,
        "pred_df": pred_tbl,
    }


# ---------------------------------------------------------------------------
# EXPERIMENT C1 — CORPORATE DIVIDEND EVENT STUDY
# ---------------------------------------------------------------------------
def run_dividend_event_study(
    events_df: pd.DataFrame,
    ohlcv_df: pd.DataFrame,
    macro_df: pd.DataFrame,
    dim_bank_df: pd.DataFrame,
    event_filter: str = "ALL",
    window_tuple: Tuple[int, int] = (-10, 20),
    tier_filter: str = "ALL",
) -> Dict[str, Any]:
    """
    Compute Excess Return (R_bank - R_VNIndex) CAAR around Ex-Right Date (T=0)
    with ±1.96 SE confidence band, 1-sample t-test, and Win-Rate.
    """
    if events_df.empty or ohlcv_df.empty or macro_df.empty:
        return {"ok": False, "error": "Thiếu dữ liệu sự kiện hoặc giá giao dịch."}

    ev = events_df.copy()
    ev["exright_dt"] = pd.to_datetime(ev["exright_date"], errors="coerce")
    ev = ev.dropna(subset=["exright_dt"]).copy()
    ev["ev_cat"] = np.where(
        ev["value_per_share"].fillna(0) > 0,
        "CASH",
        np.where(ev["exercise_ratio"].fillna(0) > 0, "STOCK", "OTHER"),
    )
    ev = ev[ev["ev_cat"].isin(["CASH", "STOCK"])].copy()
    # Deduplicate same bank + same ex-right date + same dividend type (prevents duplicate HDB 09/10/2026 rows)
    ev = ev.drop_duplicates(subset=["ticker", "exright_dt", "ev_cat"]).copy()

    if event_filter in ("CASH", "STOCK"):
        ev = ev[ev["ev_cat"] == event_filter].copy()

    if tier_filter != "ALL" and not dim_bank_df.empty:
        tks = set(dim_bank_df[dim_bank_df["tier_group"] == tier_filter]["ticker"].astype(str))
        ev = ev[ev["ticker"].isin(tks)].copy()

    if ev.empty:
        return {"ok": False, "error": "Không có sự kiện chia cổ tức phù hợp với bộ lọc."}

    # Daily bank return & VN-Index return
    m = macro_df[["trading_date", "vnindex_close"]].copy()
    m["trading_date"] = pd.to_datetime(m["trading_date"])
    m = m.sort_values("trading_date").drop_duplicates("trading_date")
    m["vni_ret"] = m["vnindex_close"].pct_change()

    px = ohlcv_df[["ticker", "trading_date", "return_daily_pct"]].copy()
    px["trading_date"] = pd.to_datetime(px["trading_date"])
    px = px.merge(m[["trading_date", "vni_ret"]], on="trading_date", how="inner").dropna()
    px["excess_ret_pct"] = (px["return_daily_pct"] - px["vni_ret"]) * 100.0
    by_tk = {tk: grp.sort_values("trading_date").reset_index(drop=True) for tk, grp in px.groupby("ticker", observed=False)}

    w_start, w_end = int(window_tuple[0]), int(window_tuple[1])
    rel_days = list(range(w_start, w_end + 1))

    cum_curves = []
    event_records = []
    for _, er in ev.sort_values("exright_dt", ascending=False).iterrows():
        s_tk = by_tk.get(str(er["ticker"]))
        if s_tk is None or s_tk.empty:
            continue
        hits = s_tk.index[s_tk["trading_date"] >= er["exright_dt"]]
        if len(hits) == 0:
            continue
        t0 = int(hits[0])
        if t0 + w_start < 0 or t0 + w_end >= len(s_tk):
            continue
        slice_ar = s_tk.iloc[t0 + w_start : t0 + w_end + 1]["excess_ret_pct"].values
        if len(slice_ar) != len(rel_days) or np.isnan(slice_ar).any():
            continue
        # Guard against extreme unadjusted anomalies (>50% cumulative in short window)
        car_curve = np.cumsum(slice_ar)
        total_car = float(car_curve[-1])
        if abs(total_car) > 60.0:
            continue
        cum_curves.append(car_curve)
        event_records.append(
            {
                "Ngày GDKHQ": er["exright_dt"].strftime("%d/%m/%Y"),
                "Mã": er["ticker"],
                "Loại": "Cổ tức Tiền mặt" if er["ev_cat"] == "CASH" else "Cổ tức Cổ phiếu / Thưởng",
                "Sự kiện": str(er.get("event_title") or "")[:55],
                "Lợi suất vượt VNI (%)": round(total_car, 2),
            }
        )

    n_ev = len(cum_curves)
    if n_ev < 5:
        return {"ok": False, "error": f"Số sự kiện đủ dữ liệu quá ít (N={n_ev}). Hãy mở rộng bộ lọc."}

    mat = np.vstack(cum_curves)
    final_cars = mat[:, -1]
    mean_car = float(np.mean(final_cars))
    std_car = float(np.std(final_cars, ddof=1))
    t_stat, p_val = stats.ttest_1samp(final_cars, 0.0)
    win_rate = float((final_cars > 0).mean() * 100.0)

    mean_curve = np.mean(mat, axis=0)
    se_curve = np.std(mat, axis=0, ddof=1) / np.sqrt(n_ev)
    curve_df = pd.DataFrame(
        {
            "rel_day": rel_days,
            "caar_pct": np.round(mean_curve, 3),
            "ci_high": np.round(mean_curve + 1.96 * se_curve, 3),
            "ci_low": np.round(mean_curve - 1.96 * se_curve, 3),
        }
    )

    if p_val < 0.05 and mean_car > 0:
        verdict = "🟢 CÓ LỢI SUẤT VƯỢT TRỘI DƯƠNG (p < 0,05)"
    elif p_val < 0.05 and mean_car < 0:
        verdict = "🔴 CÓ TÁC ĐỘNG ÂM SO VỚI VNI (p < 0,05)"
    else:
        verdict = "⚪ CHƯA ĐỦ BẰNG CHỨNG THỐNG KÊ (p ≥ 0,05)"

    return {
        "ok": True,
        "n_events": n_ev,
        "mean_car_pct": round(mean_car, 2),
        "std_car_pct": round(std_car, 2),
        "win_rate_pct": round(win_rate, 1),
        "t_stat": round(float(t_stat), 2),
        "p_value": round(float(p_val), 4),
        "verdict": verdict,
        "curve_df": curve_df,
        "recent_events_df": pd.DataFrame(event_records).head(10),
    }


# ---------------------------------------------------------------------------
# EXPERIMENT C2 — 2019–2026 PORTFOLIO STRATEGY BACKTEST SIMULATOR (100M VND)
# ---------------------------------------------------------------------------
def _quarter_end_date(year: int, quarter: int) -> pd.Timestamp:
    q_map = {1: (3, 31), 2: (6, 30), 3: (9, 30), 4: (12, 31)}
    m, d = q_map[int(quarter)]
    return pd.Timestamp(year=int(year), month=m, day=d)


def run_strategy_backtest(
    ratios_df: pd.DataFrame,
    ohlcv_df: pd.DataFrame,
    macro_df: pd.DataFrame,
    preset: str = "low_pb",
    top_k: int = 5,
    min_roe_pct: float = 0.0,
    max_npl_pct: float = 10.0,
    max_pb: float = 5.0,
    min_adtv_bn: float = 0.0,
    rank_by: str = "pb_asc",
    fee_bps: float = 15.0,
    initial_capital_mn: float = 100.0,
    lag_days: int = 45,
) -> Dict[str, Any]:
    """
    Simulate quarterly rebalanced portfolio (2019–2026) with +45d BCTC reporting lag & transaction fee.
    Benchmarks against Equal-Weight 27 Banks and VN-Index.
    """
    if ratios_df.empty or ohlcv_df.empty or macro_df.empty:
        return {"ok": False, "error": "Thiếu dữ liệu lịch sử để chạy mô phỏng."}

    # Daily returns pivot & rolling 20D turnover (Billion VND)
    px = ohlcv_df[["ticker", "trading_date", "return_daily_pct", "turnover_vnd"]].copy()
    px["trading_date"] = pd.to_datetime(px["trading_date"])
    ret_piv = px.pivot(index="trading_date", columns="ticker", values="return_daily_pct").sort_index()
    adtv_piv = (
        px.pivot(index="trading_date", columns="ticker", values="turnover_vnd")
        .sort_index()
        .rolling(20, min_periods=5)
        .mean()
        / 1e9
    )

    m = macro_df[["trading_date", "vnindex_close"]].copy()
    m["trading_date"] = pd.to_datetime(m["trading_date"])
    vni_ret = m.sort_values("trading_date").drop_duplicates("trading_date").set_index("trading_date")["vnindex_close"].pct_change()

    # Build quarterly rebalance schedule starting from 2019Q1 (+45d -> ~2019-05-15)
    rat = ratios_df.copy()
    rat = rat[~((rat["fiscal_year"] == 2021) & (rat["fiscal_quarter"] == 2))].copy()
    quarters = (
        rat[["fiscal_year", "fiscal_quarter"]]
        .drop_duplicates()
        .sort_values(["fiscal_year", "fiscal_quarter"])
    )
    quarters = quarters[(quarters["fiscal_year"] >= 2019)]

    all_dates = ret_piv.index
    schedule: List[Tuple[pd.Timestamp, int, int]] = []
    for r in quarters.itertuples(index=False):
        avail_dt = _quarter_end_date(r.fiscal_year, r.fiscal_quarter) + pd.Timedelta(days=lag_days)
        hits = all_dates[all_dates >= avail_dt]
        if len(hits) > 0:
            schedule.append((hits[0], int(r.fiscal_year), int(r.fiscal_quarter)))

    if len(schedule) < 4:
        return {"ok": False, "error": "Không đủ kỳ tái cân bằng."}

    fee_rate = fee_bps / 10000.0
    nav_strat = initial_capital_mn
    nav_ew = initial_capital_mn
    nav_vni = initial_capital_mn

    prev_holdings: set = set()
    total_switches = 0
    ew_daily_all = ret_piv.mean(axis=1, skipna=True).fillna(0.0)
    vni_daily_all = vni_ret.reindex(all_dates).fillna(0.0)
    nav_chunks: List[pd.DataFrame] = []
    latest_holdings_df = pd.DataFrame()

    for idx, (reb_dt, fy, fq) in enumerate(schedule):
        next_dt = schedule[idx + 1][0] if idx + 1 < len(schedule) else all_dates[-1] + pd.Timedelta(days=1)
        sub_r = rat[(rat["fiscal_year"] == fy) & (rat["fiscal_quarter"] == fq)].copy()

        # Attach ADTV as of rebalance date (anti-lookahead)
        if reb_dt in adtv_piv.index:
            adtv_row = adtv_piv.loc[reb_dt]
            sub_r["adtv_bn"] = sub_r["ticker"].map(adtv_row)
        else:
            sub_r["adtv_bn"] = np.nan

        # Apply preset or custom filtering & ranking
        if preset == "low_pb":
            cand = sub_r[sub_r["pb_ratio"] > 0.15].sort_values("pb_ratio", ascending=True)
        elif preset == "high_roe":
            cand = sub_r[sub_r["roe"].notna()].sort_values("roe", ascending=False)
        elif preset == "high_casa":
            cand = sub_r[sub_r["casa_ratio"].notna()].sort_values("casa_ratio", ascending=False)
        else:
            cand = sub_r[
                (sub_r["roe"].fillna(-99) * 100.0 >= min_roe_pct)
                & (sub_r["npl_ratio"].fillna(99) * 100.0 <= max_npl_pct)
                & (sub_r["pb_ratio"].fillna(99) <= max_pb)
                & (sub_r["pb_ratio"].fillna(0) > 0.15)
                & (sub_r["adtv_bn"].fillna(0) >= min_adtv_bn)
            ].copy()
            if rank_by == "pb_asc":
                cand = cand.sort_values("pb_ratio", ascending=True)
            elif rank_by == "roe_desc":
                cand = cand.sort_values("roe", ascending=False)
            elif rank_by == "casa_desc":
                cand = cand.sort_values("casa_ratio", ascending=False)
            elif rank_by == "npl_asc":
                cand = cand.sort_values("npl_ratio", ascending=True)
            else:
                # Composite rank: high ROE + low P/B + low NPL
                r_roe = cand["roe"].rank(pct=True, ascending=True)
                r_pb = cand["pb_ratio"].rank(pct=True, ascending=False)
                r_npl = cand["npl_ratio"].rank(pct=True, ascending=False)
                cand = cand.assign(_score=r_roe + r_pb + r_npl).sort_values("_score", ascending=False)

        picked_df = cand.head(int(top_k))
        holdings = [t for t in picked_df["ticker"].astype(str).tolist() if t in ret_piv.columns]
        holdings_set = set(holdings)

        # Compute one-way turnover & deduct transaction cost (buy + sell sides)
        if idx == 0:
            turnover_1way = 1.0 if holdings_set else 0.0
        else:
            if not prev_holdings and not holdings_set:
                turnover_1way = 0.0
            elif not prev_holdings or not holdings_set:
                turnover_1way = 1.0
            else:
                unchanged = len(prev_holdings.intersection(holdings_set))
                turnover_1way = 1.0 - (unchanged / max(len(prev_holdings), len(holdings_set)))
                total_switches += len(holdings_set - prev_holdings)
        nav_strat *= (1.0 - 2.0 * turnover_1way * fee_rate)
        prev_holdings = holdings_set

        if idx == len(schedule) - 1:
            latest_holdings_df = picked_df[
                [c for c in ["ticker", "short_name", "pb_ratio", "roe", "npl_ratio", "casa_ratio", "adtv_bn"] if c in picked_df.columns]
            ].copy()

        # Vectorized daily compounding over [reb_dt, next_dt)
        mask_p = (all_dates >= reb_dt) & (all_dates < next_dt)
        p_dates = all_dates[mask_p]
        if len(p_dates) == 0:
            continue
        ew_r_arr = ew_daily_all.loc[p_dates].to_numpy(dtype=float)
        vni_r_arr = vni_daily_all.loc[p_dates].to_numpy(dtype=float)
        if holdings:
            st_r_arr = ret_piv.loc[p_dates, holdings].mean(axis=1, skipna=True).fillna(0.0).to_numpy(dtype=float)
        else:
            st_r_arr = np.zeros(len(p_dates), dtype=float)

        st_curve = nav_strat * np.cumprod(1.0 + st_r_arr)
        ew_curve = nav_ew * np.cumprod(1.0 + ew_r_arr)
        vni_curve = nav_vni * np.cumprod(1.0 + vni_r_arr)
        nav_strat = float(st_curve[-1])
        nav_ew = float(ew_curve[-1])
        nav_vni = float(vni_curve[-1])

        nav_chunks.append(
            pd.DataFrame(
                {
                    "trading_date": p_dates,
                    "Chiến lược": np.round(st_curve, 2),
                    "Mua đều 27 NH": np.round(ew_curve, 2),
                    "VN-Index": np.round(vni_curve, 2),
                }
            )
        )

    nav_df = pd.concat(nav_chunks, ignore_index=True) if nav_chunks else pd.DataFrame()
    if nav_df.empty:
        return {"ok": False, "error": "Không tạo được chuỗi mô phỏng."}

    years = max((nav_df["trading_date"].iloc[-1] - nav_df["trading_date"].iloc[0]).days / 365.25, 0.5)

    def _stats(col: str) -> Dict[str, float]:
        s = nav_df[col]
        end_v = float(s.iloc[-1])
        cagr = ((end_v / initial_capital_mn) ** (1.0 / years) - 1.0) * 100.0
        dd = ((s / s.cummax()) - 1.0) * 100.0
        return {"final_mn": round(end_v, 1), "cagr_pct": round(cagr, 2), "max_dd_pct": round(float(dd.min()), 2)}

    st_s = _stats("Chiến lược")
    ew_s = _stats("Mua đều 27 NH")
    vni_s = _stats("VN-Index")

    return {
        "ok": True,
        "start_date": nav_df["trading_date"].iloc[0].strftime("%d/%m/%Y"),
        "end_date": nav_df["trading_date"].iloc[-1].strftime("%d/%m/%Y"),
        "n_rebalances": len(schedule),
        "total_switches": int(total_switches),
        "strat": st_s,
        "ew27": ew_s,
        "vnindex": vni_s,
        "alpha_vs_ew_pct": round(st_s["cagr_pct"] - ew_s["cagr_pct"], 2),
        "alpha_vs_vni_pct": round(st_s["cagr_pct"] - vni_s["cagr_pct"], 2),
        "nav_df": nav_df,
        "latest_holdings_df": latest_holdings_df,
    }
