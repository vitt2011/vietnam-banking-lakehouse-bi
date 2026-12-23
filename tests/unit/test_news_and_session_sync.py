"""Unit tests for tightened banking news filter, 2-session sync manager, and pulse overlay."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest import mock

PROJECT_ROOT = Path(__file__).resolve().parents[2]
for p in (str(PROJECT_ROOT), str(PROJECT_ROOT / "apps"), str(PROJECT_ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)

from stock_analysis.ingestion.fetch_macro_banking_rss import classify_banking_relevance
from stock_analysis.pipeline import session_sync_manager as ssm


class TestNewsAndSessionSync(unittest.TestCase):
    def test_classify_banking_relevance_rejects_false_positives(self):
        # Previously matched 'vib' inside 'Vibrant' or 'công thương' inside 'Bộ Công Thương'
        t1, tk1 = classify_banking_relevance(
            "Vibrant HCMC: Để phiên chợ thành cái hẹn mỗi năm",
            "Không gian lễ hội ẩm thực và du lịch sôi động cuối tuần tại TP.HCM.",
        )
        self.assertIsNone(t1)
        self.assertEqual(tk1, "")

        t2, tk2 = classify_banking_relevance(
            "Cấp bách ngăn thiếu điện - Kỳ cuối: Cần cơ chế mạnh để 'trị bệnh' chây ì tiến độ",
            "Bộ Công Thương đề xuất cơ chế mới cho các dự án nguồn điện chậm tiến độ.",
        )
        self.assertIsNone(t2)
        self.assertEqual(tk2, "")

        t3, tk3 = classify_banking_relevance(
            "Thị trường pin sạc dự phòng powerbank tăng trưởng mạnh",
            "Xu hướng thiết bị tiêu dùng công nghệ mới trong năm.",
        )
        self.assertIsNone(t3)
        self.assertEqual(tk3, "")

    def test_classify_banking_relevance_accepts_banking_and_macro(self):
        tp_bank, tks_bank = classify_banking_relevance(
            "Vietcombank (VCB) báo lãi trước thuế kỷ lục, CASA tăng trưởng ấn tượng",
            "Ngân hàng TMCP Ngoại thương tiếp tục dẫn đầu chất lượng tài sản.",
        )
        self.assertIsNotNone(tp_bank)
        self.assertIn("VCB", tks_bank)

        tp_sbv, _ = classify_banking_relevance(
            "NHNN tiếp tục điều hành lãi suất thị trường mở OMO ổn định thanh khoản",
            "Lãi suất liên ngân hàng kỳ hạn qua đêm hạ nhiệt.",
        )
        self.assertEqual(tp_sbv, "Lãi suất & NHNN")

        tp_gold, _ = classify_banking_relevance(
            "Giá vàng miếng SJC và tỷ giá USD/VND biến động mạnh phiên cuối tuần",
            "Chỉ số DXY tăng sau phát biểu của Fed.",
        )
        self.assertEqual(tp_gold, "Tỷ giá & Vàng")

    def test_midday_auto_promotes_after_1505(self):
        friday_1530 = datetime(2026, 11, 27, 15, 30)
        with mock.patch.object(ssm, "run_eod_session_sync", return_value={"status": "EOD_FINAL"}) as m_eod:
            res = ssm.run_midday_session_sync(force=False, now_dt=friday_1530)
        self.assertEqual(res["status"], "EOD_FINAL")
        m_eod.assert_called_once()

    def test_catchup_skips_when_up_to_date_and_triggers_when_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            state_p = tmp_path / "sync_state.json"
            pulse_p = tmp_path / "session_pulse.json"
            pulse_p.write_text(
                json.dumps({"session_phase": "MIDDAY_PROVISIONAL", "is_provisional": True, "banks": {"VCB": {"close_price": 49000}}}),
                encoding="utf-8",
            )
            state_p.write_text(
                json.dumps({"last_news_rss_at": "2026-11-28T22:50:00", "last_eod_date": "2026-11-27"}),
                encoding="utf-8",
            )

            sat_2300 = datetime(2026, 11, 28, 23, 0)
            with (
                mock.patch.object(ssm, "SYNC_STATE_PATH", state_p),
                mock.patch.object(ssm, "SESSION_PULSE_PATH", pulse_p),
                mock.patch.object(ssm, "_get_latest_ohlcv_date", return_value=date(2026, 11, 27)),
                mock.patch.object(ssm, "run_eod_session_sync") as m_eod,
                mock.patch.object(ssm, "run_news_hourly_sync") as m_news,
                mock.patch.object(ssm, "_git_publish_snapshots", return_value={"status": "SKIPPED_TEST"}) as m_git,
            ):
                res_ok = ssm.run_night_catchup_sync(force=False, now_dt=sat_2300)
            self.assertEqual(res_ok["status"], "UP_TO_DATE")
            self.assertFalse(res_ok["catchup_triggered_eod"])
            m_eod.assert_not_called()
            m_news.assert_not_called()
            norm_pulse = json.loads(pulse_p.read_text(encoding="utf-8"))
            self.assertEqual(norm_pulse["session_phase"], "EOD_FINAL")
            self.assertFalse(norm_pulse["is_provisional"])

            # Missing Friday EOD on Friday 23:00 -> must trigger full EOD catch-up
            fri_2300 = datetime(2026, 11, 27, 23, 0)
            with (
                mock.patch.object(ssm, "SYNC_STATE_PATH", state_p),
                mock.patch.object(ssm, "SESSION_PULSE_PATH", pulse_p),
                mock.patch.object(ssm, "_get_latest_ohlcv_date", return_value=date(2026, 11, 26)),
                mock.patch.object(ssm, "run_eod_session_sync", return_value={"status": "EOD_FINAL"}) as m_eod2,
            ):
                res_catch = ssm.run_night_catchup_sync(force=False, now_dt=fri_2300)
            self.assertTrue(res_catch["catchup_triggered_eod"])
            m_eod2.assert_called_once()

    def test_query_service_session_pulse_metadata(self):
        import apps.dashboard.services.query_service as qs

        pulse = qs.get_market_pulse_summary("parquet")
        self.assertIn("is_provisional", pulse)
        self.assertIn("session_label", pulse)
        self.assertIn("latest_date_str", pulse)


if __name__ == "__main__":
    unittest.main()
