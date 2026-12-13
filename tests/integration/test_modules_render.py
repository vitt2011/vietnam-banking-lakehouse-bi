"""INTEGRATION TEST: Verify V2 Design System components, services, and P1-P5 page imports."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
for p in (str(PROJECT_ROOT), str(PROJECT_ROOT / "apps"), str(PROJECT_ROOT / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)


class TestModulesRender(unittest.TestCase):

    def test_v2_design_system_components(self):
        from apps.dashboard.components.chart_card import render_chart_card
        from apps.dashboard.components.data_info_dialog import open_data_info_dialog
        from apps.dashboard.components.guide_dialogs import (
            open_page_overview_dialog,
            open_system_guide_dialog,
            render_page_intro_bar,
        )
        from apps.dashboard.components.header_nav import MAIN_NAV_ITEMS, render_top_nav
        from apps.dashboard.components.theme import (
            BG_CANVAS,
            BG_CARD,
            DOMAIN_COLORS,
            apply_plotly_layout,
            compute_smart_scatter_positions,
            inject_global_css,
        )

        self.assertEqual(BG_CANVAS, "#F1F5F9")
        self.assertEqual(BG_CARD, "#FFFFFF")
        self.assertEqual(len(MAIN_NAV_ITEMS), 5)
        self.assertTrue({"P1", "P2", "P3", "P4", "P5"}.issubset(DOMAIN_COLORS.keys()))
        for fn in (
            render_chart_card,
            open_data_info_dialog,
            open_page_overview_dialog,
            open_system_guide_dialog,
            render_page_intro_bar,
            render_top_nav,
            apply_plotly_layout,
            compute_smart_scatter_positions,
            inject_global_css,
        ):
            self.assertTrue(callable(fn))

    def test_v2_pages_and_services_import(self):
        from apps.dashboard.pages.page1_news import render_page1_news
        from apps.dashboard.pages.page2_overview_network import render_page2_overview_network
        from apps.dashboard.pages.page3_screener_compare import render_page3_screener_compare
        from apps.dashboard.pages.page4_bank_detail import render_page4_bank_detail
        from apps.dashboard.pages.page5_interactive_lab import render_page5_interactive_lab
        from apps.dashboard.services.bi_rules import (
            compute_attention_flags,
            compute_waterfall_components,
            load_metrics_dictionary,
        )
        from apps.dashboard.services.lab_engine import (
            run_macro_lag_experiment,
            run_macro_sensitivity_matrix,
        )

        for fn in (
            render_page1_news,
            render_page2_overview_network,
            render_page3_screener_compare,
            render_page4_bank_detail,
            render_page5_interactive_lab,
            compute_attention_flags,
            compute_waterfall_components,
            load_metrics_dictionary,
            run_macro_lag_experiment,
            run_macro_sensitivity_matrix,
        ):
            self.assertTrue(callable(fn))


if __name__ == "__main__":
    unittest.main()
