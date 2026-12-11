"""Build 27-bank Comovement, [-10, +20] Event Study with SE bands, Valuation OLS, and 16+ Hypothesis FDR Funnel."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Dict, List

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from stock_analysis.common.paths import DATA_SNAPSHOT_DIR, QUANT_CACHE_DIR, setup_logger
from stock_analysis.quant_service.macro_lag_engine import _fdr_bh, run_macro_lag_study
from stock_analysis.quant_service.oos_backtest_engine import run_oos_backtest

logger = setup_logger("quant_funnel_builder", "pipeline.log")


def refresh_comovement_27_banks() -> Dict[str, Any]:
    """Compute 27-bank daily return correlation matrix sorted by tier_group."""
    ohlcv = pd.read_parquet(DATA_SNAPSHOT_DIR / "ohlcv_daily.parquet")
    dim = pd.read_parquet(DATA_SNAPSHOT_DIR / "dim_bank.parquet")
    ohlcv["trading_date"] = pd.to_datetime(ohlcv["trading_date"])
    max_dt = ohlcv["trading_date"].max()
    sub = ohlcv[ohlcv["trading_date"] >= (max_dt - pd.Timedelta(days=365))].copy()
    piv = sub.pivot(index="trading_date", columns="ticker", values="return_daily_pct").dropna(how="all")

    tier_order = {"Quốc doanh": 0, "STATE_BIG4": 0, "TMCP Lớn": 1, "TIER1_PRIVATE": 1, "TMCP Khác": 2, "TIER2_MIDCAP": 2, "TIER3_SMALL": 3}
    dim_sorted = dim.assign(_ord=dim["tier_group"].map(tier_order).fillna(9)).sort_values(["_ord", "ticker"])
    ordered_tickers = [t for t in dim_sorted["ticker"].tolist() if t in piv.columns]
    corr_mat = piv[ordered_tickers].corr().round(4)

    pairs = []
    within_tier_corrs = []
    cross_tier_corrs = []
    tier_map = dict(zip(dim["ticker"], dim["tier_group"]))
    for i in range(len(ordered_tickers)):
        for j in range(i + 1, len(ordered_tickers)):
            t1, t2 = ordered_tickers[i], ordered_tickers[j]
            c = float(corr_mat.loc[t1, t2])
            if np.isnan(c):
                continue
            pairs.append({"pair": f"{t1}-{t2}", "corr": c})
            if tier_map.get(t1) == tier_map.get(t2):
                within_tier_corrs.append(c)
            else:
                cross_tier_corrs.append(c)

    pairs.sort(key=lambda x: abs(x["corr"]), reverse=True)
    if within_tier_corrs and cross_tier_corrs:
        t_tier, p_tier = stats.ttest_ind(within_tier_corrs, cross_tier_corrs, equal_var=False)
    else:
        t_tier, p_tier = 0.0, 1.0

    payload = {
        "metadata": {
            "lookback_days": 250,
            "banks_count": len(ordered_tickers),
            "ordered_tickers": ordered_tickers,
            "avg_sector_corr": round(float(np.mean([p["corr"] for p in pairs])), 4) if pairs else 0.0,
            "within_tier_mean_corr": round(float(np.mean(within_tier_corrs)), 4) if within_tier_corrs else 0.0,
            "cross_tier_mean_corr": round(float(np.mean(cross_tier_corrs)), 4) if cross_tier_corrs else 0.0,
            "tier_cluster_t_stat": round(float(t_tier), 3),
            "tier_cluster_p_value": round(float(p_tier), 4),
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "methodology_disclaimer": "Lag 0 contemporaneous return correlation across all 27 banks.",
        },
        "matrix": corr_mat.where(corr_mat.notna(), 0.0).to_dict(),
        "top_correlated_pairs": pairs[:10],
    }
    out_path = QUANT_CACHE_DIR / "comovement_latest.json"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    return payload


def refresh_event_study_extended() -> Dict[str, Any]:
    """Compute Market-Model CAR [-10D, +20D] with mean & SE curves for ±1.96 SE confidence bands."""
    ohlcv = pd.read_parquet(DATA_SNAPSHOT_DIR / "ohlcv_daily.parquet")
    macro = pd.read_parquet(DATA_SNAPSHOT_DIR / "macro_daily.parquet")[["trading_date", "vnindex_close"]].sort_values("trading_date")
    ev = pd.read_parquet(DATA_SNAPSHOT_DIR / "corporate_events.parquet")

    ev["exright_date"] = pd.to_datetime(ev["exright_date"]).dt.date
    ev = ev.dropna(subset=["exright_date"]).copy()
    ev["ev_cat"] = np.where(ev["value_per_share"].fillna(0) > 0, "CASH", np.where(ev["exercise_ratio"].fillna(0) > 0, "STOCK", "OTHER"))
    ev = ev[ev["ev_cat"].isin(["CASH", "STOCK"])].copy()

    ohlcv["trading_date"] = pd.to_datetime(ohlcv["trading_date"]).dt.date
    macro["trading_date"] = pd.to_datetime(macro["trading_date"]).dt.date
    macro["mkt_ret"] = macro["vnindex_close"].pct_change()

    px = ohlcv[["ticker", "trading_date", "return_daily_pct"]].merge(macro[["trading_date", "mkt_ret"]], on="trading_date", how="inner").dropna()
    by_tk = {tk: grp.sort_values("trading_date").reset_index(drop=True) for tk, grp in px.groupby("ticker")}

    rel_days = list(range(-10, 21))
    windows_def = [(-5, -1), (0, 5), (-5, 5), (-10, 20)]
    car_curves: Dict[str, Any] = {"rel_days": rel_days}
    temp_rows = []
    pvals_raw = []

    for cat in ["CASH", "STOCK"]:
        sub_ev = ev[ev["ev_cat"] == cat]
        daily_cum_mat = []
        win_cars = {w: [] for w in windows_def}
        for _, row_ev in sub_ev.iterrows():
            s_tk = by_tk.get(row_ev["ticker"])
            if s_tk is None or s_tk.empty:
                continue
            hits = s_tk.index[s_tk["trading_date"] >= row_ev["exright_date"]]
            if len(hits) == 0:
                continue
            t0 = int(hits[0])
            if t0 < 130 or t0 + 21 >= len(s_tk):
                continue
            est = s_tk.iloc[t0 - 130 : t0 - 10]
            if len(est) < 60:
                continue
            cov_m = np.cov(est["return_daily_pct"], est["mkt_ret"])
            beta = cov_m[0, 1] / cov_m[1, 1] if cov_m[1, 1] > 0 else 1.0
            alpha = est["return_daily_pct"].mean() - beta * est["mkt_ret"].mean()
            sl = s_tk.iloc[t0 - 10 : t0 + 21].copy()
            sl["ar"] = sl["return_daily_pct"] - (alpha + beta * sl["mkt_ret"])
            sl["rel_t"] = rel_days
            for w in windows_def:
                w_sub = sl[(sl["rel_t"] >= w[0]) & (sl["rel_t"] <= w[1])]
                win_cars[w].append(float(w_sub["ar"].sum()))
            if len(sl) == len(rel_days):
                daily_cum_mat.append(sl["ar"].cumsum().values * 100.0)

        if daily_cum_mat:
            mat = np.vstack(daily_cum_mat)
            mean_c = np.mean(mat, axis=0)
            se_c = np.std(mat, axis=0, ddof=1) / np.sqrt(mat.shape[0])
            car_curves[cat] = [round(float(x), 3) for x in mean_c]
            car_curves[f"{cat}_se"] = [round(float(x), 3) for x in se_c]
        else:
            car_curves[cat] = [0.0] * len(rel_days)
            car_curves[f"{cat}_se"] = [0.0] * len(rel_days)

        for w in windows_def:
            arr = np.array(win_cars[w])
            n_ev = len(arr)
            mean_pct = float(np.mean(arr) * 100.0) if n_ev else 0.0
            t_st, p_raw = stats.ttest_1samp(arr, 0.0) if n_ev > 2 else (0.0, 1.0)
            pvals_raw.append(float(p_raw))
            temp_rows.append(
                {
                    "event_type": "Cổ tức Tiền mặt" if cat == "CASH" else "Cổ tức Cổ phiếu",
                    "event_code": cat,
                    "window": f"[{w[0]:+d}, {w[1]:+d}]",
                    "n_events": int(n_ev),
                    "mean_car_pct": round(mean_pct, 4),
                    "t_stat": round(float(t_st), 3),
                    "p_value_raw": round(float(p_raw), 4),
                }
            )

    adj_q = _fdr_bh(pvals_raw)
    for row, q in zip(temp_rows, adj_q):
        row["p_value_fdr_bh"] = q
        row["significant_fdr_10pct"] = bool(q < 0.10)
        row["significant_fdr_5pct"] = bool(q < 0.05)

    payload = {
        "metadata": {
            "total_events_analyzed": int(sum(r["n_events"] for r in temp_rows if r["window"] == "[-5, +5]")),
            "methodology": "Market Model OLS ([-130, -10]) + Benjamini-Hochberg FDR across [-10D, +20D]",
            "generated_at": datetime.now(timezone.utc).isoformat(),
        },
        "windows_summary": temp_rows,
        "car_curves": car_curves,
    }
    out_path = QUANT_CACHE_DIR / "event_study_latest.json"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    return payload


def build_quant_funnel_summary(
    macro_data: Dict[str, Any],
    backtest_data: Dict[str, Any],
    event_data: Dict[str, Any],
    comovement_data: Dict[str, Any],
) -> Dict[str, Any]:
    """Assemble 16+ testable hypotheses across all 3 models with global FDR-BH verdict (PASSED vs REJECTED)."""
    hypotheses: List[Dict[str, Any]] = []

    # 1. Macro Lead-Lag hypotheses (9 concrete lagged tests across daily & weekly)
    all_tests = {(r["variable"], r["lag"]): r for r in macro_data.get("all_tests", [])}
    macro_picks = [
        ("H01", "usdvnd_rate", "2W", "Tỷ giá USD/VND biến động đi trước lợi suất nhóm NH 2 tuần"),
        ("H02", "usdvnd_rate", "5D", "Biến động USD/VND tích lũy 5 phiên tác động ngắn hạn giá NH"),
        ("H03", "sbv_refinancing_rate", "4W", "Thay đổi lãi suất điều hành SBV phản ánh vào giá NH sau 4 tuần"),
        ("H04", "vnreal_close", "1W", "Sóng ngành BĐS (VNREAL) dẫn dắt nhóm NH ở độ trễ 1 tuần"),
        ("H05", "vnreal_close", "4W", "Sóng BĐS (VNREAL) lan tỏa sang cổ phiếu NH sau 4 tuần"),
        ("H06", "dxy_close", "2W", "Chỉ số đồng USD quốc tế (DXY) dẫn dắt lợi suất NH VN sau 2 tuần"),
        ("H06b", "dxy_close", "1D", "Biến động ngắn hạn Chỉ số USD quốc tế (DXY) đi trước lợi suất NH VN 1 phiên"),
        ("H07", "us10y_yield", "2W", "Lợi suất Trái phiếu Mỹ 10Y tác động trễ 2 tuần lên NH VN"),
        ("H08", "brent_close", "1W", "Giá dầu Brent biến động ngắn hạn dẫn dắt cổ phiếu NH VN"),
        ("H09", "gold_close", "2W", "Giá vàng quốc tế đi trước lợi suất cổ phiếu NH VN"),
    ]
    for hid, var, lag, desc in macro_picks:
        rec = all_tests.get((var, lag))
        if rec:
            hypotheses.append(
                {
                    "hypothesis_id": hid,
                    "target_model": "macro_lag",
                    "model_label": "Vĩ mô Trễ (Q5.1)",
                    "statement": desc,
                    "metric_label": f"HAC t ({lag}) = {rec['t_stat']:+.2f} | beta = {rec['beta']:+.3f}%",
                    "p_value_raw": float(rec["p_value_raw"]),
                    "economic_valid": abs(float(rec["beta"])) >= 0.05,
                    "detail_key": f"{var}:{lag}",
                }
            )

    # 2. OOS Backtest & Valuation hypotheses (4 hypotheses)
    ms = backtest_data["metrics_summary"]
    m1 = ms["p2_rule_pass_1q"]
    m2 = ms["p2_rule_pass_2q"]
    mn = ms["naive_low_pb_1q"]
    hypotheses.append(
        {
            "hypothesis_id": "H10",
            "target_model": "oos_backtest",
            "model_label": "Backtest 35Q (Q5.2)",
            "statement": "Chiến lược Rule-Pass Top 5 (tái cân bằng 1Q, phí 15bps) thắng Trung bình Ngành ngoài mẫu",
            "metric_label": f"CAGR {m1['cagr_pct']}% vs {ms['sector_equal_weight']['cagr_pct']}% | t={m1['excess_t_stat']:+.2f}",
            "p_value_raw": float(m1["excess_p_value"]),
            "economic_valid": m1["cagr_pct"] > ms["sector_equal_weight"]["cagr_pct"],
            "detail_key": "p2_1q_vs_sector",
        }
    )
    hypotheses.append(
        {
            "hypothesis_id": "H11",
            "target_model": "oos_backtest",
            "model_label": "Backtest 35Q (Q5.2)",
            "statement": "Chiến lược Rule-Pass Top 5 (giữ 2Q) duy trì hiệu suất vượt trội sau phí giao dịch",
            "metric_label": f"CAGR {m2['cagr_pct']}% | Sharpe {m2['sharpe_ratio']} | t={m2['excess_t_stat']:+.2f}",
            "p_value_raw": float(m2["excess_p_value"]),
            "economic_valid": m2["cagr_pct"] > ms["sector_equal_weight"]["cagr_pct"],
            "detail_key": "p2_2q_vs_sector",
        }
    )
    hypotheses.append(
        {
            "hypothesis_id": "H12",
            "target_model": "oos_backtest",
            "model_label": "Backtest 35Q (Q5.2)",
            "statement": "Chiến lược ngây thơ 'Chỉ mua P/B thấp nhất (bỏ lọc ROE/NPL)' thắng được trung bình ngành",
            "metric_label": f"CAGR {mn['cagr_pct']}% vs Ngành {ms['sector_equal_weight']['cagr_pct']}% | t={mn['excess_t_stat']:+.2f}",
            "p_value_raw": float(mn["excess_p_value"]),
            "economic_valid": mn["cagr_pct"] > ms["sector_equal_weight"]["cagr_pct"] + 2.0,
            "detail_key": "naive_low_pb",
        }
    )

    val_path = QUANT_CACHE_DIR / "valuation_residual_latest.json"
    if val_path.exists():
        val = json.loads(val_path.read_text(encoding="utf-8"))
        roe_coef = next((c for c in val.get("coefficients", []) if c["feature"] == "roe"), None)
        if roe_coef:
            hypotheses.append(
                {
                    "hypothesis_id": "H13",
                    "target_model": "oos_backtest",
                    "model_label": "Định giá OLS (Q5.2)",
                    "statement": "Hiệu quả sinh lời ROE giải thích có ý nghĩa định giá P/B trên 27 NH (Cross-section Clustered SE)",
                    "metric_label": f"R²={val['metadata']['r_squared']:.3f} | coef(ROE)={roe_coef['coef']:+.2f}",
                    "p_value_raw": float(roe_coef["p_value"]),
                    "economic_valid": roe_coef["coef"] > 0,
                    "detail_key": "ols_roe",
                }
            )

    # 3. Event Study & Co-movement hypotheses (5 hypotheses)
    ev_map = {(r["event_code"], r["window"]): r for r in event_data["windows_summary"]}
    ev_picks = [
        ("H14", "CASH", "[-5, +5]", "Cổ tức Tiền mặt tạo lợi suất bất thường dương quanh GDKHQ [-5D, +5D]"),
        ("H15", "STOCK", "[-5, +5]", "Cổ tức Cổ phiếu tạo lợi suất bất thường dương quanh GDKHQ [-5D, +5D]"),
        ("H16", "CASH", "[-10, +20]", "Nắm giữ quanh chốt quyền Cổ tức Tiền mặt [-10D, +20D] sinh lời vượt VN-Index"),
        ("H17", "STOCK", "[-10, +20]", "Nắm giữ quanh chốt quyền Cổ tức Cổ phiếu [-10D, +20D] sinh lời vượt VN-Index"),
    ]
    for hid, code, win, desc in ev_picks:
        r = ev_map.get((code, win))
        if r:
            hypotheses.append(
                {
                    "hypothesis_id": hid,
                    "target_model": "event_comovement",
                    "model_label": "Sự kiện & Đồng vận (Q5.3)",
                    "statement": desc,
                    "metric_label": f"CAAR={r['mean_car_pct']:+.2f}% (n={r['n_events']}) | t={r['t_stat']:+.2f}",
                    "p_value_raw": float(r["p_value_raw"]),
                    "economic_valid": abs(float(r["mean_car_pct"])) >= 0.5,
                    "detail_key": f"{code}:{win}",
                }
            )

    cmeta = comovement_data["metadata"]
    hypotheses.append(
        {
            "hypothesis_id": "H18",
            "target_model": "event_comovement",
            "model_label": "Sự kiện & Đồng vận (Q5.3)",
            "statement": "Cổ phiếu ngân hàng cùng phân khúc (Tier Group) có độ đồng pha cao hơn khác phân khúc",
            "metric_label": f"Trong nhóm {cmeta['within_tier_mean_corr']:.3f} vs Khác nhóm {cmeta['cross_tier_mean_corr']:.3f}",
            "p_value_raw": float(cmeta["tier_cluster_p_value"]),
            "economic_valid": cmeta["within_tier_mean_corr"] > cmeta["cross_tier_mean_corr"],
            "detail_key": "tier_comovement",
        }
    )

    # Apply global Benjamini-Hochberg FDR across all hypotheses
    q_all = _fdr_bh([h["p_value_raw"] for h in hypotheses])
    for h, q in zip(hypotheses, q_all):
        h["fdr_q_value"] = q
        passed = (q < 0.10) and bool(h["economic_valid"])
        h["verdict"] = "PASSED" if passed else "REJECTED"
        if passed:
            h["practical_takeaway"] = "Đạt kiểm định thống kê FDR < 10% và có ý nghĩa thực tế; được phép dùng làm căn cứ hỗ trợ phân tích."
        elif q < 0.10 and not h["economic_valid"]:
            h["practical_takeaway"] = "Có ý nghĩa thống kê nhưng biên độ lợi ích quá nhỏ/âm so với phí giao dịch."
        else:
            h["practical_takeaway"] = "BỊ BÁC BỎ sau hiệu chỉnh FDR-BH: không đủ bằng chứng tách khỏi nhiễu ngẫu nhiên — tránh ra quyết định theo tin đồn."

    passed_n = sum(1 for h in hypotheses if h["verdict"] == "PASSED")
    payload = {
        "metadata": {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "total_hypotheses": len(hypotheses),
            "passed_count": passed_n,
            "rejected_count": len(hypotheses) - passed_n,
            "fdr_threshold": 0.10,
            "methodology": "Global Benjamini-Hochberg FDR across Macro Lead-Lag, 35Q OOS Backtest, Valuation OLS, and Dividend Event Study",
        },
        "hypotheses": hypotheses,
    }
    out_path = QUANT_CACHE_DIR / "quant_funnel_summary.json"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    logger.info("Wrote %s (%d total: %d PASSED, %d REJECTED)", out_path, len(hypotheses), passed_n, len(hypotheses) - passed_n)
    return payload


def run_all_funnel_and_caches() -> Dict[str, Any]:
    macro_res = run_macro_lag_study(save_json=True)
    bt_res = run_oos_backtest(save_json=True)
    comov_res = refresh_comovement_27_banks()
    ev_res = refresh_event_study_extended()
    funnel_res = build_quant_funnel_summary(macro_res, bt_res, ev_res, comov_res)
    return funnel_res
