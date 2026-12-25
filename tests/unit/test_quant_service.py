"""
UNIT TESTS: Interactive Macro Sensitivity Lab Engine, BI Rules (Waterfall / PDF / Attention Flags),
and Parquet-only Cloud Serving without psycopg2.
"""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
for p in (str(PROJECT_ROOT), str(PROJECT_ROOT / "apps"), str(PROJECT_ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

from apps.dashboard.services.bi_rules import (
    compute_attention_flags,
    compute_waterfall_components,
    get_pdf_valid_mask,
    load_metrics_dictionary,
)
from apps.dashboard.services.lab_engine import (
    run_macro_lag_experiment,
    run_macro_sensitivity_matrix,
)
from apps.dashboard.services.query_service import (
    get_multi_quarter_history,
    get_quarter_panel,
    get_rebased_price_comparison,
    load_dim_bank,
    load_financials_quarterly,
    load_macro_daily,
    load_ohlcv_daily,
    load_pdf_financial_notes,
    load_ratios_quarterly,
)


class TestLabEngineAndBiRules(unittest.TestCase):

    def test_macro_sensitivity_matrix_and_ffill_guard(self):
        mac = load_macro_daily("parquet")
        ohlcv = load_ohlcv_daily("parquet")
        dim = load_dim_bank("parquet")

        mat = run_macro_sensitivity_matrix(mac, ohlcv, dim, window="5Y", freq="D", lead_only=True, include_vnindex=False)
        self.assertTrue(mat["ok"])
        self.assertEqual(mat["n_total"], 168)
        self.assertGreaterEqual(mat["n_strong"], 10)

        # Verify frozen ffill tail trimming on usdvnd_rate and vnreal_close
        r_fx = run_macro_lag_experiment(mac, ohlcv, dim, x_col="usdvnd_rate", y_target="ALL_27", window="3Y", freq="D", lead_only=True)
        self.assertTrue(r_fx["ok"])
        self.assertGreater(r_fx["trimmed_tail_days"], 0)

        r_re = run_macro_lag_experiment(mac, ohlcv, dim, x_col="vnreal_close", y_target="ALL_27", window="5Y", freq="W", lead_only=True)
        self.assertTrue(r_re["ok"])
        self.assertGreater(r_re["trimmed_tail_days"], 0)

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
        proc = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, timeout=20)
        self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr}")
        self.assertIn("PARQUET_NO_PSYCOPG2_OK", proc.stdout)

    def test_pdf_rules_and_attention_flags_integrity(self):
        panel = get_quarter_panel("2026Q3", mode="parquet")
        rat = load_ratios_quarterly("parquet")
        fs = load_financials_quarterly("parquet")
        pdf = load_pdf_financial_notes("parquet")

        pdf_q3 = pdf[pdf["period_name"] == "2026Q3"].copy()
        mask_all = get_pdf_valid_mask(pdf_q3, verified_only=False)
        mask_v23 = get_pdf_valid_mask(pdf_q3, verified_only=True)
        self.assertEqual(int(mask_all.sum()), 25)
        self.assertEqual(int(mask_v23.sum()), 23)

        _, meta_all = compute_attention_flags(panel, rat, fs, pdf, "2026Q3", verified_only_pdf=False)
        _, meta_v23 = compute_attention_flags(panel, rat, fs, pdf, "2026Q3", verified_only_pdf=True)
        self.assertEqual(meta_all["n_pdf_sample"], 25)
        self.assertEqual(meta_v23["n_pdf_sample"], 23)
        self.assertGreaterEqual(len(load_metrics_dictionary()), 20)

    def test_all_27_waterfalls_reconcile_and_history_queries(self):
        panel = get_quarter_panel("2026Q3", mode="parquet")
        for _, row in panel.iterrows():
            wf = compute_waterfall_components(row.to_dict())
            self.assertAlmostEqual(
                wf["nii"] + wf["nfi"] + wf["fx"] + wf["sec"] + wf["other_true"],
                wf["toi"],
                delta=0.2,
                msg=f"{row['ticker']} TOI breakdown mismatch",
            )
            self.assertAlmostEqual(
                wf["ppop"] - wf["prov_signed"],
                wf["pbt"],
                delta=0.2,
                msg=f"{row['ticker']} PBT reconciliation mismatch",
            )

        px_df, px_stats = get_rebased_price_comparison(("VCB", "TCB", "MBB"), "1Y", "parquet")
        self.assertFalse(px_df.empty)
        self.assertIn("VNINDEX", px_stats)

        b_df, m_df = get_multi_quarter_history(("VCB", "MBB"), "parquet")
        self.assertFalse(b_df.empty)
        self.assertFalse(m_df.empty)


if __name__ == "__main__":
    unittest.main()
