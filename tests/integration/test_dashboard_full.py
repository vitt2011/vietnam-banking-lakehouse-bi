"""INTEGRATION TEST: Full AppTest end-to-end across all 6 screens (P1, P2, P3, P4, P5, P6)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
for p in (str(PROJECT_ROOT), str(PROJECT_ROOT / "apps"), str(PROJECT_ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

from streamlit.testing.v1 import AppTest
import apps.dashboard.services.query_service as qs


class TestDashboardFull(unittest.TestCase):

    def test_query_service_v2_apis(self):
        dim = qs.load_dim_bank("parquet")
        self.assertEqual(len(dim), 27)
        panel = qs.get_quarter_panel("2026Q3", "parquet")
        self.assertEqual(len(panel), 27)
        pulse = qs.get_market_pulse_summary("parquet")
        self.assertGreater(pulse["vnindex"], 500.0)
        pb_hist = qs.get_pb_history("VCB", "parquet")
        self.assertGreaterEqual(len(pb_hist), 25)

    def test_v2_all_6_pages_full_flow(self):
        app_path = str(PROJECT_ROOT / "apps" / "dashboard" / "app.py")
        at = AppTest.from_file(app_path, default_timeout=30)
        at.run()
        self.assertEqual(len(at.exception), 0, f"Default P0 News Hub initial render failed: {at.exception}")
        self.assertEqual(len(at.error), 0)

        # P1 Overview
        next(b for b in at.button if b.key == "nav_pill_P1").click().run()
        self.assertEqual(len(at.exception), 0, f"P1 render failed: {at.exception}")

        # P2 + Custom Threshold persistence + 2024Q4 historical mode
        next(b for b in at.button if b.key == "nav_pill_P2").click().run()
        self.assertEqual(len(at.exception), 0, f"P2 render failed: {at.exception}")
        next(s for s in at.slider if s.key == "p2_sl_r2").set_value(2.05).run()
        next(b for b in at.button if b.key == "p2_apply_custom_thresholds").click().run()
        self.assertEqual(at.session_state["p2_strategy_preset"], "custom")
        self.assertAlmostEqual(at.session_state["p2_thresholds"]["max_pb"], 2.05, places=2)

        next(s for s in at.selectbox if s.key == "p2_q_select").set_value("2024Q4").run()
        self.assertEqual(len(at.exception), 0)
        next(s for s in at.selectbox if s.key == "p2_q_select").set_value("2026Q3").run()
        self.assertEqual(len(at.exception), 0)

        # P3 (3 banks -> 2 banks -> 1 bank)
        next(b for b in at.button if b.key == "nav_pill_P3").click().run()
        self.assertEqual(len(at.exception), 0, f"P3 3-bank failed: {at.exception}")
        next(m for m in at.multiselect if m.key == "p3_bank_multiselect").set_value(["VCB", "MBB"]).run()
        self.assertEqual(len(at.exception), 0, f"P3 2-bank failed: {at.exception}")
        next(m for m in at.multiselect if m.key == "p3_bank_multiselect").set_value(["VCB"]).run()
        self.assertEqual(len(at.exception), 0, f"P3 1-bank guard failed: {at.exception}")

        # P4 (W -> D -> M)
        next(b for b in at.button if b.key == "nav_pill_P4").click().run()
        self.assertEqual(len(at.exception), 0, f"P4 render failed: {at.exception}")
        for tf in ("D", "M", "W"):
            at.session_state["p4_timeframe"] = tf
            at.run()
            self.assertEqual(len(at.exception), 0, f"P4 timeframe={tf} failed: {at.exception}")

        # P5 (macro_lag -> oos_backtest -> event_comovement)
        next(b for b in at.button if b.key == "nav_pill_P5").click().run()
        self.assertEqual(len(at.exception), 0, f"P5 render failed: {at.exception}")
        for m in ("oos_backtest", "event_comovement", "macro_lag"):
            at.session_state["p5_active_model"] = m
            at.run()
            self.assertEqual(len(at.exception), 0, f"P5 model={m} failed: {at.exception}")

        # P6 (OCB, TCB, VCB, MBB + historical 2024Q4 note + Back button)
        next(b for b in at.button if b.key == "nav_pill_P6").click().run()
        self.assertEqual(len(at.exception), 0, f"P6 initial render failed: {at.exception}")
        for tk in ("OCB", "TCB", "VCB", "MBB"):
            next(s for s in at.selectbox if s.key == "p6_bank_select").set_value(tk).run()
            self.assertEqual(len(at.exception), 0, f"P6 {tk} failed: {at.exception}")
            for md in at.markdown:
                self.assertNotIn("nan%", md.value.lower())

        next(s for s in at.selectbox if s.key == "p6_q_select").set_value("2024Q4").run()
        self.assertEqual(len(at.exception), 0)
        self.assertTrue(any("2026" in i.value for i in at.info))
        next(s for s in at.selectbox if s.key == "p6_q_select").set_value("2026Q3").run()

        next(b for b in at.button if b.key == "p6_back_btn").click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertEqual(at.session_state["active_page"], "P5")

    def test_p4_q42_and_p5_q50_cross_filter_persistence(self):
        from apps.dashboard.services.quant_loader import load_quant_funnel

        app_path = str(PROJECT_ROOT / "apps" / "dashboard" / "app.py")
        at = AppTest.from_file(app_path, default_timeout=30).run()

        # --- P4 Q4.2 row click -> updates BOTH p4_focus_ticker & p4_ticker_select and persists across rerun ---
        next(b for b in at.button if b.key == "nav_pill_P4").click().run()
        self.assertEqual(len(at.exception), 0)
        mom_sorted = qs.load_bank_momentum_snapshot("parquet").sort_values("ret_1m_pct", ascending=False).reset_index(drop=True)
        pick_p4 = next(i for i, r in mom_sorted.iterrows() if str(r["ticker"]) != "TCB")
        expected_tk = str(mom_sorted.iloc[pick_p4]["ticker"])

        at.session_state["p4_q42_heatmap_table"] = {"selection": {"rows": [int(pick_p4)], "columns": [], "cells": []}}
        at.run()
        self.assertEqual(len(at.exception), 0, f"P4 Q4.2 click failed: {at.exception}")
        self.assertEqual(at.session_state["p4_focus_ticker"], expected_tk)
        self.assertEqual(at.session_state["p4_ticker_select"], expected_tk)
        # Second rerun confirms p4_ticker_select does not overwrite back to old ticker
        at.run()
        self.assertEqual(len(at.exception), 0)
        self.assertEqual(at.session_state["p4_focus_ticker"], expected_tk)
        self.assertEqual(at.session_state["p4_ticker_select"], expected_tk)

        # --- P5 Q5.0 row click -> updates BOTH p5_active_model & p5_model_switcher and persists across rerun ---
        next(b for b in at.button if b.key == "nav_pill_P5").click().run()
        self.assertEqual(len(at.exception), 0)
        funnel, err = load_quant_funnel()
        self.assertIsNone(err)
        pick_p5 = next(i for i, h in enumerate(funnel["hypotheses"]) if h.get("target_model") == "oos_backtest")

        at.session_state["p5_q50_funnel"] = {"selection": {"rows": [int(pick_p5)], "columns": [], "cells": []}}
        at.run()
        self.assertEqual(len(at.exception), 0, f"P5 Q5.0 click failed: {at.exception}")
        self.assertEqual(at.session_state["p5_active_model"], "oos_backtest")
        self.assertEqual(at.session_state["p5_model_switcher"], "oos_backtest")
        # Second rerun confirms p5_model_switcher does not overwrite back to macro_lag
        at.run()
        self.assertEqual(len(at.exception), 0)
        self.assertEqual(at.session_state["p5_active_model"], "oos_backtest")
        self.assertEqual(at.session_state["p5_model_switcher"], "oos_backtest")

    def test_metric_glossary_dialog_opens_cleanly(self):
        app_path = str(PROJECT_ROOT / "apps" / "dashboard" / "app.py")
        at = AppTest.from_file(app_path, default_timeout=30).run()
        self.assertEqual(len(at.exception), 0)
        next(b for b in at.button if b.key == "nav_btn_glossary").click().run()
        self.assertEqual(len(at.exception), 0, f"Glossary dialog failed: {at.exception}")
        self.assertEqual(len(at.error), 0)

    def test_p0_news_hub_and_zero_internal_code_leaks(self):
        import re

        app_path = str(PROJECT_ROOT / "apps" / "dashboard" / "app.py")
        at = AppTest.from_file(app_path, default_timeout=30).run()
        self.assertEqual(len(at.exception), 0, f"P0 initial failed: {at.exception}")
        self.assertEqual(at.session_state["active_page"], "P0")

        # Verify zero visible P0..P6 in top nav buttons
        nav_btns = [b for b in at.button if str(b.key or "").startswith("nav_pill_")]
        self.assertGreaterEqual(len(nav_btns), 7)
        for nb in nav_btns:
            self.assertIsNone(re.search(r"\bP[0-6]\b", nb.label), f"Internal code leaked in nav label: {nb.label}")

        # Switch through all 3 news streams & verify strict stream separation + active source filtering
        at.session_state["p0_stream_ctrl"] = "🌐 Vĩ mô & Chính sách"
        at.run()
        self.assertEqual(len(at.exception), 0, f"Macro stream failed: {at.exception}")
        self.assertFalse(any(m.key == "p0_ticker_filter" for m in at.multiselect), "Macro tab should hide bank multiselect")
        src_macro = next(s for s in at.selectbox if s.key == "p0_source_filter")
        self.assertGreater(len(src_macro.options), 1)
        self.assertNotIn("Báo Đầu tư", src_macro.options)

        at.session_state["p0_stream_ctrl"] = "📑 Công bố Sàn (HOSE/HNX & PDF)"
        at.run()
        self.assertEqual(len(at.exception), 0, f"Disclosure stream failed: {at.exception}")

        at.session_state["p0_stream_ctrl"] = "📰 Tin Ngân hàng (27 NH)"
        at.run()
        self.assertEqual(len(at.exception), 0, f"Banking news stream failed: {at.exception}")
        src_bank = next(s for s in at.selectbox if s.key == "p0_source_filter")
        self.assertGreater(len(src_bank.options), 1)
        self.assertNotIn("Báo Đầu tư", src_bank.options)

        next(m for m in at.multiselect if m.key == "p0_ticker_filter").set_value(["VCB"]).run()
        self.assertEqual(len(at.exception), 0)
        next(t for t in at.text_input if t.key == "p0_keyword_input").set_value("lãi suất").run()
        self.assertEqual(len(at.exception), 0)

        # Verify P1 Toàn cảnh uses calm Vietnamese 'Thuyết minh' labels (no raw DQ jargon)
        next(b for b in at.button if b.key == "nav_pill_P1").click().run()
        self.assertEqual(len(at.exception), 0)
        ranking_df = next(d.value for d in at.dataframe if "Thuyết minh" in d.value.columns)
        tm_blob = " ".join(ranking_df["Thuyết minh"].astype(str).tolist())
        for banned in ("QUARANTINE", "H1 FALLBACK", "WARNING"):
            self.assertNotIn(banned, tm_blob)


if __name__ == "__main__":
    unittest.main()
