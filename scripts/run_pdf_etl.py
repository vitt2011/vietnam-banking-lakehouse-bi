"""CLI orchestrator for Vietnam Banking BI automated BCTC PDF ETL pipeline."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from stock_analysis.governance.validate_pdf_notes import validate_silver_records
from stock_analysis.ingestion.ingest_bctc_pdfs import run_ingest
from stock_analysis.transformation.bronze_to_silver.extract_pdf_gemini import run_extract
from stock_analysis.transformation.silver_to_gold.build_gold_pdf_notes import build_gold


def main() -> None:
    parser = argparse.ArgumentParser(description="Vietnam Banking BI Automated BCTC PDF ETL")
    parser.add_argument(
        "--step",
        choices=["ingest", "extract", "validate", "gold", "all"],
        required=True,
    )
    parser.add_argument("--tickers", default="ALL", help="ALL or comma-separated tickers e.g. VCB,TCB,MBB")
    parser.add_argument("--periods", default="2026Q3,2026H1", help="Comma-separated periods")
    parser.add_argument("--load-db", action="store_true", help="Upsert Gold table into PostgreSQL")
    parser.add_argument("--force", action="store_true", help="Ignore caches and re-run")
    parser.add_argument("--workers", type=int, default=3, help="Parallel workers for Gemini extraction")
    args = parser.parse_args()

    tickers = None if args.tickers.strip().upper() == "ALL" else [t.strip().upper() for t in args.tickers.split(",") if t.strip()]
    periods = [p.strip() for p in args.periods.split(",") if p.strip()]

    if args.step in ("ingest", "all"):
        run_ingest(tickers=tickers, periods=periods, force=args.force)

    if args.step in ("extract", "all"):
        run_extract(tickers=tickers, periods=periods, force=args.force, workers=args.workers)

    if args.step in ("validate", "all"):
        validate_silver_records(tickers=tickers, periods=periods)

    if args.step in ("gold", "all"):
        build_gold(tickers=tickers, load_db=args.load_db)


if __name__ == "__main__":
    main()
