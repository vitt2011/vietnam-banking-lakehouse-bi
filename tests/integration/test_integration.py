"""
INTEGRATION TESTS: End-to-End Pipeline Ops, V2 Dashboard Query Service, and Chatbot Read-Only Security
"""

import os
import sys
import unittest
import psycopg2
from stock_analysis.common.db import get_db_connection
from stock_analysis.common.paths import CODE_ROOT


class TestIntegration(unittest.TestCase):

    def test_ops_and_pipeline_status(self):
        """Kiểm tra bảng ops.pipeline_runs và ops.dataset_publish_state."""
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) FROM ops.pipeline_runs WHERE status = 'SUCCESS';")
        success_runs = cur.fetchone()[0]
        self.assertGreater(success_runs, 0, "Chưa có phiên pipeline run nào thành công!")

        cur.execute("SELECT dataset_name, latest_record_count, status FROM ops.dataset_publish_state;")
        states = {r[0]: (r[1], r[2]) for r in cur.fetchall()}
        self.assertIn("market_ohlcv", states)
        self.assertIn("financial_statements", states)
        self.assertIn("banking_ratios_camels", states)

        self.assertGreater(states["market_ohlcv"][0], 70000)
        self.assertGreater(states["financial_statements"][0], 900)
        self.assertGreater(states["banking_ratios_camels"][0], 700)
        conn.close()

    def test_dashboard_query_service(self):
        """Kiểm tra toàn bộ các API truy vấn của Dashboard Service V2."""
        for p in (str(CODE_ROOT), str(CODE_ROOT / "apps")):
            if p not in sys.path:
                sys.path.insert(0, p)
        import apps.dashboard.services.query_service as qs

        banks = qs.load_dim_bank()
        self.assertEqual(len(banks), 27)

        pulse = qs.get_market_pulse_summary()
        self.assertIn("vnindex", pulse)
        self.assertGreater(pulse["vnindex"], 500.0)

        panel = qs.get_quarter_panel("2026Q3")
        self.assertEqual(len(panel), 27)
        self.assertIn("camels_composite", panel.columns)
        self.assertIn("ols_residual_pct", panel.columns)

        pdf_df = qs.load_pdf_financial_notes()
        self.assertEqual(len(pdf_df), 216)
        self.assertEqual(int((pdf_df["period_name"] == "2026Q3").sum()), 27)
        self.assertEqual(pdf_df["period_name"].nunique(), 8)

        sh_df = qs.load_shareholders()
        vcb_sh = sh_df[sh_df["ticker"] == "VCB"]
        self.assertFalse(vcb_sh.empty)

    def test_chatbot_readonly_security(self):
        """Kiểm tra tài khoản chatbot_readonly chỉ được SELECT và bị chặn ghi/xóa."""
        db_host = os.getenv("DB_HOST", "localhost")
        db_port = os.getenv("DB_PORT", "5432")
        db_name = os.getenv("DB_NAME", "Stock_Warehouse")
        chatbot_user = os.getenv("CHATBOT_DB_USER", "chatbot_readonly")
        chatbot_pass = os.getenv("CHATBOT_DB_PASSWORD", "chatbot_secure_pass")

        bot_conn = psycopg2.connect(
            host=db_host,
            port=db_port,
            dbname=db_name,
            user=chatbot_user,
            password=chatbot_pass,
        )
        bot_cur = bot_conn.cursor()

        bot_cur.execute("SELECT COUNT(*) FROM mart_valuation.view_gordon_pb_roe_matrix;")
        cnt = bot_cur.fetchone()[0]
        self.assertGreater(cnt, 0)

        with self.assertRaises(psycopg2.errors.InsufficientPrivilege):
            bot_cur.execute("CREATE TABLE mart_valuation.test_hack (id INT);")

        bot_conn.rollback()
        bot_conn.close()


if __name__ == "__main__":
    unittest.main()
