"""
UNIT TESTS: Sprint 2-4 Quantitative Cache Loader, Rule-Pass Engine,
Parquet-only (without psycopg2), NaN-free P6 bundles, and dxy_close 1D sync.
"""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
for p in (str(PROJECT_ROOT), str(PROJECT_ROOT / "apps"), str(PROJECT_ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

from apps.dashboard.services.quant_loader import (
    load_comovement,
    load_event_study,
    load_macro_lag,
    load_oos_backtest,
    load_quant_funnel,
    load_valuation_residual,
)
from apps.dashboard.services.query_service import (
    get_bank_360_bundle,
    get_multi_quarter_history,
    get_p4_macro_context,
    get_p4_price_series,
    get_quarter_panel,
    get_rebased_price_comparison,
    load_dim_bank,
)
from apps.dashboard.services.rule_pass_engine import (
    STRATEGY_PRESETS,
    compute_gordon_sensitivity,
    evaluate_rule_pass,
    safe_float,
)


class TestQuantAndRuleEngine(unittest.TestCase):

    def test_quant_loader_and_dxy_1d_funnel_sync(self):
        funnel, err_f = load_quant_funnel()
        self.assertIsNone(err_f)
        self.assertEqual(funnel["metadata"]["total_hypotheses"], 19)

        macro, err_m = load_macro_lag()
        self.assertIsNone(err_m)
        self.assertEqual(macro["metadata"]["total_tests"], 42)
        strong = macro["metadata"].get("strongest_significant") or {}
        if strong:
            key_str = f"{strong['variable']}:{strong['lag']}"
            funnel_keys = {h["detail_key"]: h for h in funnel["hypotheses"]}
            self.assertIn(key_str, funnel_keys)
            self.assertEqual(funnel_keys[key_str]["verdict"], "PASSED")

        bt, err_b = load_oos_backtest()
        self.assertIsNone(err_b)
        self.assertTrue(bt["metadata"]["pdf_excluded_from_backtest"])
        self.assertEqual(bt["metadata"]["anti_lookahead_lag_days"], 45)

        com, err_c = load_comovement()
        self.assertIsNone(err_c)
        self.assertEqual(com["metadata"]["banks_count"], 27)

        ev, err_e = load_event_study()
        self.assertIsNone(err_e)
        self.assertEqual(ev["car_curves"]["rel_days"][0], -10)
        self.assertEqual(ev["car_curves"]["rel_days"][-1], 20)

        val, err_v = load_valuation_residual()
        self.assertIsNone(err_v)
        self.assertEqual(len(val["latest_ranking"]), 27)

    def test_query_service_parquet_only_without_psycopg2(self):
        code = (
            "import sys; sys.modules['psycopg2'] = None; sys.modules['psycopg2.extensions'] = None; "
            "import apps.dashboard.services.query_service as qs; "
            "assert qs.is_snapshot_mode() is True; "
            "assert len(qs.load_dim_bank()) == 27; "
            "assert len(qs.get_quarter_panel('2026Q3')) == 27; "
            "print('PARQUET_NO_PSYCOPG2_OK')"
        )
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join([str(PROJECT_ROOT / "src"), str(PROJECT_ROOT), str(PROJECT_ROOT / "apps")])
        proc = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, timeout=15)
        self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}")
        self.assertIn("PARQUET_NO_PSYCOPG2_OK", proc.stdout)

    def test_rule_pass_null_and_historical_safety(self):
        panel_26 = get_quarter_panel("2026Q3", mode="parquet")
        scored_26, meta_26 = evaluate_rule_pass(panel_26, STRATEGY_PRESETS["value_safe"], fiscal_year=2026)
        self.assertEqual(len(scored_26), 27)
        self.assertEqual(meta_26["max_rules"], 8)
        self.assertTrue(meta_26["pdf_available"])

        nab = scored_26[scored_26["ticker"] == "NAB"].iloc[0]
        self.assertTrue(bool(nab["rule_r8"]))

        ocb = scored_26[scored_26["ticker"] == "OCB"].iloc[0]
        self.assertEqual(ocb["dq_display"], "VERIFIED_H1_FALLBACK")
        self.assertTrue(bool(ocb["rule_r8"]))

        panel_24 = get_quarter_panel("2024Q4", mode="parquet")
        scored_24, meta_24 = evaluate_rule_pass(panel_24, STRATEGY_PRESETS["value_safe"], fiscal_year=2024)
        self.assertEqual(meta_24["max_rules"], 7)
        self.assertFalse(meta_24["pdf_available"])
        self.assertIn("2026", meta_24["historical_note"])

    def test_gordon_na_and_nan_safety(self):
        res_na = compute_gordon_sensitivity(roe_pct=4.0, actual_pb=1.5, ke_center=14.0, g_center=6.0)
        self.assertIsNone(res_na["fair_pb"])
        self.assertIsNotNone(res_na["na_reason"])

        res_nan1 = compute_gordon_sensitivity(np.nan, 1.2)
        self.assertIsNone(res_nan1["fair_pb"])
        self.assertEqual(res_nan1["text_matrix"][0][0], "N/A")

        res_nan2 = compute_gordon_sensitivity(18.0, np.nan)
        self.assertIsNone(res_nan2["fair_pb"])
        self.assertIsNone(res_nan2["margin_of_safety_pct"])

        res_ok = compute_gordon_sensitivity(roe_pct=20.0, actual_pb=1.5, ke_center=14.0, g_center=6.0)
        self.assertAlmostEqual(res_ok["fair_pb"], 1.75, places=2)

    def test_all_27_p6_bundles_nan_free_and_p4_queries(self):
        dim = load_dim_bank("parquet")
        for tk in dim["ticker"].tolist():
            b = get_bank_360_bundle(tk, "2026Q3", "parquet")
            wf = b["waterfall"]
            self.assertTrue(wf)
            for val in wf.values():
                self.assertFalse(pd.isna(val), f"{tk} waterfall contains NaN: {wf}")
            car_pdf = safe_float(b["pdf"].get("car_consolidated_pct"))
            car_str = f"{car_pdf:.2f}%" if car_pdf is not None else "Chưa tách trong Q3/6T"
            self.assertNotIn("nan%", car_str.lower())

        px_df, px_stats = get_rebased_price_comparison(("VCB", "TCB", "MBB"), "1Y", "parquet")
        self.assertFalse(px_df.empty)
        self.assertIn("VNINDEX", px_stats)

        b_df, m_df = get_multi_quarter_history(("VCB", "MBB"), "parquet")
        self.assertFalse(b_df.empty)
        self.assertFalse(m_df.empty)

        for tf in ("D", "W", "M"):
            p4_px = get_p4_price_series("TCB", tf, "1Y", "parquet")
            self.assertFalse(p4_px.empty)
        p4_mac = get_p4_macro_context("TCB", "1Y", "parquet")
        self.assertFalse(p4_mac.empty)


if __name__ == "__main__":
    unittest.main()
