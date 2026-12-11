"""CLI batch runner for Sprint 1+ Quantitative Proof engines (writes runtime/quant_cache/*.json)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[2]
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from stock_analysis.common.paths import QUANT_CACHE_DIR, setup_logger
from stock_analysis.quant_service.quant_funnel_builder import run_all_funnel_and_caches

logger = setup_logger("run_quant_suite", "pipeline.log")


def main() -> None:
    logger.info("=== Starting Quantitative Proof Batch Suite ===")
    funnel = run_all_funnel_and_caches()
    # Validate strict JSON parsing across all cache files
    for jf in sorted(QUANT_CACHE_DIR.glob("*.json")):
        raw = jf.read_text(encoding="utf-8")
        json.loads(raw)
        logger.info("Validated JSON cache: %s (%d bytes)", jf.name, len(raw))
    meta = funnel["metadata"]
    print(
        f"Quant Suite Complete | Hypotheses={meta['total_hypotheses']} "
        f"(PASSED={meta['passed_count']}, REJECTED={meta['rejected_count']})"
    )


if __name__ == "__main__":
    main()
