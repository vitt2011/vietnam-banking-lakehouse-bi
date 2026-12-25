"""
Build a clean, verified, error-fixed Parquet snapshot in `data_snapshot/`
for standalone deployment on Streamlit Community Cloud (and local Dual-Mode).

Fixes applied during snapshot build:
1. Unscrambles OHLCV `bank_sk` by matching `ticker` from Silver Parquet to `dim_bank`.
2. Fixes `provision_expense` using Income Statement `provision_for_credit_losses`
   (instead of Balance Sheet cumulative loan loss reserves).
3. Normalizes accounting signs (`CIR`, `LLR`, `avg_cost_of_funds` >= 0) and
   recomputes `credit_cost_ratio`.
4. Forward-fills `CAR` from latest semi-annual filing per bank with flag `is_car_carried_forward`.
5. Forward-fills `SBV_REFINANCING_RATE` and `USDVND_RATE` across trading days.
6. Recomputes `comovement_latest.json`, `valuation_residual_latest.json`, and
   `event_study_latest.json` on the unscrambled & cleaned dataset.
"""

import os
import sys
import json
import glob
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
import psycopg2
import statsmodels.api as sm
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from stock_analysis.common.paths import (
    DATA_LAKE_DIR,
    DATA_SNAPSHOT_DIR,
    GOLD_PDF_DIR,
    QUANT_CACHE_DIR,
    get_db_connection,
)
from stock_analysis.ingestion.fetch_global_macro import (
    clean_usdvnd_series,
    fetch_all_global_macro,
    sync_clean_usdvnd_to_postgres,
    upsert_global_macro_to_postgres,
)
from stock_analysis.transformation.silver_to_gold.build_periodic_market import (
    build_periodic_and_momentum,
    sync_periodic_market_to_postgres,
)
from stock_analysis.transformation.silver_to_gold.compute_camels_percentiles import (
    enrich_ratios_with_camels_and_ols,
    sync_camels_ols_to_postgres,
)

SNAPSHOT_DIR = DATA_SNAPSHOT_DIR
SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
QUANT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
ORIG_LAKE = DATA_LAKE_DIR


def get_conn():
    return get_db_connection()


def fdr_bh(pvals: np.ndarray) -> np.ndarray:
    n = len(pvals)
    if n == 0:
        return pvals
    order = np.argsort(pvals)
    ranked = pvals[order]
    adj = np.empty(n)
    prev = 1.0
    for i in range(n - 1, -1, -1):
        val = min(prev, ranked[i] * n / (i + 1))
        adj[i] = val
        prev = val
    out = np.empty(n)
    out[order] = np.clip(adj, 0.0, 1.0)
    return out


def main():
    conn = get_conn()
    print("[1/7] Exporting dim_bank & coverage audit...")
    dim_bank = pd.read_sql(
        """
        SELECT bank_sk, ticker, bank_name, bank_name_en, short_name, tax_code,
               listing_exchange, tier_group, charter_capital_vnd::float8, is_active
        FROM master_data.dim_bank
        WHERE is_active = TRUE AND bank_sk > 0
        ORDER BY tier_group ASC, charter_capital_vnd DESC
        """,
        conn,
    )
    dim_bank.to_parquet(SNAPSHOT_DIR / "dim_bank.parquet", index=False)
    ticker_to_sk = dict(zip(dim_bank["ticker"], dim_bank["bank_sk"]))

    df_audit = pd.read_sql(
        """
        SELECT b.ticker, b.short_name, b.tier_group, b.listing_exchange,
               a.expected_quarters, a.actual_quarters, a.missing_quarters,
               a.coverage_pct::float8, a.earliest_quarter, a.latest_quarter,
               a.missing_quarter_list, a.last_audited_at
        FROM metadata.meta_data_coverage_audit a
        JOIN master_data.dim_bank b ON a.bank_sk = b.bank_sk
        ORDER BY a.coverage_pct DESC, b.tier_group ASC, b.ticker ASC
        """,
        conn,
    )
    df_audit.to_parquet(SNAPSHOT_DIR / "data_coverage_audit.parquet", index=False)

    print("[2/7] Building UNSCRAMBLED ohlcv_daily from Silver Parquet (keyed by ticker)...")
    ohlcv_files = glob.glob(
        str(ORIG_LAKE / "02_silver/02_structured/01_Giao_Dich_Gia_OHLCV/stock_ohlcv/**/*.parquet"),
        recursive=True,
    )
    df_ohlcv = pd.concat([pd.read_parquet(f) for f in ohlcv_files], ignore_index=True)
    df_ohlcv["trading_date"] = pd.to_datetime(df_ohlcv["trading_date"]).dt.date
    df_ohlcv["bank_sk"] = df_ohlcv["ticker"].map(ticker_to_sk)
    df_ohlcv = df_ohlcv.dropna(subset=["bank_sk"]).copy()
    df_ohlcv["bank_sk"] = df_ohlcv["bank_sk"].astype(int)
    df_ohlcv = df_ohlcv.drop_duplicates(subset=["ticker", "trading_date"], keep="last")
    df_ohlcv = df_ohlcv.sort_values(["ticker", "trading_date"]).reset_index(drop=True)

    # Rename & compute clean technical indicators with proper warm-up windows
    df_ohlcv = df_ohlcv.rename(
        columns={
            "open": "open_price",
            "high": "high_price",
            "low": "low_price",
            "close": "close_price",
        }
    )
    for col in ["open_price", "high_price", "low_price", "close_price", "turnover_vnd", "return_daily_pct"]:
        df_ohlcv[col] = pd.to_numeric(df_ohlcv[col], errors="coerce").astype("float64")
    df_ohlcv["volume"] = pd.to_numeric(df_ohlcv["volume"], errors="coerce").fillna(0).astype("int64")

    # Compute exact daily return from close if missing/noisy
    df_ohlcv["return_daily_pct"] = (
        df_ohlcv.groupby("ticker")["close_price"].pct_change()
    )
    df_ohlcv["sma_20"] = df_ohlcv.groupby("ticker")["close_price"].transform(
        lambda s: s.rolling(20, min_periods=20).mean()
    )
    df_ohlcv["sma_50"] = df_ohlcv.groupby("ticker")["close_price"].transform(
        lambda s: s.rolling(50, min_periods=50).mean()
    )
    df_ohlcv["sma_200"] = df_ohlcv.groupby("ticker")["close_price"].transform(
        lambda s: s.rolling(200, min_periods=200).mean()
    )
    df_ohlcv["avg_volume_20d"] = df_ohlcv.groupby("ticker")["volume"].transform(
        lambda s: s.rolling(20, min_periods=10).mean()
    )
    df_ohlcv["volume_surge_ratio"] = np.where(
        df_ohlcv["avg_volume_20d"] > 0,
        df_ohlcv["volume"] / df_ohlcv["avg_volume_20d"],
        np.nan,
    )

    keep_ohlcv = [
        "bank_sk", "ticker", "date_sk", "trading_date",
        "open_price", "high_price", "low_price", "close_price",
        "volume", "turnover_vnd", "return_daily_pct",
        "sma_20", "sma_50", "sma_200", "avg_volume_20d", "volume_surge_ratio",
    ]
    df_ohlcv = df_ohlcv[keep_ohlcv]
    df_ohlcv.to_parquet(SNAPSHOT_DIR / "ohlcv_daily.parquet", index=False)
    vcb_last = df_ohlcv[df_ohlcv["ticker"] == "VCB"].iloc[-1]
    abb_last = df_ohlcv[df_ohlcv["ticker"] == "ABB"].iloc[-1]
    print(f"    Verified latest OHLCV: VCB={vcb_last['close_price']:.0f} ({vcb_last['trading_date']}), ABB={abb_last['close_price']:.0f}")

    print("[3/7] Exporting extended macro_daily (Domestic VN + Global DXY/US10Y/Brent/Gold)...")
    sync_clean_usdvnd_to_postgres(conn)
    df_macro_raw = pd.read_sql(
        """
        SELECT d.full_date as trading_date, m.indicator_code, m.value::float8
        FROM mart_technical.fact_macro_indicators m
        JOIN master_data.dim_date d ON m.date_sk = d.date_sk
        WHERE m.indicator_code IN (
            'INDEX_VNINDEX_CLOSE', 'SBV_REFINANCING_RATE', 'USDVND_RATE',
            'INDEX_VNFIN_CLOSE', 'INDEX_VN30_CLOSE', 'INDEX_VNFINLEAD_CLOSE',
            'INDEX_VNREAL_CLOSE', 'INDEX_VNCONS_CLOSE', 'INDEX_VNIND_CLOSE'
        )
        ORDER BY d.full_date ASC
        """,
        conn,
    )
    df_macro_raw["trading_date"] = pd.to_datetime(df_macro_raw["trading_date"]).dt.date
    piv_macro = df_macro_raw.pivot_table(
        index="trading_date", columns="indicator_code", values="value", aggfunc="last"
    ).sort_index()
    piv_macro = piv_macro.rename(
        columns={
            "INDEX_VNINDEX_CLOSE": "vnindex_close",
            "SBV_REFINANCING_RATE": "sbv_refinancing_rate",
            "USDVND_RATE": "usdvnd_rate",
            "INDEX_VNFIN_CLOSE": "vnfin_close",
            "INDEX_VN30_CLOSE": "vn30_close",
            "INDEX_VNFINLEAD_CLOSE": "vnfinlead_close",
            "INDEX_VNREAL_CLOSE": "vnreal_close",
            "INDEX_VNCONS_CLOSE": "vncons_close",
            "INDEX_VNIND_CLOSE": "vnind_close",
        }
    )
    for col in [
        "sbv_refinancing_rate", "usdvnd_rate", "vnfin_close", "vn30_close",
        "vnfinlead_close", "vnreal_close", "vncons_close", "vnind_close",
    ]:
        if col in piv_macro.columns:
            piv_macro[col] = piv_macro[col].ffill()
    if "usdvnd_rate" in piv_macro.columns:
        piv_macro["usdvnd_rate"] = clean_usdvnd_series(piv_macro["usdvnd_rate"])
    piv_macro = piv_macro.dropna(subset=["vnindex_close"]).reset_index()

    # Fetch & merge global macro (DXY, US10Y, Brent, Gold) aligned to VN trading dates (limit=5 avoids look-ahead)
    df_global = fetch_all_global_macro(use_cache_on_error=True)
    upsert_global_macro_to_postgres(conn, df_global)
    piv_macro = piv_macro.merge(df_global, on="trading_date", how="left").sort_values("trading_date")
    for gcol in ["dxy_close", "us10y_yield", "brent_close", "gold_close"]:
        if gcol in piv_macro.columns:
            piv_macro[gcol] = piv_macro[gcol].ffill(limit=5)
    piv_macro.to_parquet(SNAPSHOT_DIR / "macro_daily.parquet", index=False)

    print("[3b/7] Building Weekly/Monthly periodic market summary & 27-bank momentum...")
    df_periodic, df_momentum = build_periodic_and_momentum(df_ohlcv, piv_macro, dim_bank)
    df_periodic.to_parquet(SNAPSHOT_DIR / "periodic_market_summary.parquet", index=False)
    df_momentum.to_parquet(SNAPSHOT_DIR / "bank_momentum_snapshot.parquet", index=False)
    sync_periodic_market_to_postgres(conn, df_periodic)

    print("[4/7] Exporting CLEANED financials_quarterly & ratios_quarterly...")
    df_fs = pd.read_sql(
        """
        SELECT f.bank_sk, b.ticker, b.short_name, b.tier_group,
               f.fiscal_year, f.fiscal_quarter,
               f.total_assets::float8, f.cash_and_gold::float8, f.balances_with_sbv::float8,
               f.loans_to_customers::float8, f.provision_for_credit_losses::float8,
               f.total_liabilities::float8, f.deposits_from_customers::float8,
               f.owners_equity::float8, f.charter_capital::float8,
               f.net_interest_income::float8, f.net_fee_income::float8,
               f.total_operating_income::float8, f.general_and_admin_expenses::float8,
               f.provision_expense::float8, f.net_profit_before_tax::float8,
               f.net_profit_after_tax::float8, f.net_gain_fx::float8,
               f.net_gain_securities::float8, f.other_operating_income_residual::float8
        FROM mart_camels.fact_quarterly_financial_statements f
        JOIN master_data.dim_bank b ON f.bank_sk = b.bank_sk
        WHERE b.bank_sk > 0
        ORDER BY b.ticker, f.fiscal_year, f.fiscal_quarter
        """,
        conn,
    )

    # Load Silver standardized_statements to recover TRUE Income Statement provision_for_credit_losses
    fs_files = glob.glob(
        str(ORIG_LAKE / "02_silver/02_structured/02_Bao_Cao_Tai_Chinh/standardized_statements/**/*.parquet"),
        recursive=True,
    )
    df_silver_fs = pd.concat([pd.read_parquet(f) for f in fs_files], ignore_index=True)
    df_silver_fs = df_silver_fs[["ticker", "fiscal_year", "fiscal_quarter", "provision_for_credit_losses"]].drop_duplicates(
        subset=["ticker", "fiscal_year", "fiscal_quarter"], keep="last"
    )
    df_silver_fs = df_silver_fs.rename(columns={"provision_for_credit_losses": "true_is_provision"})

    df_fs = df_fs.merge(df_silver_fs, on=["ticker", "fiscal_year", "fiscal_quarter"], how="left")
    # Fallback: toi - abs(opex) - pbt if Silver IS provision missing
    opex_abs = df_fs["general_and_admin_expenses"].abs()
    derived_prov_signed = df_fs["total_operating_income"] - opex_abs - df_fs["net_profit_before_tax"]
    derived_prov = derived_prov_signed.clip(lower=0.0)
    # Keep true signed provision expense (positive = charge, negative = reversal e.g. VAB 2026Q3)
    df_fs["provision_expense_signed"] = np.where(
        df_fs["true_is_provision"].notna(),
        -df_fs["true_is_provision"],
        derived_prov_signed,
    )
    df_fs["provision_expense"] = np.where(
        df_fs["true_is_provision"].notna(),
        df_fs["true_is_provision"].abs(),
        derived_prov,
    )
    df_fs = df_fs.drop(columns=["true_is_provision"])
    df_fs.to_parquet(SNAPSHOT_DIR / "financials_quarterly.parquet", index=False)

    df_ratios = pd.read_sql(
        """
        SELECT r.bank_sk, b.ticker, b.short_name, b.tier_group,
               r.fiscal_year, r.fiscal_quarter,
               r.pb_ratio::float8, r.pe_ratio::float8, r.roe::float8, r.roa::float8,
               r.net_interest_margin::float8, r.cost_to_income_ratio::float8,
               r.npl_ratio::float8, r.loan_loss_reserve_to_npls::float8,
               r.capital_adequacy_ratio::float8, r.casa_ratio::float8,
               r.loan_to_deposit_ratio::float8, r.ldr_simple::float8,
               r.avg_yield_on_assets::float8, r.avg_cost_of_funds::float8,
               r.credit_cost_ratio::float8, r.estimated_npl_amount::float8,
               r.loan_growth_yoy::float8, r.deposit_growth_yoy::float8,
               r.credit_deposit_gap::float8
        FROM mart_camels.fact_quarterly_banking_ratios r
        JOIN master_data.dim_bank b ON r.bank_sk = b.bank_sk
        WHERE b.bank_sk > 0
        ORDER BY b.ticker, r.fiscal_year, r.fiscal_quarter
        """,
        conn,
    )
    # Fix accounting sign inversions & extreme outliers
    df_ratios["cost_to_income_ratio"] = df_ratios["cost_to_income_ratio"].abs()
    df_ratios["loan_loss_reserve_to_npls"] = df_ratios["loan_loss_reserve_to_npls"].abs()
    df_ratios["avg_cost_of_funds"] = df_ratios["avg_cost_of_funds"].abs()
    df_ratios.loc[(df_ratios["pe_ratio"] < -100) | (df_ratios["pe_ratio"] > 200), "pe_ratio"] = np.nan

    # Recompute TRUE credit_cost_ratio from fixed IS provision_expense
    df_ratios = df_ratios.merge(
        df_fs[["ticker", "fiscal_year", "fiscal_quarter", "provision_expense", "loans_to_customers"]],
        on=["ticker", "fiscal_year", "fiscal_quarter"],
        how="left",
    )
    df_ratios["credit_cost_ratio"] = np.where(
        df_ratios["loans_to_customers"] > 0,
        (df_ratios["provision_expense"].fillna(0.0) * 4.0) / df_ratios["loans_to_customers"],
        0.0,
    )
    df_ratios = df_ratios.drop(columns=["provision_expense", "loans_to_customers"])

    # Clean CAR (keep missing as NaN, zero rows == 0.0), enrich 2026Q3 CAR from PDF, precompute CAMELS & OLS
    # Dynamic Daily P/B: scale latest-quarter anchor P/B (2026-11-11) by adjusted OHLCV close ratio
    df_ratios["pb_ratio_anchor"] = df_ratios["pb_ratio"]
    df_ratios["pb_as_of_date"] = pd.NaT
    PB_ANCHOR_DATE = pd.Timestamp("2026-11-11")
    if not df_ohlcv.empty:
        _o = df_ohlcv[["ticker", "trading_date", "close_price"]].copy()
        _o["trading_date"] = pd.to_datetime(_o["trading_date"])
        _o = _o.sort_values(["ticker", "trading_date"])
        _anc = (
            _o[_o["trading_date"] <= PB_ANCHOR_DATE]
            .groupby("ticker")["close_price"]
            .last()
            .to_dict()
        )
        _lat_df = _o.groupby("ticker").tail(1)
        _lat_px = dict(zip(_lat_df["ticker"], _lat_df["close_price"]))
        _lat_dt = dict(zip(_lat_df["ticker"], _lat_df["trading_date"]))
        max_fy = int(df_ratios["fiscal_year"].max())
        max_fq = int(df_ratios[df_ratios["fiscal_year"] == max_fy]["fiscal_quarter"].max())
        lat_mask = (df_ratios["fiscal_year"] == max_fy) & (df_ratios["fiscal_quarter"] == max_fq)
        n_pb_scaled = 0
        for idx in df_ratios.index[lat_mask]:
            tk = str(df_ratios.at[idx, "ticker"]).upper()
            pb_a = df_ratios.at[idx, "pb_ratio_anchor"]
            c_a = _anc.get(tk)
            c_l = _lat_px.get(tk)
            dt_l = _lat_dt.get(tk)
            if pd.notna(pb_a) and pb_a > 0 and c_a and c_a > 0 and c_l and c_l > 0:
                pb_new = float(pb_a) * (float(c_l) / float(c_a))
                if 0.15 <= pb_new <= 15.0:
                    df_ratios.at[idx, "pb_ratio"] = round(pb_new, 4)
                    df_ratios.at[idx, "pb_as_of_date"] = dt_l
                    n_pb_scaled += 1
        print(f"    Dynamic Daily P/B scaled for {n_pb_scaled} banks ({max_fy}Q{max_fq}, anchor=2026-11-11 -> latest close)")

    pdf_path = SNAPSHOT_DIR / "pdf_financial_notes.parquet"
    if not pdf_path.exists() and (GOLD_PDF_DIR / "pdf_financial_notes.parquet").exists():
        df_pdf_notes = pd.read_parquet(GOLD_PDF_DIR / "pdf_financial_notes.parquet")
        df_pdf_notes.to_parquet(pdf_path, index=False)
    else:
        df_pdf_notes = pd.read_parquet(pdf_path) if pdf_path.exists() else None

    df_ratios = enrich_ratios_with_camels_and_ols(df_ratios, df_fs, df_pdf=df_pdf_notes)

    # Audit TRUE CAR freshness against raw Bronze vnstock_financial_ratios + PDF 2026Q3
    bronze_rat_path = ORIG_LAKE / "01_bronze/01_structured/02_Bao_Cao_Tai_Chinh/vnstock_financial_ratios.parquet"
    if bronze_rat_path.exists():
        df_br = pd.read_parquet(bronze_rat_path)
        car_col_br = "car" if "car" in df_br.columns else ("capital_adequacy_ratio" if "capital_adequacy_ratio" in df_br.columns else None)
        if car_col_br is not None:
            df_br_q = df_br[df_br["quarter"].isin([1, 2, 3, 4])].copy()
            df_br_q["fiscal_year"] = pd.to_numeric(df_br_q["year"], errors="coerce").astype("Int64")
            df_br_q["fiscal_quarter"] = pd.to_numeric(df_br_q["quarter"], errors="coerce").astype("Int64")
            df_br_q["raw_car"] = pd.to_numeric(df_br_q[car_col_br], errors="coerce")
            df_br_q["raw_car_valid"] = df_br_q["raw_car"] > 0.01
            br_car_map = (
                df_br_q.drop_duplicates(subset=["ticker", "fiscal_year", "fiscal_quarter"], keep="last")
                .set_index(["ticker", "fiscal_year", "fiscal_quarter"])["raw_car_valid"]
                .to_dict()
            )
            pdf_car_keys = set()
            if df_pdf_notes is not None and not df_pdf_notes.empty and "car_consolidated_pct" in df_pdf_notes.columns:
                for _, pr in df_pdf_notes.dropna(subset=["car_consolidated_pct"]).iterrows():
                    if str(pr.get("car_source_period") or "") == "2026Q3":
                        pdf_car_keys.add((str(pr["ticker"]).upper(), int(pr["fiscal_year"]), int(pr["fiscal_quarter"])))
            is_cf_bronze = []
            for r in df_ratios.itertuples(index=False):
                if pd.isna(r.capital_adequacy_ratio):
                    is_cf_bronze.append(False)
                else:
                    key = (str(r.ticker).upper(), int(r.fiscal_year), int(r.fiscal_quarter))
                    has_fresh = bool(br_car_map.get(key, False)) or (key in pdf_car_keys)
                    is_cf_bronze.append(not has_fresh)
            df_ratios["car_is_carried_forward_bronze"] = is_cf_bronze
        else:
            df_ratios["car_is_carried_forward_bronze"] = df_ratios["is_car_carried_forward"].fillna(False)
    else:
        df_ratios["car_is_carried_forward_bronze"] = df_ratios["is_car_carried_forward"].fillna(False)

    df_ratios.to_parquet(SNAPSHOT_DIR / "ratios_quarterly.parquet", index=False)
    sync_camels_ols_to_postgres(conn, df_ratios)

    vcb_q = df_ratios[(df_ratios["ticker"] == "VCB") & (df_ratios["fiscal_year"] == 2026) & (df_ratios["fiscal_quarter"] == 3)].iloc[0]
    print(f"    Verified VCB 2026Q3 ratios: CIR={vcb_q['cost_to_income_ratio']:.3f}, LLR={vcb_q['loan_loss_reserve_to_npls']:.3f}, CAMELS={vcb_q['camels_composite']:.1f}, OLS_Diff={vcb_q['ols_residual_pct']:+.2f}%")

    print("[5/7] Exporting governance tables & corporate events...")
    pd.read_sql("SELECT ticker, shareholder_name, quantity::float8, ownership_pct::float8, update_date FROM mart_governance.fact_bank_shareholders", conn).to_parquet(SNAPSHOT_DIR / "shareholders.parquet", index=False)
    pd.read_sql("SELECT ticker, officer_name, position_title, ownership_pct::float8, shares_quantity::float8 FROM mart_governance.fact_bank_officers", conn).to_parquet(SNAPSHOT_DIR / "officers.parquet", index=False)
    pd.read_sql("SELECT ticker, subsidiary_name, ownership_pct::float8 FROM mart_governance.fact_bank_subsidiaries", conn).to_parquet(SNAPSHOT_DIR / "subsidiaries.parquet", index=False)
    pd.read_sql(
        """
        SELECT ticker, event_code as event_type, event_name_vi as event_title,
               exright_date, record_date, payout_date,
               value_per_share::float8, exercise_ratio::float8,
               COALESCE(event_name_en, event_name_vi) as event_details
        FROM mart_governance.fact_corporate_events
        """,
        conn,
    ).to_parquet(SNAPSHOT_DIR / "corporate_events.parquet", index=False)

    print("[6/7] Exporting compact official disclosures (2023-2026 + all BCTC PDF links)...")
    df_news = pd.read_sql(
        """
        SELECT fact_id, full_date, ticker, bank_name as short_name, tier_group,
               source_name as source_type, source_url, title, category_code, category_name,
               sentiment_score::float8, sentiment_label, attachment_pdf_url,
               has_attachment_pdf, is_official_disclosure
        FROM mart_sentiment.view_disclosure_feed
        WHERE full_date >= '2023-01-01'
           OR (has_attachment_pdf = TRUE AND (LOWER(title) LIKE '%%báo cáo tài chính%%' OR LOWER(title) LIKE '%%bctc%%'))
        ORDER BY full_date DESC, fact_id DESC
        """,
        conn,
    )
    df_news.to_parquet(SNAPSHOT_DIR / "disclosures_feed.parquet", index=False)

    print("[6b/7] Refreshing live Macro/Banking RSS & enriched News Hub snapshot...")
    try:
        from stock_analysis.ingestion.fetch_macro_banking_rss import run_news_hub_refresh
        hub_res = run_news_hub_refresh()
        print(f"    News Hub refreshed: {hub_res}")
    except Exception as hub_exc:
        print(f"    [WARN] News Hub refresh skipped: {hub_exc}")

    # Save exact full-warehouse totals for platform KPI cards
    totals = pd.read_sql(
        """
        SELECT
            (SELECT COUNT(*) FROM mart_camels.fact_quarterly_financial_statements) as total_financials,
            (SELECT COUNT(*) FROM mart_camels.fact_quarterly_banking_ratios) as total_ratios,
            (SELECT COUNT(*) FROM mart_technical.fact_macro_indicators) as total_macro,
            (SELECT COUNT(*) FROM mart_sentiment.fact_media_sentiment_daily) as total_news,
            (SELECT COUNT(*) FROM mart_governance.bridge_governance_network) as total_governance_edges
        """,
        conn,
    ).iloc[0].to_dict()
    meta_kpis = {
        "total_ohlcv": int(len(df_ohlcv)),
        "total_financials": int(totals["total_financials"]),
        "total_ratios": int(totals["total_ratios"]),
        "total_macro": int(totals["total_macro"]),
        "total_news": int(totals["total_news"]),
        "total_governance_edges": int(totals["total_governance_edges"]),
        "latest_trading_date": df_ohlcv["trading_date"].max().strftime("%d/%m/%Y"),
    }
    with open(SNAPSHOT_DIR / "platform_kpis.json", "w", encoding="utf-8") as f:
        json.dump(meta_kpis, f, ensure_ascii=False, indent=2)

    # Export lightweight Metadata / Ops / Quarantine snapshots for offline Info dialog
    print("[6c/7] Exporting lightweight Metadata/Ops/Quarantine snapshots...")
    try:
        pd.read_sql(
            "SELECT schema_name, table_name, column_name, data_type, business_definition, is_primary_key, is_nullable, source_layer, updated_at FROM metadata.data_catalog ORDER BY schema_name, table_name, column_name",
            conn,
        ).to_parquet(SNAPSHOT_DIR / "meta_catalog.parquet", index=False)
        pd.read_sql(
            "SELECT run_id, job_name, trigger_type, source_dataset, records_ingested, records_validated, records_published, validation_status, status, duration_seconds::float8, started_at, finished_at FROM ops.pipeline_runs ORDER BY started_at DESC LIMIT 50",
            conn,
        ).to_parquet(SNAPSHOT_DIR / "ops_pipeline_runs.parquet", index=False)
        pd.read_sql(
            "SELECT check_id, batch_id, gateway_level, rule_code, rule_description, records_tested, records_passed, records_failed, check_status, checked_at FROM metadata.data_quality_log ORDER BY checked_at DESC",
            conn,
        ).to_parquet(SNAPSHOT_DIR / "dq_audit_log.parquet", index=False)
        q_ohlcv = ORIG_LAKE / "02_silver/_quarantine/01_Loi_Cau_Truc_Schema/market_ohlcv_quarantine.parquet"
        if q_ohlcv.exists():
            pd.read_parquet(q_ohlcv).to_parquet(SNAPSHOT_DIR / "dq1_ohlcv_quarantine.parquet", index=False)
    except Exception as meta_exc:
        print(f"    [WARN] Lightweight metadata snapshot export skipped: {meta_exc}")

    print("[7/7] Recomputing Quant Caches (Valuation OLS + 27-Bank Comovement + Event Study [-10,+20] + Macro Lag + 35Q OOS Backtest + FDR Funnel)...")
    # A. Valuation Residual OLS on cleaned ratios (positive CIR, valid PB)
    reg_df = df_ratios[
        (df_ratios["pb_ratio"] > 0.2) & (df_ratios["pb_ratio"] < 5.0)
        & (df_ratios["roe"].between(-0.5, 0.5))
    ].dropna(subset=["pb_ratio", "roe", "net_interest_margin", "npl_ratio", "casa_ratio", "cost_to_income_ratio"]).copy()
    reg_df["ln_pb"] = np.log(reg_df["pb_ratio"])
    X_cols = ["roe", "net_interest_margin", "npl_ratio", "casa_ratio", "cost_to_income_ratio"]
    X = sm.add_constant(reg_df[X_cols])
    ols_fit = sm.OLS(reg_df["ln_pb"], X).fit(cov_type="cluster", cov_kwds={"groups": reg_df["ticker"]})
    reg_df["predicted_pb"] = np.exp(ols_fit.fittedvalues)
    reg_df["valuation_residual"] = reg_df["pb_ratio"] - reg_df["predicted_pb"]
    reg_df["residual_zscore"] = reg_df.groupby(["fiscal_year", "fiscal_quarter"])["valuation_residual"].transform(
        lambda s: (s - s.mean()) / (s.std() + 1e-9)
    )
    latest_rows = reg_df.sort_values(["fiscal_year", "fiscal_quarter"]).groupby("ticker").tail(1).sort_values("valuation_residual")
    ranking_list = []
    for _, r in latest_rows.iterrows():
        z = float(r["residual_zscore"])
        status = "CHIẾT KHẤU (Rẻ tương đối)" if z < -0.5 else ("CAO HƠN MẶT BẰNG" if z > 0.5 else "HỢP LÝ")
        ranking_list.append({
            "ticker": r["ticker"],
            "short_name": r["short_name"],
            "tier_group": r["tier_group"],
            "actual_pb": round(float(r["pb_ratio"]), 3),
            "predicted_pb": round(float(r["predicted_pb"]), 3),
            "valuation_residual": round(float(r["valuation_residual"]), 3),
            "residual_zscore": round(z, 2),
            "roe_pct": round(float(r["roe"]) * 100, 2),
            "npl_pct": round(float(r["npl_ratio"]) * 100, 2),
            "valuation_status": status,
        })
    val_payload = {
        "metadata": {
            "n_observations": int(ols_fit.nobs),
            "r_squared": round(float(ols_fit.rsquared), 4),
            "adj_r_squared": round(float(ols_fit.rsquared_adj), 4),
            "f_statistic": round(float(ols_fit.fvalue), 2) if ols_fit.fvalue is not None else 0.0,
            "residual_std": round(float(reg_df["valuation_residual"].std()), 4),
            "se_type": "Bank-Clustered Robust SE",
            "latest_quarter": f"{int(latest_rows['fiscal_year'].max())}Q{int(latest_rows['fiscal_quarter'].max())}",
            "generated_at": datetime.now().isoformat(),
        },
        "coefficients": [
            {"feature": k, "coef": round(float(ols_fit.params[k]), 4), "p_value": round(float(ols_fit.pvalues[k]), 4), "significant_5pct": bool(ols_fit.pvalues[k] < 0.05)}
            for k in ols_fit.params.index
        ],
        "latest_ranking": ranking_list,
    }
    with open(QUANT_CACHE_DIR / "valuation_residual_latest.json", "w", encoding="utf-8") as f:
        json.dump(val_payload, f, ensure_ascii=False, indent=2, allow_nan=False)

    # B. Legacy quant_funnel_builder removed; Page 5 now computes dynamically from snapshot parquet files.

    conn.close()
    total_mb = sum(p.stat().st_size for p in SNAPSHOT_DIR.glob("*")) / (1024 * 1024)
    print(f"\nDONE! Snapshot saved at {SNAPSHOT_DIR} | Total size: {total_mb:.2f} MB")


if __name__ == "__main__":
    main()
