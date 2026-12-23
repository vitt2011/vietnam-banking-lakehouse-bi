"""Silent background runner for Windows Task Scheduler (invoked via pythonw.exe without console windows)."""

from __future__ import annotations

import argparse
import logging
import os
import sys
import traceback
from datetime import datetime
from pathlib import Path

CODE_ROOT = Path(__file__).resolve().parents[1]


def _setup_environment() -> None:
    os.chdir(CODE_ROOT)
    src_dir = str(CODE_ROOT / "src")
    apps_dir = str(CODE_ROOT / "apps")
    root_dir = str(CODE_ROOT)
    for p in (src_dir, root_dir, apps_dir):
        if p not in sys.path:
            sys.path.insert(0, p)
    os.environ["PYTHONPATH"] = os.pathsep.join([src_dir, root_dir, apps_dir])
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Silent scheduler runner for VN Banking Lakehouse BI")
    parser.add_argument(
        "--mode",
        required=True,
        choices=["news", "midday", "eod", "catchup", "news-backfill"],
    )
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--days", type=int, default=90)
    args = parser.parse_args()

    _setup_environment()

    log_dir = CODE_ROOT / "runtime" / "logs" / "scheduler"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / f"{args.mode}_{datetime.now():%Y%m%d}.log"

    log_fh = log_path.open("a", encoding="utf-8", errors="replace", buffering=1)
    sys.stdout = log_fh
    sys.stderr = log_fh

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=log_fh,
        force=True,
    )

    start_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_fh.write(f"[{start_ts}] === START mode={args.mode} (silent pythonw) ===\n")
    log_fh.flush()

    exit_code = 0
    try:
        from stock_analysis.pipeline.session_sync_manager import (
            run_eod_session_sync,
            run_midday_session_sync,
            run_news_hourly_sync,
            run_night_catchup_sync,
        )

        if args.mode == "news":
            res = run_news_hourly_sync(force=args.force, publish=True)
        elif args.mode == "midday":
            res = run_midday_session_sync(force=args.force)
        elif args.mode == "eod":
            res = run_eod_session_sync(force=args.force)
        elif args.mode == "catchup":
            res = run_night_catchup_sync(force=args.force)
        else:
            from stock_analysis.ingestion.backfill_news_archive import backfill_news_archive

            df = backfill_news_archive(days=args.days, save_snapshot=True)
            res = {"status": "SUCCESS", "backfill_rows": len(df)}

        log_fh.write(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] Result: {res}\n")
    except Exception:
        exit_code = 1
        traceback.print_exc(file=log_fh)
    finally:
        end_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_fh.write(f"[{end_ts}] === END mode={args.mode} exit={exit_code} ===\n")
        log_fh.flush()
        log_fh.close()

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
