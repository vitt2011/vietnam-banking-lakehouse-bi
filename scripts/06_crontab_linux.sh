#!/usr/bin/env bash
# ===============================================================================
# CAU HINH CRONTAB TU DONG HOA TREN LINUX SERVER
# ===============================================================================

PROJECT_DIR="/opt/stock_analysis"
PYTHON_BIN="$PROJECT_DIR/.venv/bin/python"

# 1. Tin tuc RSS & Hub moi 2 gio (06:00 -> 22:00 hang ngay, ca T7/CN):
# 0 6-22/2 * * * cd /opt/stock_analysis && .venv/bin/python scripts/03_run_pipeline.py --mode news >> runtime/logs/cron_news.log 2>&1

# 2. Gia co phieu tam tinh phien sang (12:00 T2-T6):
# 0 12 * * 1-5 cd /opt/stock_analysis && .venv/bin/python scripts/03_run_pipeline.py --mode midday >> runtime/logs/cron_midday.log 2>&1

# 3. Gia co phieu chinh thuc chot phien ATC + Rebuild Snapshot (15:45 T2-T6):
# 45 15 * * 1-5 cd /opt/stock_analysis && .venv/bin/python scripts/03_run_pipeline.py --mode eod >> runtime/logs/cron_eod.log 2>&1

# 4. Kiem tra va chay bu cuoi ngay (23:00 hang ngay):
# 0 23 * * * cd /opt/stock_analysis && .venv/bin/python scripts/03_run_pipeline.py --mode catchup >> runtime/logs/cron_catchup.log 2>&1

echo "0 6-22/2 * * * cd $PROJECT_DIR && $PYTHON_BIN scripts/03_run_pipeline.py --mode news >> $PROJECT_DIR/runtime/logs/cron_news.log 2>&1"
echo "0 12 * * 1-5 cd $PROJECT_DIR && $PYTHON_BIN scripts/03_run_pipeline.py --mode midday >> $PROJECT_DIR/runtime/logs/cron_midday.log 2>&1"
echo "45 15 * * 1-5 cd $PROJECT_DIR && $PYTHON_BIN scripts/03_run_pipeline.py --mode eod >> $PROJECT_DIR/runtime/logs/cron_eod.log 2>&1"
echo "0 23 * * * cd $PROJECT_DIR && $PYTHON_BIN scripts/03_run_pipeline.py --mode catchup >> $PROJECT_DIR/runtime/logs/cron_catchup.log 2>&1"
