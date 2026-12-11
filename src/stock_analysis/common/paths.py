"""
Hệ thống quản lý đường dẫn tập trung (Centralized Path Configuration)
Phục vụ nguyên lý Decoupling Compute & Storage:
Tách biệt hoàn toàn Codebase (vietnam-banking-lakehouse-bi) và Data Lakehouse (DataLake).
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
from dotenv import load_dotenv

# Thư mục gốc của Code Platform: d:\Do_an_II\vietnam-banking-lakehouse-bi
CODE_ROOT = Path(__file__).resolve().parents[3]
DATA_SNAPSHOT_DIR = CODE_ROOT / "data_snapshot"
CONFIG_DIR = CODE_ROOT / "config"
BANK_REGISTRY_PATH = CONFIG_DIR / "business_reference" / "bank_registry.yaml"

# Thư mục DataLake ngoài: D:\Do_an_II\DataLake (hỗ trợ qua DATA_LAKE_ROOT hoặc DATA_LAKE_PATH)
env_lake = os.getenv("DATA_LAKE_ROOT") or os.getenv("DATA_LAKE_PATH")
if env_lake and Path(env_lake).resolve().exists():
    DATA_LAKE_DIR = Path(env_lake).resolve()
elif (CODE_ROOT.parent / "DataLake").exists():
    DATA_LAKE_DIR = (CODE_ROOT.parent / "DataLake").resolve()
elif (CODE_ROOT.parent / "data_lake").exists():
    DATA_LAKE_DIR = (CODE_ROOT.parent / "data_lake").resolve()
else:
    DATA_LAKE_DIR = (CODE_ROOT / "data_lake").resolve()

DATA_LAKE_ROOT = DATA_LAKE_DIR

# Các tầng Medallion Architecture (Bronze -> Silver -> Gold)
BRONZE_DIR = DATA_LAKE_DIR / "01_bronze"
SILVER_DIR = DATA_LAKE_DIR / "02_silver"
GOLD_DIR = DATA_LAKE_DIR / "03_gold"
QUARANTINE_DIR = SILVER_DIR / "_quarantine"

# 01_Bronze
BRONZE_STRUCTURED = BRONZE_DIR / "01_structured"
BRONZE_UNSTRUCTURED = BRONZE_DIR / "02_unstructured"
BRONZE_MARKET_DIR = BRONZE_STRUCTURED / "01_Giao_Dich_Gia_OHLCV"
BRONZE_FIN_DIR = BRONZE_STRUCTURED / "02_Bao_Cao_Tai_Chinh"
BRONZE_MACRO_DIR = BRONZE_STRUCTURED / "03_Kinh_Te_Vi_Mo"
BRONZE_GOV_DIR = BRONZE_STRUCTURED / "04_Quan_Tri_So_Huu"
BRONZE_NEWS_DIR = BRONZE_UNSTRUCTURED / "financial_news"
BRONZE_PDF_DIR = BRONZE_UNSTRUCTURED / "bctc_pdf"

# 02_Silver
SILVER_MDM_DIR = SILVER_DIR / "01_master_data"
SILVER_STRUCTURED = SILVER_DIR / "02_structured"
SILVER_UNSTRUCTURED = SILVER_DIR / "03_unstructured"
SILVER_MARKET_DIR = SILVER_STRUCTURED / "01_Giao_Dich_Gia_OHLCV"
SILVER_FIN_DIR = SILVER_STRUCTURED / "02_Bao_Cao_Tai_Chinh"
SILVER_RATIOS_DIR = SILVER_FIN_DIR / "camels_ratios"
SILVER_MACRO_DIR = SILVER_STRUCTURED / "03_Kinh_Te_Vi_Mo"
SILVER_GOV_DIR = SILVER_STRUCTURED / "04_Quan_Tri_So_Huu"
SILVER_NEWS_DIR = SILVER_UNSTRUCTURED / "financial_news"
SILVER_PDF_DIR = SILVER_UNSTRUCTURED / "pdf_financial_notes"

# 03_Gold
GOLD_VALUATION_DIR = GOLD_DIR / "01_Ma_Tran_Dinh_Gia_Gordon"
GOLD_CAMELS_DIR = GOLD_DIR / "02_The_Diem_CAMELS"
GOLD_TECH_DIR = GOLD_DIR / "03_Chi_Bao_Ky_Thuat"
GOLD_GOV_DIR = GOLD_DIR / "04_Do_Thi_Mang_Luoi_Quan_Tri"
GOLD_SENTIMENT_DIR = GOLD_DIR / "05_Chi_So_Cam_Xuc_Tin_Tuc"
GOLD_PDF_DIR = GOLD_DIR / "05_Thuyet_Minh_BCTC_PDF"

# Data Quality Quarantine
QUARANTINE_SCHEMA_DIR = QUARANTINE_DIR / "01_Loi_Cau_Truc_Schema"
QUARANTINE_RECON_DIR = QUARANTINE_DIR / "02_Loi_Doi_Soat_Ke_Toan"
QUARANTINE_PDF_DIR = QUARANTINE_DIR / "pdf_notes"

# Runtime & Logs
RUNTIME_DIR = CODE_ROOT / "runtime"
QUANT_CACHE_DIR = RUNTIME_DIR / "quant_cache"
LOGS_DIR = RUNTIME_DIR / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)
MANIFESTS_DIR = RUNTIME_DIR / "manifests"
MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)


def load_project_env() -> None:
    """Load .env from repo root first, falling back to legacy D:\\Do_an_II\\Stock_Analysis\\.env."""
    local_env = CODE_ROOT / ".env"
    if local_env.exists():
        load_dotenv(local_env, override=False)
    legacy_env = CODE_ROOT.parent / "Stock_Analysis" / ".env"
    if legacy_env.exists():
        load_dotenv(legacy_env, override=False)


def get_db_connection():
    """Return a PostgreSQL connection using env vars or settings.yaml."""
    load_project_env()
    from stock_analysis.common.db import get_db_connection as _get_conn

    return _get_conn()


def load_bank_registry() -> List[Dict[str, Any]]:
    """
    Read canonical 27 Vietnamese listed banks from dim_bank.parquet / bank_registry.yaml,
    always guaranteeing keys: bank_sk, ticker, short_name, exchange, tier_group.
    """
    dim_path = DATA_SNAPSHOT_DIR / "dim_bank.parquet"
    dim_map: Dict[str, Dict[str, Any]] = {}
    if dim_path.exists():
        df_dim = pd.read_parquet(dim_path)
        for _, row in df_dim.iterrows():
            dim_map[str(row["ticker"]).upper()] = {
                "bank_sk": int(row["bank_sk"]),
                "ticker": str(row["ticker"]).upper(),
                "short_name": str(row.get("short_name") or row["ticker"]),
                "exchange": str(row.get("listing_exchange") or ""),
                "tier_group": str(row.get("tier_group") or ""),
            }

    if BANK_REGISTRY_PATH.exists():
        import yaml

        raw = yaml.safe_load(BANK_REGISTRY_PATH.read_text(encoding="utf-8")) or {}
        banks_yaml = raw.get("banks", [])
        out: List[Dict[str, Any]] = []
        for idx, b in enumerate(banks_yaml, start=1):
            tk = str(b.get("ticker", "")).upper()
            base = dim_map.get(tk, {})
            out.append(
                {
                    "bank_sk": int(b.get("bank_sk") or base.get("bank_sk") or idx),
                    "ticker": tk,
                    "short_name": b.get("short_name") or b.get("brand_short_name") or base.get("short_name") or tk,
                    "exchange": b.get("exchange") or b.get("exchange_code") or base.get("exchange") or "",
                    "tier_group": b.get("tier_group") or b.get("bank_tier_group") or base.get("tier_group") or "",
                }
            )
        return out

    return list(dim_map.values())


def setup_logger(name: str, log_filename: str = "pdf_etl.log") -> logging.Logger:
    """Configure console + file logger under runtime/logs."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    logger.setLevel(getattr(logging, level_name, logging.INFO))
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")

    fh = logging.FileHandler(LOGS_DIR / log_filename, encoding="utf-8")
    fh.setFormatter(fmt)
    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    logger.addHandler(fh)
    logger.addHandler(sh)
    return logger
