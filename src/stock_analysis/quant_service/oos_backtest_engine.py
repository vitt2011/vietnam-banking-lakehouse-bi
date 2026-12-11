"""Strict Anti-Look-Ahead 35Q Out-of-Sample Portfolio Backtest for P2 Quant Rules."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
from scipy import stats

from stock_analysis.common.paths import DATA_SNAPSHOT_DIR, QUANT_CACHE_DIR, setup_logger

logger = setup_logger("oos_backtest_engine", "pipeline.log")

TX_COST_PER_SIDE = 0.0015  # 15 bps per side
REPORT_LAG_DAYS = 45       # Strict financial statement publication delay


def _safe_float(val: Any, default: float = 0.0) -> float:
    if val is None or pd.isna(val):
        return default
    return float(val)


def _quarter_end_date(year: int, quarter: int) -> pd.Timestamp:
    month = quarter * 3
    return pd.Timestamp(year=year, month=month, day=1) + pd.offsets.MonthEnd(0)


def _score_p2_quant_rules(qdf: pd.DataFrame) -> pd.DataFrame:
    """Evaluate 6 strictly historical quantitative rules (NO 2026 PDF look-ahead)."""
    g = qdf.copy()
    r1 = g["ols_residual_pct"].fillna(999.0) <= -5.0
    r2 = g["pb_ratio"].fillna(999.0) <= 1.60
    r3 = g["roe"].fillna(-999.0) >= 0.15
    r4 = (g["net_interest_margin"].fillna(-999.0) >= 0.03) | (g["casa_ratio"].fillna(-999.0) >= 0.20)
    r5 = g["npl_ratio"].fillna(999.0) <= 0.022
    r6 = (g["loan_loss_reserve_to_npls"].fillna(-999.0) >= 0.80) & (g["ldr_simple"].fillna(999.0) <= 0.95)
    g["quant_pass_count"] = r1.astype(int) + r2.astype(int) + r3.astype(int) + r4.astype(int) + r5.astype(int) + r6.astype(int)
    return g


def _simulate_rebalanced_strategy(
    daily_ret_piv: pd.DataFrame,
    rebalance_schedule: List[Tuple[pd.Timestamp, List[str]]],
    tx_cost: float = TX_COST_PER_SIDE,
) -> Tuple[pd.Series, List[float], float]:
    """Simulate daily NAV (start=100) with turnover transaction fees charged at rebalance dates."""
    if len(rebalance_schedule) < 2:
        return pd.Series(dtype=float), [], 0.0

    all_dates = daily_ret_piv.index
    nav = 100.0
    nav_points: Dict[pd.Timestamp, float] = {}
    period_returns: List[float] = []
    turnovers: List[float] = []
    prev_weights: Dict[str, float] = {}

    for idx in range(len(rebalance_schedule) - 1):
        start_dt, raw_tickers = rebalance_schedule[idx]
        end_dt, _ = rebalance_schedule[idx + 1]
        tickers = [t for t in raw_tickers if t in daily_ret_piv.columns]
        if not tickers:
            tickers = [c for c in daily_ret_piv.columns if pd.notna(daily_ret_piv.loc[start_dt, c])]
        if not tickers:
            continue

        new_weights = {t: 1.0 / len(tickers) for t in tickers}
        all_keys = set(prev_weights) | set(new_weights)
        one_way_turnover = 0.5 * sum(abs(new_weights.get(k, 0.0) - prev_weights.get(k, 0.0)) for k in all_keys)
        if not prev_weights:
            one_way_turnover = 1.0
        turnovers.append(one_way_turnover)
        # Apply buy + sell cost proportional to turnover (2 * one_way_turnover * tx_cost)
        fee_drag = (2.0 * one_way_turnover) * tx_cost if prev_weights else tx_cost
        nav *= (1.0 - fee_drag)
        prev_weights = new_weights

        mask = (all_dates > start_dt) & (all_dates <= end_dt)
        sub_ret = daily_ret_piv.loc[mask, tickers].fillna(0.0)
        if not nav_points:
            nav_points[start_dt] = nav
        start_nav = nav
        for dt_i, row in sub_ret.iterrows():
            day_r = float(row.mean())
            nav *= (1.0 + day_r)
            nav_points[dt_i] = nav
        period_returns.append(nav / start_nav - 1.0)

    s_nav = pd.Series(nav_points).sort_index()
    avg_turn = float(np.mean(turnovers) * 100.0) if turnovers else 0.0
    return s_nav, period_returns, round(avg_turn, 2)


def _compute_perf_metrics(nav: pd.Series, period_rets: List[float], bench_period_rets: List[float]) -> Dict[str, Any]:
    if len(nav) < 20:
        return {}
    daily_r = nav.pct_change().dropna()
    years = max((nav.index[-1] - nav.index[0]).days / 365.25, 0.25)
    cagr = (float(nav.iloc[-1] / nav.iloc[0]) ** (1.0 / years) - 1.0) * 100.0
    ann_vol = float(daily_r.std() * np.sqrt(252) * 100.0)
    sharpe = (float(daily_r.mean()) * 252 - 0.04) / (float(daily_r.std()) * np.sqrt(252) + 1e-9)
    roll_max = nav.cummax()
    max_dd = float(((nav / roll_max) - 1.0).min() * 100.0)

    n_cmp = min(len(period_rets), len(bench_period_rets))
    if n_cmp >= 2:
        diff = np.array(period_rets[:n_cmp]) - np.array(bench_period_rets[:n_cmp])
        win_rate = float(np.mean(diff > 0) * 100.0)
        if np.std(diff) < 1e-12:
            t_st, p_val = 0.0, 1.0
        else:
            t_st, p_val = stats.ttest_1samp(diff, 0.0)
            if np.isnan(t_st) or np.isnan(p_val):
                t_st, p_val = 0.0, 1.0
    else:
        win_rate, t_st, p_val = 0.0, 0.0, 1.0

    return {
        "final_nav": round(float(nav.iloc[-1]), 2),
        "cagr_pct": round(cagr, 2),
        "ann_vol_pct": round(ann_vol, 2),
        "sharpe_ratio": round(float(sharpe), 3),
        "max_drawdown_pct": round(max_dd, 2),
        "win_rate_vs_benchmark_pct": round(win_rate, 1),
        "excess_t_stat": round(float(t_st), 3),
        "excess_p_value": round(float(p_val), 4),
    }


def run_oos_backtest(save_json: bool = True) -> Dict[str, Any]:
    """Run strict 45-day-lagged OOS quarterly screener backtest (2019Q1-2026Q3)."""
    ohlcv = pd.read_parquet(DATA_SNAPSHOT_DIR / "ohlcv_daily.parquet")
    ratios = pd.read_parquet(DATA_SNAPSHOT_DIR / "ratios_quarterly.parquet")
    macro = pd.read_parquet(DATA_SNAPSHOT_DIR / "macro_daily.parquet")
    pdf_path = DATA_SNAPSHOT_DIR / "pdf_financial_notes.parquet"
    df_pdf = pd.read_parquet(pdf_path) if pdf_path.exists() else pd.DataFrame()

    ohlcv["trading_date"] = pd.to_datetime(ohlcv["trading_date"])
    macro["trading_date"] = pd.to_datetime(macro["trading_date"])
    daily_ret_piv = ohlcv.pivot(index="trading_date", columns="ticker", values="return_daily_pct").sort_index()
    trading_dates = daily_ret_piv.index

    # Prepare VNFIN benchmark series
    vnfin_s = macro.dropna(subset=["vnfin_close"]).set_index("trading_date")["vnfin_close"].sort_index().reindex(trading_dates).ffill()
    vnfin_ret = vnfin_s.pct_change()

    # Build strict lagged quarterly rebalance dates (2019Q1 -> latest feasible)
    quarters = (
        ratios[ratios["fiscal_year"] >= 2019][["fiscal_year", "fiscal_quarter"]]
        .drop_duplicates()
        .sort_values(["fiscal_year", "fiscal_quarter"])
        .itertuples(index=False, name=None)
    )

    sched_p2_1q: List[Tuple[pd.Timestamp, List[str]]] = []
    sched_naive_1q: List[Tuple[pd.Timestamp, List[str]]] = []
    sched_sector_1q: List[Tuple[pd.Timestamp, List[str]]] = []
    sched_p2_2q: List[Tuple[pd.Timestamp, List[str]]] = []

    for q_idx, (yr, qtr) in enumerate(quarters):
        avail_date = _quarter_end_date(int(yr), int(qtr)) + pd.Timedelta(days=REPORT_LAG_DAYS)
        valid_days = trading_dates[trading_dates >= avail_date]
        if len(valid_days) == 0:
            continue
        reb_dt = valid_days[0]

        sub = ratios[(ratios["fiscal_year"] == yr) & (ratios["fiscal_quarter"] == qtr)].copy()
        sub = sub[sub["pb_ratio"].between(0.2, 6.0) & sub["roe"].between(-0.5, 0.5)].copy()
        # Only stocks actively trading on reb_dt
        live_tickers = [t for t in sub["ticker"].tolist() if t in daily_ret_piv.columns and pd.notna(daily_ret_piv.loc[reb_dt, t])]
        sub = sub[sub["ticker"].isin(live_tickers)].copy()
        if len(sub) < 8:
            continue

        scored = _score_p2_quant_rules(sub)
        p2_top5 = scored.sort_values(["quant_pass_count", "ols_residual_pct"], ascending=[False, True]).head(5)["ticker"].tolist()
        naive_top5 = scored.sort_values("pb_ratio", ascending=True).head(5)["ticker"].tolist()
        all_live = scored["ticker"].tolist()

        sched_p2_1q.append((reb_dt, p2_top5))
        sched_naive_1q.append((reb_dt, naive_top5))
        sched_sector_1q.append((reb_dt, all_live))
        if q_idx % 2 == 0:
            sched_p2_2q.append((reb_dt, p2_top5))

    # Append final terminal date so last holding window runs until end of available data
    end_dt = trading_dates[-1]
    if sched_p2_1q and sched_p2_1q[-1][0] < end_dt:
        sched_p2_1q.append((end_dt, sched_p2_1q[-1][1]))
        sched_naive_1q.append((end_dt, sched_naive_1q[-1][1]))
        sched_sector_1q.append((end_dt, sched_sector_1q[-1][1]))
        if sched_p2_2q[-1][0] < end_dt:
            sched_p2_2q.append((end_dt, sched_p2_2q[-1][1]))

    nav_p2_1q, rets_p2_1q, turn_p2_1q = _simulate_rebalanced_strategy(daily_ret_piv, sched_p2_1q)
    nav_naive, rets_naive, turn_naive = _simulate_rebalanced_strategy(daily_ret_piv, sched_naive_1q)
    nav_sector, rets_sector, turn_sector = _simulate_rebalanced_strategy(daily_ret_piv, sched_sector_1q, tx_cost=0.0)
    nav_p2_2q, rets_p2_2q, turn_p2_2q = _simulate_rebalanced_strategy(daily_ret_piv, sched_p2_2q)

    # Benchmark VNFIN on exact same date span
    common_dates = nav_p2_1q.index
    vnfin_aligned = vnfin_s.reindex(common_dates).ffill()
    nav_vnfin = (vnfin_aligned / vnfin_aligned.iloc[0]) * 100.0
    vnfin_q_rets = [float(vnfin_aligned.loc[sched_p2_1q[i + 1][0]] / vnfin_aligned.loc[sched_p2_1q[i][0]] - 1.0) for i in range(len(sched_p2_1q) - 1)]

    # Downsample equity curves weekly for crisp JSON rendering in P5
    weekly_idx = nav_p2_1q.resample("W-FRI").last().dropna().index
    eq_df = pd.DataFrame(
        {
            "p2_rule_pass_1q": nav_p2_1q,
            "p2_rule_pass_2q": nav_p2_2q.reindex(nav_p2_1q.index).ffill(),
            "naive_low_pb_1q": nav_naive.reindex(nav_p2_1q.index).ffill(),
            "sector_ew": nav_sector.reindex(nav_p2_1q.index).ffill(),
            "vnfin": nav_vnfin.reindex(nav_p2_1q.index).ffill(),
        }
    ).reindex(weekly_idx).ffill().dropna()

    dd_df = (eq_df / eq_df.cummax() - 1.0) * 100.0

    # Current-period 2026Q3 PDF Due-Diligence Overlay summary (strictly isolated from backtest)
    q3_2026 = _score_p2_quant_rules(ratios[(ratios["fiscal_year"] == 2026) & (ratios["fiscal_quarter"] == 3)].copy())
    quant_candidates = q3_2026[q3_2026["quant_pass_count"] >= 4]["ticker"].tolist()
    pdf_flagged = []
    if not df_pdf.empty and quant_candidates:
        sub_pdf = df_pdf[df_pdf["ticker"].isin(quant_candidates)]
        for _, r in sub_pdf.iterrows():
            risk_sum = _safe_float(r.get("effective_corp_bond_to_loans_pct"), 0.0) + _safe_float(r.get("effective_re_lending_ratio_pct"), 0.0)
            g2 = _safe_float(r.get("effective_group_2_ratio_pct"), 0.0)
            acc = _safe_float(r.get("effective_accrued_interest_to_assets_pct"), 0.0)
            if risk_sum > 30.0 or g2 > 2.5 or acc > 1.8 or r.get("dq_status") == "QUARANTINED":
                pdf_flagged.append(r["ticker"])

    m_vnfin = _compute_perf_metrics(nav_vnfin, vnfin_q_rets, vnfin_q_rets)

    m_p2_1q = _compute_perf_metrics(nav_p2_1q, rets_p2_1q, rets_sector)
    m_p2_1q["avg_turnover_pct"] = turn_p2_1q
    m_p2_1q_vs_vnfin = _compute_perf_metrics(nav_p2_1q, rets_p2_1q, vnfin_q_rets)
    m_p2_1q["win_rate_vs_vnfin_pct"] = m_p2_1q_vs_vnfin["win_rate_vs_benchmark_pct"]
    m_p2_1q["excess_cagr_vs_vnfin_pct"] = round(m_p2_1q["cagr_pct"] - m_vnfin["cagr_pct"], 2)

    sector_2q_rets = [
        float(nav_sector.loc[sched_p2_2q[i + 1][0]] / nav_sector.loc[sched_p2_2q[i][0]] - 1.0)
        for i in range(len(sched_p2_2q) - 1)
    ]
    vnfin_2q_rets = [
        float(vnfin_aligned.loc[sched_p2_2q[i + 1][0]] / vnfin_aligned.loc[sched_p2_2q[i][0]] - 1.0)
        for i in range(len(sched_p2_2q) - 1)
    ]
    m_p2_2q = _compute_perf_metrics(nav_p2_2q, rets_p2_2q, sector_2q_rets)
    m_p2_2q["avg_turnover_pct"] = turn_p2_2q
    m_p2_2q_vs_vnfin = _compute_perf_metrics(nav_p2_2q, rets_p2_2q, vnfin_2q_rets)
    m_p2_2q["win_rate_vs_vnfin_pct"] = m_p2_2q_vs_vnfin["win_rate_vs_benchmark_pct"]
    m_p2_2q["excess_cagr_vs_vnfin_pct"] = round(m_p2_2q["cagr_pct"] - m_vnfin["cagr_pct"], 2)

    m_naive = _compute_perf_metrics(nav_naive, rets_naive, rets_sector)
    m_naive["avg_turnover_pct"] = turn_naive

    m_sector = _compute_perf_metrics(nav_sector, rets_sector, vnfin_q_rets)

    payload = {
        "metadata": {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "start_date": common_dates[0].strftime("%Y-%m-%d"),
            "end_date": common_dates[-1].strftime("%Y-%m-%d"),
            "n_rebalance_quarters": len(sched_p2_1q) - 1,
            "anti_lookahead_lag_days": REPORT_LAG_DAYS,
            "tx_cost_bps_per_side": int(TX_COST_PER_SIDE * 10000),
            "pdf_excluded_from_backtest": True,
            "anti_lookahead_note": "35Q OOS backtest runs strictly on 6 historical quantitative rules with +45d reporting lag and 15 bps/side fee. Real PDF 2026 notes are overlaid strictly on 2026Q3.",
        },
        "metrics_summary": {
            "p2_rule_pass_1q": m_p2_1q,
            "p2_rule_pass_2q": m_p2_2q,
            "naive_low_pb_1q": m_naive,
            "sector_equal_weight": m_sector,
            "vnfin_benchmark": m_vnfin,
        },
        "equity_curves": {
            "dates": [d.strftime("%Y-%m-%d") for d in eq_df.index],
            **{col: [round(float(v), 2) for v in eq_df[col].values] for col in eq_df.columns},
        },
        "drawdown_curves": {
            "dates": [d.strftime("%Y-%m-%d") for d in dd_df.index],
            **{col: [round(float(v), 2) for v in dd_df[col].values] for col in dd_df.columns},
        },
        "pdf_2026_overlay_summary": {
            "period": "2026Q3",
            "quant_candidates_pass_ge4": quant_candidates,
            "flagged_by_2026_pdf_layer": pdf_flagged,
            "cleared_by_2026_pdf_layer": [t for t in quant_candidates if t not in pdf_flagged],
        },
    }

    if save_json:
        QUANT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        out_path = QUANT_CACHE_DIR / "oos_portfolio_backtest.json"
        out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
        logger.info(
            "Wrote %s (%d rebalance Qs | P2-1Q CAGR=%.2f%% vs VNFIN %.2f%%)",
            out_path, len(sched_p2_1q) - 1, m_p2_1q["cagr_pct"], m_vnfin["cagr_pct"],
        )
    return payload
