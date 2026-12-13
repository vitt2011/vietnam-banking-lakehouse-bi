"""Build Weekly & Monthly periodic market summaries + 27-bank momentum snapshot."""

from __future__ import annotations

import numpy as np
import pandas as pd
from psycopg2.extras import execute_values

from stock_analysis.common.paths import setup_logger

logger = setup_logger("build_periodic_market", "pipeline.log")


def _resample_ticker(df_tk: pd.DataFrame, df_vni: pd.DataFrame, freq: str, tf_label: str) -> pd.DataFrame:
    df_tk = df_tk.sort_values("trading_date").copy()
    df_tk["dt"] = pd.to_datetime(df_tk["trading_date"])
    df_tk = df_tk.set_index("dt")

    agg = df_tk.resample(freq).agg(
        bank_sk=("bank_sk", "last"),
        ticker=("ticker", "last"),
        period_start=("trading_date", "min"),
        period_end=("trading_date", "max"),
        open_price=("open_price", "first"),
        high_price=("high_price", "max"),
        low_price=("low_price", "min"),
        close_price=("close_price", "last"),
        volume=("volume", "sum"),
        turnover_vnd=("turnover_vnd", "sum"),
    )
    agg = agg.dropna(subset=["close_price", "period_end"]).reset_index(drop=True)
    agg["timeframe"] = tf_label
    agg["return_pct"] = agg["close_price"].pct_change(fill_method=None)
    agg["sma_20"] = agg["close_price"].rolling(20, min_periods=10).mean()
    agg["sma_50"] = agg["close_price"].rolling(50, min_periods=20).mean()
    agg["avg_volume_20"] = agg["volume"].rolling(20, min_periods=5).mean()
    agg["volume_surge_ratio"] = np.where(
        agg["avg_volume_20"] > 0, agg["volume"] / agg["avg_volume_20"], np.nan
    )

    # Align VN-Index close at exact period_end date (no look-ahead)
    vni = df_vni.sort_values("trading_date").copy()
    agg = agg.merge(
        vni[["trading_date", "vnindex_close"]],
        left_on="period_end",
        right_on="trading_date",
        how="left",
    ).drop(columns=["trading_date"])
    agg["vnindex_close"] = agg["vnindex_close"].ffill()
    agg["vnindex_return_pct"] = agg["vnindex_close"].pct_change(fill_method=None)
    agg["excess_return_vs_vnindex"] = agg["return_pct"] - agg["vnindex_return_pct"]
    agg["rs_vs_vnindex"] = np.where(
        agg["vnindex_close"] > 0, agg["close_price"] / agg["vnindex_close"] * 100.0, np.nan
    )

    cols = [
        "bank_sk", "ticker", "timeframe", "period_start", "period_end",
        "open_price", "high_price", "low_price", "close_price",
        "volume", "turnover_vnd", "return_pct",
        "sma_20", "sma_50", "avg_volume_20", "volume_surge_ratio",
        "vnindex_close", "vnindex_return_pct", "excess_return_vs_vnindex", "rs_vs_vnindex",
    ]
    agg["bank_sk"] = agg["bank_sk"].astype(int)
    agg["volume"] = agg["volume"].fillna(0).astype("int64")
    return agg[cols]


def build_periodic_and_momentum(
    df_ohlcv: pd.DataFrame,
    df_macro: pd.DataFrame,
    df_dim_bank: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Generate Weekly/Monthly summary and 27-bank multi-horizon momentum snapshot."""
    vni = df_macro[["trading_date", "vnindex_close"]].dropna().sort_values("trading_date").copy()
    vni["trading_date"] = pd.to_datetime(vni["trading_date"]).dt.date

    px = df_ohlcv.copy()
    px["trading_date"] = pd.to_datetime(px["trading_date"]).dt.date

    periodic_parts = []
    for _, grp in px.groupby("ticker", sort=True):
        periodic_parts.append(_resample_ticker(grp, vni, "W-FRI", "W"))
        periodic_parts.append(_resample_ticker(grp, vni, "ME", "M"))

    df_periodic = pd.concat(periodic_parts, ignore_index=True)

    # Build 27-bank multi-timeframe momentum snapshot (for P4 Q4.2 & P1 Pulse)
    vni_ts = vni.set_index(pd.to_datetime(vni["trading_date"]))["vnindex_close"].sort_index()
    latest_vni_dt = vni_ts.index.max()
    vni_3m_ref = vni_ts.loc[: latest_vni_dt - pd.Timedelta(days=90)].iloc[-1]
    vni_3m_ret = (vni_ts.iloc[-1] / vni_3m_ref - 1.0) * 100.0

    mom_rows = []
    meta_map = df_dim_bank.set_index("ticker").to_dict(orient="index")
    for ticker, grp in px.groupby("ticker", sort=True):
        g = grp.sort_values("trading_date").reset_index(drop=True)
        g["dt"] = pd.to_datetime(g["trading_date"])
        last = g.iloc[-1]
        last_dt = last["dt"]
        close_now = float(last["close_price"])

        def _ret_since(target_dt: pd.Timestamp) -> float | None:
            prior = g[g["dt"] <= target_dt]
            if prior.empty:
                return None
            base = float(prior.iloc[-1]["close_price"])
            return round((close_now / base - 1.0) * 100.0, 2) if base > 0 else None

        ret_1d = round(float(last["return_daily_pct"]) * 100.0, 2) if pd.notna(last["return_daily_pct"]) else None
        ret_1w = _ret_since(last_dt - pd.Timedelta(days=7))
        ret_1m = _ret_since(last_dt - pd.Timedelta(days=30))
        ret_3m = _ret_since(last_dt - pd.Timedelta(days=90))
        ytd_start = pd.Timestamp(year=last_dt.year - 1, month=12, day=31)
        ret_ytd = _ret_since(ytd_start)
        rs_3m = round(ret_3m - vni_3m_ret, 2) if ret_3m is not None else None

        sma20 = float(last["sma_20"]) if pd.notna(last["sma_20"]) else None
        sma50 = float(last["sma_50"]) if pd.notna(last["sma_50"]) else None
        if sma20 and sma50:
            if close_now >= sma20 and close_now >= sma50:
                regime = "Trên MA20 & MA50"
            elif close_now < sma20 and close_now < sma50:
                regime = "Dưới MA20 & MA50"
            else:
                regime = "Giằng co MA20/MA50"
        else:
            regime = "Thiếu dữ liệu MA"

        info = meta_map.get(ticker, {})
        mom_rows.append(
            {
                "bank_sk": int(last["bank_sk"]),
                "ticker": ticker,
                "short_name": info.get("short_name", ticker),
                "tier_group": info.get("tier_group", ""),
                "trading_date": last["trading_date"],
                "close_price": close_now,
                "ret_1d_pct": ret_1d,
                "ret_1w_pct": ret_1w,
                "ret_1m_pct": ret_1m,
                "ret_3m_pct": ret_3m,
                "ret_ytd_pct": ret_ytd,
                "rs_3m_vs_vnindex_pct": rs_3m,
                "volume_surge_ratio": round(float(last["volume_surge_ratio"]), 2) if pd.notna(last["volume_surge_ratio"]) else None,
                "sma_20": round(sma20, 2) if sma20 is not None else None,
                "sma_50": round(sma50, 2) if sma50 is not None else None,
                "ma_regime": regime,
            }
        )

    df_momentum = pd.DataFrame(mom_rows).sort_values("ticker").reset_index(drop=True)
    logger.info("Built periodic_market_summary (%d rows) and momentum (%d rows)", len(df_periodic), len(df_momentum))
    return df_periodic, df_momentum


def sync_periodic_market_to_postgres(conn, df_periodic: pd.DataFrame) -> None:
    """Create/refresh mart_technical.fact_periodic_market_summary in PostgreSQL."""
    cur = conn.cursor()
    cur.execute(
        """
        CREATE SCHEMA IF NOT EXISTS mart_technical;
        CREATE TABLE IF NOT EXISTS mart_technical.fact_periodic_market_summary (
            bank_sk INTEGER NOT NULL,
            ticker VARCHAR(10) NOT NULL,
            timeframe VARCHAR(2) NOT NULL,
            period_start DATE NOT NULL,
            period_end DATE NOT NULL,
            open_price DOUBLE PRECISION,
            high_price DOUBLE PRECISION,
            low_price DOUBLE PRECISION,
            close_price DOUBLE PRECISION,
            volume BIGINT,
            turnover_vnd DOUBLE PRECISION,
            return_pct DOUBLE PRECISION,
            sma_20 DOUBLE PRECISION,
            sma_50 DOUBLE PRECISION,
            avg_volume_20 DOUBLE PRECISION,
            volume_surge_ratio DOUBLE PRECISION,
            vnindex_close DOUBLE PRECISION,
            vnindex_return_pct DOUBLE PRECISION,
            excess_return_vs_vnindex DOUBLE PRECISION,
            rs_vs_vnindex DOUBLE PRECISION,
            PRIMARY KEY (bank_sk, timeframe, period_end)
        );
        TRUNCATE TABLE mart_technical.fact_periodic_market_summary;
        """
    )
    cols = list(df_periodic.columns)
    rows = []
    for rec in df_periodic.itertuples(index=False, name=None):
        rows.append(tuple(None if pd.isna(v) else v for v in rec))
    execute_values(
        cur,
        f"INSERT INTO mart_technical.fact_periodic_market_summary ({', '.join(cols)}) VALUES %s",
        rows,
        page_size=2000,
    )
    conn.commit()
    logger.info("Synced %d rows into mart_technical.fact_periodic_market_summary", len(rows))
