"""INTEGRATION TEST: Full AppTest end-to-end across all 5 active pages (P1–P5) and engines."""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
for p in (str(PROJECT_ROOT), str(PROJECT_ROOT / "apps"), str(PROJECT_ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

from streamlit.testing.v1 import AppTest
import apps.dashboard.services.query_service as qs
from apps.dashboard.services.bi_rules import compute_waterfall_components, load_metrics_dictionary
from apps.dashboard.services.lab_engine import run_macro_lag_experiment, run_macro_sensitivity_matrix


class TestDashboardFull(unittest.TestCase):

    def test_query_service_and_bi_rules_invariants(self):
        dim = qs.load_dim_bank("parquet")
        self.assertEqual(len(dim), 27)
        panel = qs.get_quarter_panel("2026Q3", "parquet")
        self.assertEqual(len(panel), 27)
        pulse = qs.get_market_pulse_summary("parquet")
        self.assertGreater(pulse["vnindex"], 500.0)
        pb_hist = qs.get_pb_history("VCB", "parquet")
        self.assertGreaterEqual(len(pb_hist), 25)
        self.assertGreaterEqual(len(load_metrics_dictionary()), 20)

        # VAB 2026Q3 provision reversal must reconcile TOI - OPEX - prov_signed == PBT
        vab = panel[panel["ticker"] == "VAB"].iloc[0].to_dict()
        wf = compute_waterfall_components(vab)
        self.assertAlmostEqual(wf["ppop"] - wf["prov_signed"], wf["pbt"], delta=0.1)

    def test_macro_matrix_matches_statsmodels_exact(self):
        mac = qs.load_macro_daily("parquet")
        ohlcv = qs.load_ohlcv_daily("parquet")
        dim = qs.load_dim_bank("parquet")

        mat = run_macro_sensitivity_matrix(mac, ohlcv, dim, window="5Y", freq="D", lead_only=True, include_vnindex=False)
        self.assertTrue(mat["ok"])
        self.assertEqual(mat["n_total"], 168)

        df = mat["scan_df"]
        for x_col, y_t in (("dxy_close", "ALL_27"), ("brent_close", "BVB"), ("us10y_yield", "HDB")):
            row = df[(df["x_col"] == x_col) & (df["y_target"] == y_t)].iloc[0]
            ref = run_macro_lag_experiment(mac, ohlcv, dim, x_col=x_col, y_target=y_t, window="5Y", freq="D", lead_only=True)
            self.assertTrue(ref["ok"])
            self.assertEqual(int(row["best_lag"]), int(ref["best_row"]["lag"]))
            self.assertAlmostEqual(float(row["beta"]), float(ref["best_row"]["beta"]), places=4)
            self.assertAlmostEqual(float(row["p_hac"]), float(ref["best_row"]["p_hac"]), places=4)
            self.assertEqual(bool(row["same_sign_half"]), bool(ref["same_sign_consistent"]))

    def test_all_5_pages_and_edge_cases_render_cleanly(self):
        app_path = str(PROJECT_ROOT / "apps" / "dashboard" / "app.py")
        at = AppTest.from_file(app_path, default_timeout=45)
        at.run()
        self.assertEqual(len(at.exception), 0, f"P1 initial render failed: {at.exception}")
        self.assertEqual(at.session_state["active_page"], "P1")

        # Verify 5 clean nav buttons with zero internal code leaks
        nav_btns = [b for b in at.button if str(b.key or "").startswith("nav_pill_")]
        self.assertEqual(len(nav_btns), 5)
        for nb in nav_btns:
            self.assertIsNone(re.search(r"\bP[0-6]\b", nb.label), f"Internal code leaked in nav label: {nb.label}")

        # Walk through P2 -> P3 -> P4 -> P5
        for pcode in ("P2", "P3", "P4", "P5"):
            at.session_state["active_page"] = pcode
            at.run()
            self.assertEqual(len(at.exception), 0, f"{pcode} render failed: {at.exception}")

        # Page 4 edge-case banks: OCB (H1 fallback), TCB (Bank-only), VAB (provision reversal), STB (high flags)
        for tk in ("OCB", "TCB", "VAB", "STB"):
            at.session_state["active_page"] = "P4"
            at.session_state["drilldown_ticker"] = tk
            at.run()
            self.assertEqual(len(at.exception), 0, f"P4 ({tk}) render failed: {at.exception}")

        # Page 5 Ranking view & simulated 1-click drill-down
        at.session_state["active_page"] = "P5"
        at.session_state["lab_a_t1_view"] = "ranking"
        at.run()
        self.assertEqual(len(at.exception), 0, f"P5 ranking view failed: {at.exception}")

        at.session_state["lab_a_t1_view"] = "matrix"
        at.session_state["lab_a_pending_pair"] = ("brent_close", "BVB")
        at.run()
        self.assertEqual(len(at.exception), 0, f"P5 click drill-down failed: {at.exception}")
        self.assertEqual(at.session_state["lab_a_x"], "brent_close")
        self.assertEqual(at.session_state["lab_a_y"], "BVB")

    def test_guide_and_data_info_dialogs_open_cleanly(self):
        app_path = str(PROJECT_ROOT / "apps" / "dashboard" / "app.py")
        at = AppTest.from_file(app_path, default_timeout=45).run()
        self.assertEqual(len(at.exception), 0)
        next(b for b in at.button if b.key == "nav_btn_guide").click().run()
        self.assertEqual(len(at.exception), 0, f"Guide dialog failed: {at.exception}")
        next(b for b in at.button if b.key == "nav_btn_data_info").click().run()
        self.assertEqual(len(at.exception), 0, f"Data Info dialog failed: {at.exception}")


if __name__ == "__main__":
    unittest.main()
