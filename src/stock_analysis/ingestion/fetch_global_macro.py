"""Fetch global macro daily series (DXY, US10Y, Brent, Gold) from Yahoo Finance with cache fallback."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Optional

import numpy as np
import pandas as pd
import requests
from psycopg2.extras import execute_values

from stock_analysis.common.paths import BRONZE_MACRO_DIR, setup_logger

logger = setup_logger("fetch_global_macro", "pipeline.log")

GLOBAL_CACHE_PATH = BRONZE_MACRO_DIR / "global_macro_yahoo.parquet"

YAHOO_SYMBOLS: Dict[str, Dict[str, str]] = {
    "DX-Y.NYB": {
        "col": "dxy_close",
        "code": "GLOBAL_DXY_CLOSE",
        "name": "US Dollar Index (DXY)",
        "category": "GLOBAL_FX",
        "unit": "Index",
    },
    "^TNX": {
        "col": "us10y_yield",
        "code": "GLOBAL_US10Y_YIELD",
        "name": "US 10-Year Treasury Yield",
        "category": "GLOBAL_RATES",
        "unit": "%",
    },
    "BZ=F": {
        "col": "brent_close",
        "code": "GLOBAL_BRENT_CLOSE",
        "name": "Brent Crude Oil Futures",
        "category": "GLOBAL_COMMODITY",
        "unit": "USD/bbl",
    },
    "GC=F": {
        "col": "gold_close",
        "code": "GLOBAL_GOLD_CLOSE",
        "name": "Gold Futures (COMEX)",
        "category": "GLOBAL_COMMODITY",
        "unit": "USD/oz",
    },
}


def fetch_yahoo_series(symbol: str, range_str: str = "10y") -> Optional[pd.DataFrame]:
    """Fetch daily close prices from Yahoo Finance v8 chart endpoint."""
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range={range_str}&interval=1d"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()
    payload = resp.json()["chart"]["result"][0]
    timestamps = payload.get("timestamp", [])
    closes = payload.get("indicators", {}).get("quote", [{}])[0].get("close", [])
    if not timestamps or not closes:
        return None
    dates = [datetime.fromtimestamp(ts, tz=timezone.utc).date() for ts in timestamps]
    df = pd.DataFrame({"trading_date": dates, "value": pd.to_numeric(closes, errors="coerce")})
    df = df.dropna(subset=["value"]).drop_duplicates(subset=["trading_date"], keep="last")
    return df.sort_values("trading_date").reset_index(drop=True)


def fetch_all_global_macro(use_cache_on_error: bool = True) -> pd.DataFrame:
    """Return wide DataFrame keyed by trading_date with dxy_close, us10y_yield, brent_close, gold_close."""
    BRONZE_MACRO_DIR.mkdir(parents=True, exist_ok=True)
    frames = []
    for symbol, meta in YAHOO_SYMBOLS.items():
        col = meta["col"]
        try:
            df_s = fetch_yahoo_series(symbol)
            if df_s is not None and not df_s.empty:
                frames.append(df_s.rename(columns={"value": col}).set_index("trading_date"))
                logger.info("Fetched %s (%s): %d rows", symbol, col, len(df_s))
        except Exception as exc:
            logger.warning("Failed fetching %s: %s", symbol, exc)

    if frames:
        wide = pd.concat(frames, axis=1).sort_index().reset_index()
        wide["trading_date"] = pd.to_datetime(wide["trading_date"]).dt.date
        wide.to_parquet(GLOBAL_CACHE_PATH, index=False)
        logger.info("Cached global macro (%d rows) -> %s", len(wide), GLOBAL_CACHE_PATH)
        return wide

    if use_cache_on_error and GLOBAL_CACHE_PATH.exists():
        logger.warning("Using cached global macro -> %s", GLOBAL_CACHE_PATH)
        df_cached = pd.read_parquet(GLOBAL_CACHE_PATH)
        df_cached["trading_date"] = pd.to_datetime(df_cached["trading_date"]).dt.date
        return df_cached

    raise RuntimeError("Unable to fetch global macro series and no cache file exists.")


def upsert_global_macro_to_postgres(conn, df_global: pd.DataFrame) -> int:
    """Upsert DXY, US10Y, Brent, Gold rows into mart_technical.fact_macro_indicators."""
    if df_global.empty:
        return 0

    cur = conn.cursor()
    dates = sorted(set(pd.to_datetime(df_global["trading_date"]).dt.date))

    # Ensure every date exists in master_data.dim_date
    dim_rows = []
    for d in dates:
        date_sk = int(d.strftime("%Y%m%d"))
        quarter = (d.month - 1) // 3 + 1
        q_name = f"{d.year}Q{quarter}"
        dow = d.isoweekday()
        dim_rows.append(
            (date_sk, d, d.year, quarter, d.month, d.day, dow, q_name, dow >= 6, dow < 6, False, False)
        )
    execute_values(
        cur,
        """
        INSERT INTO master_data.dim_date
            (date_sk, full_date, year, quarter, month, day, day_of_week, quarter_name,
             is_weekend, is_trading_day, is_month_end, is_quarter_end)
        VALUES %s
        ON CONFLICT (date_sk) DO NOTHING
        """,
        dim_rows,
        page_size=2000,
    )

    records = []
    for _, r in df_global.iterrows():
        d = pd.to_datetime(r["trading_date"]).date()
        date_sk = int(d.strftime("%Y%m%d"))
        for meta in YAHOO_SYMBOLS.values():
            val = r.get(meta["col"])
            if pd.notna(val):
                records.append(
                    (
                        date_sk,
                        meta["code"],
                        meta["name"],
                        meta["category"],
                        float(val),
                        meta["unit"],
                        "DAILY",
                    )
                )

    if records:
        execute_values(
            cur,
            """
            INSERT INTO mart_technical.fact_macro_indicators
                (date_sk, indicator_code, indicator_name, category, value, unit, frequency)
            VALUES %s
            ON CONFLICT (indicator_code, date_sk) DO UPDATE SET
                value = EXCLUDED.value,
                indicator_name = EXCLUDED.indicator_name
            """,
            records,
            page_size=2000,
        )
    conn.commit()
    logger.info("Upserted %d global macro indicator rows into PostgreSQL", len(records))
    return len(records)


def clean_usdvnd_series(s: pd.Series) -> pd.Series:
    """
    Chronologically clean USD/VND rate without look-ahead bias:
    1) Rescale 1000x unit-drop typos in [15, 35] -> [15000, 35000].
    2) Set values outside [15000, 35000] to NaN.
    3) Suppress single-day spikes > 5% vs last valid rate to NaN, then ffill/bfill.
    """
    vals = pd.to_numeric(s, errors="coerce").copy()
    scale_mask = vals.between(15.0, 35.0)
    vals.loc[scale_mask] = vals.loc[scale_mask] * 1000.0
    vals = vals.where(vals.between(15000.0, 35000.0), np.nan)

    cleaned = vals.to_numpy(dtype=float, copy=True)
    last_valid: float | None = None
    for i in range(len(cleaned)):
        v = cleaned[i]
        if np.isnan(v):
            continue
        if last_valid is not None and abs(v / last_valid - 1.0) > 0.05:
            cleaned[i] = np.nan
        else:
            last_valid = v

    out = pd.Series(cleaned, index=s.index).ffill().bfill()
    return out


def sync_clean_usdvnd_to_postgres(conn) -> int:
    """Clean USDVND_RATE directly in mart_technical.fact_macro_indicators so PG matches Parquet."""
    df_db = pd.read_sql(
        """
        SELECT m.fact_id, d.full_date AS trading_date, m.value::float8 AS value
        FROM mart_technical.fact_macro_indicators m
        JOIN master_data.dim_date d ON m.date_sk = d.date_sk
        WHERE m.indicator_code = 'USDVND_RATE'
        ORDER BY d.full_date ASC
        """,
        conn,
    )
    if df_db.empty:
        return 0
    cleaned = clean_usdvnd_series(df_db["value"])
    changed_mask = (cleaned - df_db["value"]).abs() > 1e-6
    updates = [
        (float(cleaned.iat[i]), int(df_db["fact_id"].iat[i]))
        for i in df_db.index[changed_mask]
    ]
    if updates:
        cur = conn.cursor()
        cur.executemany(
            "UPDATE mart_technical.fact_macro_indicators SET value = %s WHERE fact_id = %s",
            updates,
        )
        conn.commit()
    logger.info("Cleaned USDVND_RATE in PostgreSQL (%d rows updated)", len(updates))
    return len(updates)
