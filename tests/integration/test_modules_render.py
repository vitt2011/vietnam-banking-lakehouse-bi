"""INTEGRATION TEST: Verify V2 Design System components and P1-P6 page imports."""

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
        from apps.dashboard.components.filters import render_active_filter_chips
        from apps.dashboard.components.header_nav import render_top_nav
        from apps.dashboard.components.pulse_strip import render_market_pulse_strip
        from apps.dashboard.components.theme import (
            BG_CANVAS,
            BG_CARD,
            DOMAIN_COLORS,
            apply_plotly_layout,
            inject_global_css,
            render_kpi_card,
        )

        self.assertEqual(BG_CANVAS, "#F4F5F7")
        self.assertEqual(BG_CARD, "#FFFFFF")
        self.assertEqual(set(["P1", "P2", "P3", "P4", "P5", "P6"]).issubset(DOMAIN_COLORS.keys()), True)
        for fn in (render_chart_card, render_active_filter_chips, render_top_nav, render_market_pulse_strip, apply_plotly_layout, inject_global_css, render_kpi_card):
            self.assertTrue(callable(fn))

    def test_v2_pages_import(self):
        from apps.dashboard.pages.p1_overview import render_p1
        from apps.dashboard.pages.p2_screener import render_p2
        from apps.dashboard.pages.p3_compare import render_p3
        from apps.dashboard.pages.p4_market_macro import render_p4
        from apps.dashboard.pages.p5_quant_proof import render_p5
        from apps.dashboard.pages.p6_bank_360 import render_p6

        for fn in (render_p1, render_p2, render_p3, render_p4, render_p5, render_p6):
            self.assertTrue(callable(fn))


if __name__ == "__main__":
    unittest.main()
