"""Precompute clean CAR, 6-pillar CAMELS percentiles (0-100), and within-quarter P/B~ROE OLS."""

from __future__ import annotations

import numpy as np
import pandas as pd

from stock_analysis.common.paths import setup_logger

logger = setup_logger("compute_camels_percentiles", "pipeline.log")


def _pct_rank_0_100(s: pd.Series, higher_is_better: bool = True) -> pd.Series:
    valid = pd.to_numeric(s, errors="coerce")
    if valid.notna().sum() == 0:
        return pd.Series(np.nan, index=s.index)
    target = valid if higher_is_better else -valid
    return target.rank(pct=True, method="average") * 100.0


def enrich_ratios_with_camels_and_ols(
    df_ratios: pd.DataFrame,
    df_fs: pd.DataFrame,
    df_pdf: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """
    1. Keep missing CAR as NaN (NEVER 0.0) & enrich 2026Q3 CAR from PDF notes (e.g. MSB 11.65%).
    2. Compute within-quarter 6-pillar CAMELS percentile scores (0-100) + composite.
    3. Compute within-quarter cross-sectional OLS P/B ~ ROE (ols_predicted_pb, ols_residual_pct, ols_r2_quarter).
    """
    df = df_ratios.copy().sort_values(["ticker", "fiscal_year", "fiscal_quarter"]).reset_index(drop=True)

    # Clean CAR: <= 0.01 (1%) is treated as unreported NaN, NOT 0.0
    car_clean = pd.to_numeric(df["capital_adequacy_ratio"], errors="coerce")
    car_clean = car_clean.where(car_clean > 0.01, np.nan)

    # Supplement latest PDF reported CAR (percent -> decimal) before forward-fill
    if df_pdf is not None and not df_pdf.empty and "car_consolidated_pct" in df_pdf.columns:
        pdf_car = df_pdf[["ticker", "fiscal_year", "fiscal_quarter", "car_consolidated_pct"]].dropna(
            subset=["car_consolidated_pct"]
        )
        if not pdf_car.empty:
            pdf_map = {
                (r["ticker"], int(r["fiscal_year"]), int(r["fiscal_quarter"])): float(r["car_consolidated_pct"]) / 100.0
                for _, r in pdf_car.iterrows()
            }
            for idx, r in df.iterrows():
                key = (r["ticker"], int(r["fiscal_year"]), int(r["fiscal_quarter"]))
                if key in pdf_map and pd.isna(car_clean.iat[idx]):
                    car_clean.iat[idx] = pdf_map[key]

    ffilled = car_clean.groupby(df["ticker"]).ffill()
    df["is_car_carried_forward"] = car_clean.isna() & ffilled.notna()
    df["capital_adequacy_ratio"] = ffilled  # Keep genuine missing as NaN, zero rows == 0.0

    # Merge balance-sheet liquidity & equity proxies from financials_quarterly
    bs_cols = df_fs[
        ["ticker", "fiscal_year", "fiscal_quarter", "owners_equity", "total_assets", "cash_and_gold", "balances_with_sbv"]
    ].drop_duplicates(subset=["ticker", "fiscal_year", "fiscal_quarter"], keep="last")
    df = df.merge(bs_cols, on=["ticker", "fiscal_year", "fiscal_quarter"], how="left")

    df["equity_to_assets"] = np.where(
        df["total_assets"] > 0, df["owners_equity"] / df["total_assets"], np.nan
    )
    df["liquid_assets_ratio"] = np.where(
        df["total_assets"] > 0,
        (df["cash_and_gold"].fillna(0.0) + df["balances_with_sbv"].fillna(0.0)) / df["total_assets"],
        np.nan,
    )

    # Compute per-quarter CAMELS 0-100 percentiles & cross-sectional P/B ~ ROE OLS
    out_parts = []
    for (_, _), grp in df.groupby(["fiscal_year", "fiscal_quarter"], sort=True):
        g = grp.copy()
        car_pct = _pct_rank_0_100(g["capital_adequacy_ratio"], higher_is_better=True)
        eq_pct = _pct_rank_0_100(g["equity_to_assets"], higher_is_better=True)
        g["is_c_equity_proxy"] = car_pct.isna() & eq_pct.notna()
        g["camels_c"] = car_pct.fillna(eq_pct)

        a1 = _pct_rank_0_100(g["npl_ratio"], higher_is_better=False)
        a2 = _pct_rank_0_100(g["loan_loss_reserve_to_npls"], higher_is_better=True)
        g["camels_a"] = pd.concat([a1, a2], axis=1).mean(axis=1)

        m1 = _pct_rank_0_100(g["cost_to_income_ratio"], higher_is_better=False)
        m2 = _pct_rank_0_100(g["casa_ratio"], higher_is_better=True)
        g["camels_m"] = pd.concat([m1, m2], axis=1).mean(axis=1)

        e1 = _pct_rank_0_100(g["roe"], higher_is_better=True)
        e2 = _pct_rank_0_100(g["roa"], higher_is_better=True)
        e3 = _pct_rank_0_100(g["net_interest_margin"], higher_is_better=True)
        g["camels_e"] = pd.concat([e1, e2, e3], axis=1).mean(axis=1)

        l1 = _pct_rank_0_100(g["ldr_simple"], higher_is_better=False)
        l2 = _pct_rank_0_100(g["liquid_assets_ratio"], higher_is_better=True)
        g["camels_l"] = pd.concat([l1, l2], axis=1).mean(axis=1)

        s1 = _pct_rank_0_100(g["net_interest_margin"], higher_is_better=True)
        s2 = _pct_rank_0_100(g["credit_deposit_gap"].abs(), higher_is_better=False)
        g["camels_s"] = pd.concat([s1, s2], axis=1).mean(axis=1)

        pillar_cols = ["camels_c", "camels_a", "camels_m", "camels_e", "camels_l", "camels_s"]
        for c in pillar_cols:
            g[c] = g[c].round(2)
        g["camels_composite"] = g[pillar_cols].mean(axis=1).round(2)

        # Within-quarter cross-sectional linear OLS: pb_ratio ~ roe
        # Fit strictly on going-concern banks (exclude restructuring/distressed ROE<6% or NPL>4.5% outliers),
        # while scoring ALL 27 banks and tagging outlier reasons transparently.
        inlier_mask = (
            g["pb_ratio"].between(0.2, 5.0)
            & g["roe"].between(0.06, 0.45)
            & (g["npl_ratio"].fillna(0.0) <= 0.045)
        )
        if inlier_mask.sum() < 6:
            inlier_mask = g["pb_ratio"].between(0.2, 5.0) & g["roe"].between(-0.5, 0.5)

        reasons = []
        for row in g.itertuples(index=False):
            r_parts = []
            if pd.isna(row.pb_ratio) or not (0.2 <= float(row.pb_ratio) <= 5.0):
                r_parts.append("P/B ngoài dải")
            if pd.isna(row.roe) or float(row.roe) < 0.06:
                r_parts.append("ROE < 6% (Tái cơ cấu/Thấp)")
            elif float(row.roe) > 0.45:
                r_parts.append("ROE > 45%")
            if pd.notna(row.npl_ratio) and float(row.npl_ratio) > 0.045:
                r_parts.append("NPL > 4.5% (Nợ xấu cao)")
            reasons.append("; ".join(r_parts) if r_parts else None)

        g["is_ols_outlier"] = ~inlier_mask
        g["ols_outlier_reason"] = reasons

        sub = g[inlier_mask]
        if len(sub) >= 6 and sub["roe"].std() > 1e-6:
            x = sub["roe"].values
            y = sub["pb_ratio"].values
            slope, intercept = np.polyfit(x, y, 1)
            y_hat_sub = intercept + slope * x
            ss_res = float(np.sum((y - y_hat_sub) ** 2))
            ss_tot = float(np.sum((y - np.mean(y)) ** 2))
            r2 = max(0.0, 1.0 - ss_res / ss_tot) if ss_tot > 1e-9 else 0.0

            pred_all = (intercept + slope * g["roe"]).clip(lower=0.30)
            g["ols_predicted_pb"] = pred_all.round(4)
            g["ols_residual_pct"] = np.where(
                (g["pb_ratio"] > 0.1) & pred_all.notna(),
                ((g["pb_ratio"] - pred_all) / pred_all * 100.0).round(2),
                np.nan,
            )
            g["ols_r2_quarter"] = round(r2, 4)
            g["ols_slope_quarter"] = round(float(slope), 4)
            g["ols_intercept_quarter"] = round(float(intercept), 4)
        else:
            g["ols_predicted_pb"] = np.nan
            g["ols_residual_pct"] = np.nan
            g["ols_r2_quarter"] = np.nan
            g["ols_slope_quarter"] = np.nan
            g["ols_intercept_quarter"] = np.nan

        out_parts.append(g)

    enriched = pd.concat(out_parts, ignore_index=True).drop(
        columns=["owners_equity", "total_assets", "cash_and_gold", "balances_with_sbv"]
    )
    enriched = enriched.sort_values(["ticker", "fiscal_year", "fiscal_quarter"]).reset_index(drop=True)
    logger.info(
        "Enriched %d ratio rows | CAR==0 count=%d | 2026Q3 CAMELS finite=%d",
        len(enriched),
        int((enriched["capital_adequacy_ratio"] == 0).sum()),
        int(enriched[(enriched["fiscal_year"] == 2026) & (enriched["fiscal_quarter"] == 3)]["camels_composite"].notna().sum()),
    )
    return enriched


def sync_camels_ols_to_postgres(conn, df_enriched: pd.DataFrame) -> None:
    """Add & update CAMELS/OLS columns + clean CAR in mart_camels.fact_quarterly_banking_ratios."""
    cur = conn.cursor()
    cur.execute(
        """
        ALTER TABLE mart_camels.fact_quarterly_banking_ratios
            ADD COLUMN IF NOT EXISTS is_car_carried_forward BOOLEAN,
            ADD COLUMN IF NOT EXISTS is_c_equity_proxy BOOLEAN,
            ADD COLUMN IF NOT EXISTS camels_c NUMERIC(8,2),
            ADD COLUMN IF NOT EXISTS camels_a NUMERIC(8,2),
            ADD COLUMN IF NOT EXISTS camels_m NUMERIC(8,2),
            ADD COLUMN IF NOT EXISTS camels_e NUMERIC(8,2),
            ADD COLUMN IF NOT EXISTS camels_l NUMERIC(8,2),
            ADD COLUMN IF NOT EXISTS camels_s NUMERIC(8,2),
            ADD COLUMN IF NOT EXISTS camels_composite NUMERIC(8,2),
            ADD COLUMN IF NOT EXISTS ols_predicted_pb NUMERIC(10,4),
            ADD COLUMN IF NOT EXISTS ols_residual_pct NUMERIC(10,2),
            ADD COLUMN IF NOT EXISTS ols_r2_quarter NUMERIC(8,4),
            ADD COLUMN IF NOT EXISTS is_ols_outlier BOOLEAN,
            ADD COLUMN IF NOT EXISTS ols_outlier_reason VARCHAR(80);
        """
    )
    sql = """
        UPDATE mart_camels.fact_quarterly_banking_ratios
        SET capital_adequacy_ratio = %s,
            is_car_carried_forward = %s,
            is_c_equity_proxy = %s,
            camels_c = %s,
            camels_a = %s,
            camels_m = %s,
            camels_e = %s,
            camels_l = %s,
            camels_s = %s,
            camels_composite = %s,
            ols_predicted_pb = %s,
            ols_residual_pct = %s,
            ols_r2_quarter = %s,
            is_ols_outlier = %s,
            ols_outlier_reason = %s
        WHERE bank_sk = %s AND fiscal_year = %s AND fiscal_quarter = %s
    """
    params = []
    for r in df_enriched.itertuples(index=False):
        def _clean(val):
            return None if pd.isna(val) else float(val)

        params.append(
            (
                _clean(r.capital_adequacy_ratio),
                bool(r.is_car_carried_forward),
                bool(r.is_c_equity_proxy),
                _clean(r.camels_c),
                _clean(r.camels_a),
                _clean(r.camels_m),
                _clean(r.camels_e),
                _clean(r.camels_l),
                _clean(r.camels_s),
                _clean(r.camels_composite),
                _clean(r.ols_predicted_pb),
                _clean(r.ols_residual_pct),
                _clean(r.ols_r2_quarter),
                bool(r.is_ols_outlier),
                None if pd.isna(r.ols_outlier_reason) else str(r.ols_outlier_reason),
                int(r.bank_sk),
                int(r.fiscal_year),
                int(r.fiscal_quarter),
            )
        )
    cur.executemany(sql, params)
    conn.commit()
    logger.info("Synced %d rows of CAMELS & OLS into mart_camels.fact_quarterly_banking_ratios", len(params))
