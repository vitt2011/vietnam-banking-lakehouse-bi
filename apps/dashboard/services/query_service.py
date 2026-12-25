"""
Dual-Mode Data Service (Parquet Snapshot <-> PostgreSQL 16).
Zero UI/chart/scoring logic lives here; all loaders are cached via @st.cache_data.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

try:
    import psycopg2
    import psycopg2.extensions

    DEC2FLOAT = psycopg2.extensions.new_type(
        psycopg2.extensions.DECIMAL.values,
        "DEC2FLOAT",
        lambda value, curs: float(value) if value is not None else None,
    )
    psycopg2.extensions.register_type(DEC2FLOAT)
except ImportError:
    psycopg2 = None  # Pure Parquet Snapshot mode without psycopg2 installed


def _safe_float(val: Any, default: Optional[float] = None) -> Optional[float]:
    if val is None or pd.isna(val):
        return default
    return float(val)

try:
    from stock_analysis.common.paths import CODE_ROOT, DATA_SNAPSHOT_DIR
    REPO_ROOT = CODE_ROOT
    SNAPSHOT_DIR = DATA_SNAPSHOT_DIR
except Exception:
    REPO_ROOT = Path(__file__).resolve().parents[3]
    SNAPSHOT_DIR = REPO_ROOT / "data_snapshot"

for _env_candidate in (REPO_ROOT / ".env", REPO_ROOT.parent / "Stock_Analysis" / ".env"):
    if _env_candidate.exists():
        load_dotenv(_env_candidate, override=False)

from apps.dashboard.services.bi_rules import (
    TIER_LABELS,
    compute_adtv_20d,
    compute_ppop_yoy,
    compute_waterfall_components,
    deduplicate_disclosures,
    map_tier_label,
)

TIER_SEGMENT_MAP: Dict[str, str] = dict(TIER_LABELS)
TIER_SEGMENTS: List[str] = list(TIER_LABELS.values())


def get_active_data_mode() -> str:
    """Resolve active mode: 'parquet' (default/auto verified) or 'postgres'."""
    env_mode = os.getenv("DATA_SOURCE_MODE", "auto").strip().lower()
    try:
        sess_mode = str(st.session_state.get("data_source_mode", env_mode)).strip().lower()
    except Exception:
        sess_mode = env_mode
    if sess_mode in ("snapshot", "parquet"):
        return "parquet"
    if sess_mode == "postgres" and _postgres_reachable():
        return "postgres"
    # 'auto' prefers verified clean Parquet Snapshot when available to guarantee parity & speed
    if SNAPSHOT_DIR.exists() and (SNAPSHOT_DIR / "ratios_quarterly.parquet").exists():
        return "parquet"
    return "postgres" if _postgres_reachable() else "parquet"


@st.cache_resource(ttl=300)
def _postgres_reachable() -> bool:
    if psycopg2 is None:
        return False
    db_pass = os.getenv("DB_PASS") or os.getenv("DB_PASSWORD") or ""
    if not db_pass:
        return False
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            dbname=os.getenv("DB_NAME", "Stock_Warehouse"),
            user=os.getenv("DB_USER", "postgres"),
            password=db_pass,
            connect_timeout=2,
        )
        conn.close()
        return True
    except Exception:
        return False


def is_snapshot_mode() -> bool:
    return get_active_data_mode() == "parquet"


def get_data_source_label(quarter: str = "2026Q3") -> str:
    if is_snapshot_mode():
        return f"Parquet Snapshot · {quarter}"
    return f"PostgreSQL Live · {quarter}"


def _pg_conn():
    if psycopg2 is None:
        raise RuntimeError("psycopg2 is not installed; use Parquet Snapshot mode.")
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "Stock_Warehouse"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASS") or os.getenv("DB_PASSWORD") or "",
    )


def _read_parquet(name: str) -> pd.DataFrame:
    path = SNAPSHOT_DIR / name
    if not path.exists():
        return pd.DataFrame()
    return pd.read_parquet(path)


@st.cache_data(ttl=3600, show_spinner=False)
def load_dim_bank(mode: str = "auto") -> pd.DataFrame:
    if mode == "postgres" and _postgres_reachable():
        with _pg_conn() as conn:
            df = pd.read_sql(
                """
                SELECT bank_sk, ticker, bank_name, bank_name_en, short_name, tax_code,
                       listing_exchange, tier_group, charter_capital_vnd::float8, is_active
                FROM master_data.dim_bank
                WHERE is_active = TRUE AND bank_sk > 0
                ORDER BY tier_group ASC, charter_capital_vnd DESC
                """,
                conn,
            )
    else:
        df = _read_parquet("dim_bank.parquet")
    if not df.empty:
        df = df.copy()
        df["tier_segment"] = df["tier_group"].map(TIER_SEGMENT_MAP).fillna("TMCP Khác")
    return df


@st.cache_data(ttl=3600, show_spinner=False)
def load_ohlcv_daily(mode: str = "auto") -> pd.DataFrame:
    # Always serve unscrambled OHLCV snapshot (keyed cleanly by ticker)
    df = _read_parquet("ohlcv_daily.parquet")
    if not df.empty:
        df = df.copy()
        df["trading_date"] = pd.to_datetime(df["trading_date"])
    return df


@st.cache_data(ttl=3600, show_spinner=False)
def load_financials_quarterly(mode: str = "auto") -> pd.DataFrame:
    if mode == "postgres" and _postgres_reachable():
        with _pg_conn() as conn:
            df = pd.read_sql(
                """
                SELECT f.bank_sk, b.ticker, b.short_name, b.tier_group,
                       f.fiscal_year, f.fiscal_quarter,
                       f.total_assets::float8, f.cash_and_gold::float8, f.balances_with_sbv::float8,
                       f.loans_to_customers::float8, f.provision_for_credit_losses::float8,
                       f.total_liabilities::float8, f.deposits_from_customers::float8,
                       f.owners_equity::float8, f.charter_capital::float8,
                       f.net_interest_income::float8, f.net_fee_income::float8,
                       f.total_operating_income::float8, f.general_and_admin_expenses::float8,
                       f.provision_expense::float8, f.net_profit_before_tax::float8,
                       f.net_profit_after_tax::float8, f.net_gain_fx::float8,
                       f.net_gain_securities::float8, f.other_operating_income_residual::float8
                FROM mart_camels.fact_quarterly_financial_statements f
                JOIN master_data.dim_bank b ON f.bank_sk = b.bank_sk
                WHERE b.bank_sk > 0
                ORDER BY b.ticker, f.fiscal_year, f.fiscal_quarter
                """,
                conn,
            )
            # Reconcile IS provision if legacy table holds negative/BS sign
            opex_abs = df["general_and_admin_expenses"].abs()
            df["provision_expense"] = (
                df["total_operating_income"] - opex_abs - df["net_profit_before_tax"]
            ).clip(lower=0.0)
            return df
    return _read_parquet("financials_quarterly.parquet")


@st.cache_data(ttl=3600, show_spinner=False)
def load_ratios_quarterly(mode: str = "auto") -> pd.DataFrame:
    if mode == "postgres" and _postgres_reachable():
        with _pg_conn() as conn:
            df = pd.read_sql(
                """
                SELECT r.bank_sk, b.ticker, b.short_name, b.tier_group,
                       r.fiscal_year, r.fiscal_quarter,
                       r.pb_ratio::float8, r.pe_ratio::float8, r.roe::float8, r.roa::float8,
                       r.net_interest_margin::float8, ABS(r.cost_to_income_ratio)::float8 AS cost_to_income_ratio,
                       r.npl_ratio::float8, ABS(r.loan_loss_reserve_to_npls)::float8 AS loan_loss_reserve_to_npls,
                       r.capital_adequacy_ratio::float8, r.casa_ratio::float8,
                       r.loan_to_deposit_ratio::float8, r.ldr_simple::float8,
                       r.avg_yield_on_assets::float8, ABS(r.avg_cost_of_funds)::float8 AS avg_cost_of_funds,
                       r.credit_cost_ratio::float8, r.estimated_npl_amount::float8,
                       r.loan_growth_yoy::float8, r.deposit_growth_yoy::float8,
                       r.credit_deposit_gap::float8, r.is_car_carried_forward, r.is_c_equity_proxy,
                       r.camels_c::float8, r.camels_a::float8, r.camels_m::float8,
                       r.camels_e::float8, r.camels_l::float8, r.camels_s::float8,
                       r.camels_composite::float8, r.ols_predicted_pb::float8,
                       r.ols_residual_pct::float8, r.ols_r2_quarter::float8,
                       r.is_ols_outlier, r.ols_outlier_reason
                FROM mart_camels.fact_quarterly_banking_ratios r
                JOIN master_data.dim_bank b ON r.bank_sk = b.bank_sk
                WHERE b.bank_sk > 0
                ORDER BY b.ticker, r.fiscal_year, r.fiscal_quarter
                """,
                conn,
            )
            return df
    return _read_parquet("ratios_quarterly.parquet")


@st.cache_data(ttl=3600, show_spinner=False)
def load_macro_daily(mode: str = "auto") -> pd.DataFrame:
    df = _read_parquet("macro_daily.parquet")
    if not df.empty:
        df = df.copy()
        df["trading_date"] = pd.to_datetime(df["trading_date"])
    return df


@st.cache_data(ttl=3600, show_spinner=False)
def load_pdf_financial_notes(mode: str = "auto") -> pd.DataFrame:
    if mode == "postgres" and _postgres_reachable():
        with _pg_conn() as conn:
            df = pd.read_sql(
                """
                SELECT bank_sk, ticker, fiscal_year, fiscal_quarter, period_name, dq_status, loan_diff_pct::float8,
                       group_1_bn::float8, group_2_bn::float8, group_3_bn::float8, group_4_bn::float8, group_5_bn::float8,
                       pdf_loans_sum_bn::float8, db_gross_loans_bn::float8,
                       group_2_ratio_pct::float8, npl_pdf_ratio_pct::float8,
                       accrued_interest_bn::float8, accrued_interest_to_assets_pct::float8,
                       corporate_bonds_bn::float8, corp_bond_to_loans_pct::float8,
                       real_estate_loans_bn::float8, re_lending_ratio_pct::float8,
                       car_consolidated_pct::float8, car_tier1_pct::float8, car_source_period,
                       auditor_firm, auditor_opinion, emphasis_summary, auditor_source_period,
                       lnst_yoy_direction, lnst_change_pct::float8,
                       lnst_variance_reasons::text AS lnst_variance_reasons_json,
                       citations::text AS citations_json,
                       source_pdf_url, auditor_pdf_url, explanation_pdf_url, model_used,
                       effective_period, effective_dq_status,
                       effective_group_2_ratio_pct::float8, effective_npl_pdf_ratio_pct::float8,
                       effective_accrued_interest_to_assets_pct::float8,
                       effective_corp_bond_to_loans_pct::float8, corp_bond_source_period,
                       effective_re_lending_ratio_pct::float8, re_lending_source_period,
                       h1_corp_bond_to_loans_pct::float8, h1_re_lending_ratio_pct::float8
                FROM mart_camels.fact_pdf_financial_notes
                ORDER BY ticker, fiscal_year, fiscal_quarter
                """,
                conn,
            )
            return df
    df = _read_parquet("pdf_financial_notes.parquet")
    if not df.empty and {"fiscal_year", "fiscal_quarter"}.issubset(df.columns):
        df = df.sort_values(["ticker", "fiscal_year", "fiscal_quarter"]).reset_index(drop=True)
    return df


@st.cache_data(ttl=1800, show_spinner=False)
def get_latest_pb_date_str(mode: str = "auto") -> str:
    """Return latest dynamic P/B valuation date formatted as DD/MM/YYYY."""
    try:
        ratios = load_ratios_quarterly(mode)
        if not ratios.empty and "pb_as_of_date" in ratios.columns:
            dts = pd.to_datetime(ratios["pb_as_of_date"], errors="coerce").dropna()
            if not dts.empty:
                return dts.max().strftime("%d/%m/%Y")
    except Exception:
        pass
    try:
        ohlcv = load_ohlcv_daily(mode)
        if not ohlcv.empty:
            return pd.to_datetime(ohlcv["trading_date"]).max().strftime("%d/%m/%Y")
    except Exception:
        pass
    return "11/11/2026"


@st.cache_data(ttl=3600, show_spinner=False)
def load_periodic_market_summary(mode: str = "auto") -> pd.DataFrame:
    if mode == "postgres" and _postgres_reachable():
        with _pg_conn() as conn:
            df = pd.read_sql("SELECT * FROM mart_technical.fact_periodic_market_summary ORDER BY ticker, timeframe, period_end", conn)
    else:
        df = _read_parquet("periodic_market_summary.parquet")
    if not df.empty:
        df = df.copy()
        df["period_start"] = pd.to_datetime(df["period_start"])
        df["period_end"] = pd.to_datetime(df["period_end"])
    return df


@st.cache_data(ttl=300, show_spinner=False)
def load_session_pulse() -> Dict[str, Any]:
    """Read midday/EOD session pulse overlay from data_snapshot/session_pulse.json."""
    p = SNAPSHOT_DIR / "session_pulse.json"
    if not p.exists():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


@st.cache_data(ttl=300, show_spinner=False)
def load_bank_momentum_snapshot(mode: str = "auto") -> pd.DataFrame:
    df = _read_parquet("bank_momentum_snapshot.parquet")
    dim = load_dim_bank(mode)
    if not df.empty and not dim.empty:
        df = df.merge(dim[["ticker", "tier_segment"]], on="ticker", how="left")
    if df.empty:
        return df

    df = df.copy()
    df["is_provisional_session"] = False
    sp = load_session_pulse()
    sp_banks = sp.get("banks") or {}
    if sp.get("is_provisional") is True and isinstance(sp_banks, dict) and sp_banks:
        sp_dt = pd.to_datetime(sp.get("trading_date"), errors="coerce")
        cur_max_dt = pd.to_datetime(df["trading_date"], errors="coerce").max()
        if pd.notna(sp_dt) and (pd.isna(cur_max_dt) or sp_dt >= cur_max_dt):
            avg20_map: Dict[str, float] = {}
            ohlcv = load_ohlcv_daily(mode)
            if not ohlcv.empty and "avg_volume_20d" in ohlcv.columns:
                latest_ohlcv = ohlcv.sort_values("trading_date").groupby("ticker").tail(1)
                for _, orow in latest_ohlcv.iterrows():
                    avg_v = _safe_float(orow.get("avg_volume_20d"))
                    if avg_v and avg_v > 0:
                        avg20_map[str(orow["ticker"]).upper()] = avg_v

            for idx, row in df.iterrows():
                tk = str(row["ticker"]).upper()
                b_info = sp_banks.get(tk)
                if not b_info:
                    continue
                px = _safe_float(b_info.get("close_price"))
                ret = _safe_float(b_info.get("ret_1d_pct"))
                vol = _safe_float(b_info.get("volume"))
                if px is not None and px > 0:
                    df.at[idx, "close_price"] = px
                if ret is not None:
                    df.at[idx, "ret_1d_pct"] = ret
                if vol is not None and tk in avg20_map and avg20_map[tk] > 0:
                    df.at[idx, "volume_surge_ratio"] = round(vol / avg20_map[tk], 2)
                df.at[idx, "trading_date"] = str(sp.get("trading_date"))[:10]
                df.at[idx, "is_provisional_session"] = True
    return df


@st.cache_data(ttl=3600, show_spinner=False)
def load_corporate_events() -> pd.DataFrame:
    return _read_parquet("corporate_events.parquet")


@st.cache_data(ttl=3600, show_spinner=False)
def load_disclosures_feed() -> pd.DataFrame:
    return deduplicate_disclosures(_read_parquet("disclosures_feed.parquet"))


@st.cache_data(ttl=3600, show_spinner=False)
def load_data_coverage_audit() -> pd.DataFrame:
    return _read_parquet("data_coverage_audit.parquet")


@st.cache_data(ttl=3600, show_spinner=False)
def load_meta_catalog(mode: str = "auto") -> pd.DataFrame:
    if mode == "postgres" and _postgres_reachable():
        with _pg_conn() as conn:
            return pd.read_sql(
                "SELECT schema_name, table_name, column_name, data_type, business_definition, is_primary_key, is_nullable, source_layer, updated_at FROM metadata.data_catalog ORDER BY schema_name, table_name, column_name",
                conn,
            )
    return _read_parquet("meta_catalog.parquet")


@st.cache_data(ttl=3600, show_spinner=False)
def load_ops_pipeline_runs(mode: str = "auto") -> pd.DataFrame:
    if mode == "postgres" and _postgres_reachable():
        with _pg_conn() as conn:
            return pd.read_sql(
                "SELECT run_id, job_name, trigger_type, source_dataset, records_ingested, records_validated, records_published, validation_status, status, duration_seconds::float8, started_at, finished_at FROM ops.pipeline_runs ORDER BY started_at DESC LIMIT 50",
                conn,
            )
    return _read_parquet("ops_pipeline_runs.parquet")


@st.cache_data(ttl=3600, show_spinner=False)
def load_dq_audit_log(mode: str = "auto") -> pd.DataFrame:
    if mode == "postgres" and _postgres_reachable():
        with _pg_conn() as conn:
            return pd.read_sql(
                "SELECT check_id, batch_id, gateway_level, rule_code, rule_description, records_tested, records_passed, records_failed, check_status, checked_at FROM metadata.data_quality_log ORDER BY checked_at DESC",
                conn,
            )
    return _read_parquet("dq_audit_log.parquet")


@st.cache_data(ttl=3600, show_spinner=False)
def load_dq1_ohlcv_quarantine() -> pd.DataFrame:
    return _read_parquet("dq1_ohlcv_quarantine.parquet")


@st.cache_data(ttl=300, show_spinner=False)
def load_news_articles_hub() -> pd.DataFrame:
    df = _read_parquet("news_articles_hub.parquet")
    if df.empty:
        disc = load_disclosures_feed()
        if disc.empty:
            return disc
        return pd.DataFrame(
            {
                "public_date": disc["full_date"].astype(str).str.slice(0, 10),
                "ticker": disc["ticker"],
                "short_name": disc["short_name"],
                "tier_group": disc["tier_group"],
                "source_name": disc["source_type"],
                "source_url": disc["source_url"],
                "title": disc["title"],
                "short_content": "",
                "image_url": "",
                "category_name": disc["category_name"],
                "attachment_pdf_url": disc["attachment_pdf_url"],
                "has_attachment_pdf": disc["has_attachment_pdf"],
                "is_official_disclosure": disc["is_official_disclosure"],
                "stream_type": np.where(disc["is_official_disclosure"] == True, "disclosure", "press"),
            }
        )
    return df


@st.cache_data(ttl=300, show_spinner=False)
def load_macro_rss_news() -> pd.DataFrame:
    return _read_parquet("news_macro_rss.parquet")


@st.cache_data(ttl=1800, show_spinner=False)
def get_news_macro_strip(mode: str = "auto") -> Dict[str, Any]:
    """Return latest values & 1D changes for the compact macro ticker strip on the News Hub."""
    macro = load_macro_daily(mode)
    if macro.empty:
        return {}
    m = macro.sort_values("trading_date").reset_index(drop=True)
    last = m.iloc[-1]
    prev = m.iloc[-2] if len(m) >= 2 else last

    def _pair(col: str) -> Tuple[Optional[float], Optional[float]]:
        v1 = _safe_float(last.get(col))
        v0 = _safe_float(prev.get(col))
        chg = ((v1 / v0 - 1.0) * 100.0) if (v1 is not None and v0 is not None and v0 > 0) else None
        return v1, chg

    vni, vni_chg = _pair("vnindex_close")
    vnfl, vnfl_chg = _pair("vnfinlead_close")
    usd, usd_chg = _pair("usdvnd_rate")
    gold, gold_chg = _pair("gold_close")
    dxy, dxy_chg = _pair("dxy_close")
    brent, brent_chg = _pair("brent_close")
    sbv = _safe_float(last.get("sbv_refinancing_rate"))
    sbv_prev = _safe_float(prev.get("sbv_refinancing_rate"))
    sbv_bps = ((sbv - sbv_prev) * 100.0) if (sbv is not None and sbv_prev is not None) else None

    return {
        "date_str": pd.to_datetime(last["trading_date"]).strftime("%d/%m/%Y"),
        "vnindex": vni,
        "vnindex_chg": vni_chg,
        "vnfinlead": vnfl,
        "vnfinlead_chg": vnfl_chg,
        "sbv": sbv,
        "sbv_bps": sbv_bps,
        "usdvnd": usd,
        "usdvnd_chg": usd_chg,
        "gold": gold,
        "gold_chg": gold_chg,
        "dxy": dxy,
        "dxy_chg": dxy_chg,
        "brent": brent,
        "brent_chg": brent_chg,
    }


@st.cache_data(ttl=3600, show_spinner=False)
def load_shareholders() -> pd.DataFrame:
    return _read_parquet("shareholders.parquet")


@st.cache_data(ttl=3600, show_spinner=False)
def load_officers() -> pd.DataFrame:
    return _read_parquet("officers.parquet")


@st.cache_data(ttl=3600, show_spinner=False)
def load_subsidiaries() -> pd.DataFrame:
    return _read_parquet("subsidiaries.parquet")


def parse_quarter_str(quarter_str: str) -> Tuple[int, int]:
    parts = quarter_str.strip().upper().split("Q")
    return int(parts[0]), int(parts[1])


@st.cache_data(ttl=3600, show_spinner=False)
def get_available_quarters(mode: str = "auto") -> List[str]:
    df = load_ratios_quarterly(mode)
    if df.empty:
        return ["2026Q3"]
    q = (
        df[["fiscal_year", "fiscal_quarter"]]
        .drop_duplicates()
        .sort_values(["fiscal_year", "fiscal_quarter"], ascending=[False, False])
    )
    return [f"{int(r.fiscal_year)}Q{int(r.fiscal_quarter)}" for r in q.itertuples(index=False)]


def _shift_quarter(year: int, quarter: int, offset_q: int) -> Tuple[int, int]:
    total = year * 4 + (quarter - 1) + offset_q
    return total // 4, (total % 4) + 1


@st.cache_data(ttl=3600, show_spinner=False)
def get_quarter_panel(quarter_str: str, mode: str = "auto") -> pd.DataFrame:
    """
    Build complete cross-sectional bank panel for a target quarter:
    ratios + financials + dim_bank (tier_segment) + momentum + 2026 PDF notes + QoQ/YoY deltas.
    """
    yr, qtr = parse_quarter_str(quarter_str)
    prev_yr, prev_qtr = _shift_quarter(yr, qtr, -1)
    yoy_yr, yoy_qtr = _shift_quarter(yr, qtr, -4)

    dim = load_dim_bank(mode)
    ratios = load_ratios_quarterly(mode)
    fs = load_financials_quarterly(mode)
    mom = load_bank_momentum_snapshot(mode)
    pdf = load_pdf_financial_notes(mode)

    r_cur = ratios[(ratios["fiscal_year"] == yr) & (ratios["fiscal_quarter"] == qtr)].copy()
    if r_cur.empty:
        return pd.DataFrame()

    r_prev = ratios[(ratios["fiscal_year"] == prev_yr) & (ratios["fiscal_quarter"] == prev_qtr)][
        ["ticker", "roe", "net_interest_margin", "npl_ratio", "loan_loss_reserve_to_npls", "cost_to_income_ratio", "casa_ratio", "pb_ratio"]
    ].rename(
        columns={
            "roe": "prev_roe",
            "net_interest_margin": "prev_nim",
            "npl_ratio": "prev_npl",
            "loan_loss_reserve_to_npls": "prev_llr",
            "cost_to_income_ratio": "prev_cir",
            "casa_ratio": "prev_casa",
            "pb_ratio": "prev_pb",
        }
    )

    f_cur = fs[(fs["fiscal_year"] == yr) & (fs["fiscal_quarter"] == qtr)].drop(
        columns=["bank_sk", "short_name", "tier_group", "fiscal_year", "fiscal_quarter"], errors="ignore"
    )
    f_yoy = fs[(fs["fiscal_year"] == yoy_yr) & (fs["fiscal_quarter"] == yoy_qtr)][
        ["ticker", "total_assets", "net_profit_after_tax"]
    ].rename(columns={"total_assets": "yoy_total_assets", "net_profit_after_tax": "yoy_npat"})

    panel = r_cur.merge(
        dim[["ticker", "bank_name", "listing_exchange", "charter_capital_vnd", "tier_segment"]],
        on="ticker",
        how="left",
    )
    panel = panel.merge(f_cur, on="ticker", how="left")
    panel = panel.merge(r_prev, on="ticker", how="left")
    panel = panel.merge(f_yoy, on="ticker", how="left")

    if not mom.empty:
        panel = panel.merge(
            mom[["ticker", "close_price", "ret_1d_pct", "ret_1w_pct", "ret_1m_pct", "ret_3m_pct", "ret_ytd_pct", "rs_3m_vs_vnindex_pct", "volume_surge_ratio"]],
            on="ticker",
            how="left",
        )

    # Attach 20D Average Daily Trading Value (ADTV, Billion VND/session) & PPOP YoY
    adtv_df = compute_adtv_20d(load_ohlcv_daily(mode))
    if not adtv_df.empty:
        panel = panel.merge(adtv_df, on="ticker", how="left")
    else:
        panel["adtv_20d_bn"] = np.nan

    ppop_df = compute_ppop_yoy(fs, yr, qtr)
    if not ppop_df.empty:
        panel = panel.merge(ppop_df, on="ticker", how="left")
    else:
        panel["ppop_bn"] = np.nan
        panel["ppop_yoy_pct"] = np.nan

    panel["tier_label"] = panel["tier_group"].apply(map_tier_label)
    panel["equity_to_assets_pct"] = panel["equity_to_assets"] * 100.0 if "equity_to_assets" in panel.columns else np.nan
    panel["loan_growth_yoy_pct"] = panel["loan_growth_yoy"] * 100.0
    panel["deposit_growth_yoy_pct"] = panel["deposit_growth_yoy"] * 100.0
    panel["credit_cost_pct"] = panel["credit_cost_ratio"] * 100.0
    panel["yield_pct"] = panel["avg_yield_on_assets"] * 100.0
    panel["cof_pct"] = panel["avg_cost_of_funds"] * 100.0
    panel["prov_to_ppop_pct"] = [
        compute_waterfall_components(r)["prov_to_ppop_pct"] for r in panel.to_dict(orient="records")
    ]

    # Attach PDF BCTC notes strictly matching (fiscal_year, fiscal_quarter) — multi-quarter safe
    if not pdf.empty and {"fiscal_year", "fiscal_quarter"}.issubset(pdf.columns):
        pdf_q = pdf[(pdf["fiscal_year"] == yr) & (pdf["fiscal_quarter"] == qtr)].copy()
        if not pdf_q.empty:
            pdf_cols = [c for c in pdf_q.columns if c not in ("bank_sk", "fiscal_year", "fiscal_quarter")]
            panel = panel.merge(pdf_q[pdf_cols].drop_duplicates(subset=["ticker"], keep="last"), on="ticker", how="left")
        else:
            for col in (
                "dq_status", "effective_dq_status", "effective_period", "effective_group_2_ratio_pct",
                "effective_npl_pdf_ratio_pct", "effective_accrued_interest_to_assets_pct",
                "effective_corp_bond_to_loans_pct", "corp_bond_source_period",
                "effective_re_lending_ratio_pct", "re_lending_source_period",
                "auditor_firm", "auditor_opinion", "source_pdf_url", "auditor_pdf_url", "explanation_pdf_url",
            ):
                panel[col] = None
    else:
        for col in (
            "dq_status", "effective_dq_status", "effective_period", "effective_group_2_ratio_pct",
            "effective_npl_pdf_ratio_pct", "effective_accrued_interest_to_assets_pct",
            "effective_corp_bond_to_loans_pct", "corp_bond_source_period",
            "effective_re_lending_ratio_pct", "re_lending_source_period",
            "auditor_firm", "auditor_opinion", "source_pdf_url", "auditor_pdf_url", "explanation_pdf_url",
        ):
            panel[col] = None

    # Normalized percentage columns (percentage points) for crisp UI display
    panel["roe_pct"] = panel["roe"] * 100.0
    panel["roa_pct"] = panel["roa"] * 100.0
    panel["nim_pct"] = panel["net_interest_margin"] * 100.0
    panel["cir_pct"] = panel["cost_to_income_ratio"] * 100.0
    panel["npl_pct"] = panel["npl_ratio"] * 100.0
    panel["llr_pct"] = panel["loan_loss_reserve_to_npls"] * 100.0
    panel["casa_pct"] = panel["casa_ratio"] * 100.0
    panel["ldr_pct"] = panel["ldr_simple"] * 100.0
    panel["car_pct"] = panel["capital_adequacy_ratio"] * 100.0

    # QoQ & YoY deltas
    panel["roe_qoq_bps"] = (panel["roe"] - panel["prev_roe"]) * 10000.0
    panel["nim_qoq_bps"] = (panel["net_interest_margin"] - panel["prev_nim"]) * 10000.0
    panel["npl_qoq_bps"] = (panel["npl_ratio"] - panel["prev_npl"]) * 10000.0
    panel["llr_qoq_pct"] = (panel["loan_loss_reserve_to_npls"] - panel["prev_llr"]) * 100.0
    panel["cir_qoq_pct"] = (panel["cost_to_income_ratio"] - panel["prev_cir"]) * 100.0
    panel["casa_qoq_bps"] = (panel["casa_ratio"] - panel["prev_casa"]) * 10000.0
    panel["assets_yoy_pct"] = np.where(
        panel["yoy_total_assets"] > 0, (panel["total_assets"] / panel["yoy_total_assets"] - 1.0) * 100.0, np.nan
    )
    panel["npat_yoy_pct"] = np.where(
        panel["yoy_npat"].abs() > 1e6, (panel["net_profit_after_tax"] - panel["yoy_npat"]) / panel["yoy_npat"].abs() * 100.0, np.nan
    )

    return panel.sort_values("roe", ascending=False).reset_index(drop=True)


@st.cache_data(ttl=300, show_spinner=False)
def get_market_pulse_summary(mode: str = "auto") -> Dict[str, Any]:
    """Compute live Market Pulse Strip metrics from latest trading session + optional midday overlay."""
    mom = load_bank_momentum_snapshot(mode)
    macro = load_macro_daily(mode).sort_values("trading_date")
    if mom.empty or macro.empty:
        return {}

    sp = load_session_pulse()
    is_prov = bool(
        sp.get("is_provisional") is True
        and "is_provisional_session" in mom.columns
        and bool(mom["is_provisional_session"].any())
    )
    session_label = str(sp.get("session_label") or ("Tạm tính 11:30" if is_prov else "Chốt ATC"))
    if not is_prov and sp.get("session_phase") == "EOD_FINAL":
        session_label = str(sp.get("session_label") or "Chốt ATC")
    elif not is_prov:
        session_label = "Chốt ATC"

    latest_px_dt = pd.to_datetime(mom["trading_date"]).max()
    m_cur = macro.iloc[-1]
    m_prev = macro.iloc[-2] if len(macro) >= 2 else m_cur

    def _chg(col: str) -> float:
        cur, prv = m_cur.get(col), m_prev.get(col)
        if pd.notna(cur) and pd.notna(prv) and float(prv) > 0:
            return round((float(cur) / float(prv) - 1.0) * 100.0, 2)
        return 0.0

    # Pick 1 representative per segment (VCB, TCB, LPB fallback to highest volume surge)
    reps = []
    for tk in ("VCB", "TCB", "LPB"):
        sub = mom[mom["ticker"] == tk]
        if not sub.empty:
            r = sub.iloc[0]
            reps.append(
                {
                    "ticker": tk,
                    "close_price": _safe_float(r["close_price"], 0.0) or 0.0,
                    "ret_1d_pct": _safe_float(r.get("ret_1d_pct"), 0.0) or 0.0,
                }
            )

    rets = mom["ret_1d_pct"].fillna(0.0)
    up_cnt = int((rets > 0.05).sum())
    down_cnt = int((rets < -0.05).sum())
    flat_cnt = int(len(mom) - up_cnt - down_cnt)

    surge_df = mom.dropna(subset=["volume_surge_ratio"]).sort_values("volume_surge_ratio", ascending=False)
    top_surge = None
    if not surge_df.empty:
        s0 = surge_df.iloc[0]
        top_surge = {
            "ticker": s0["ticker"],
            "ratio": _safe_float(s0["volume_surge_ratio"], 1.0) or 1.0,
            "ret_1d_pct": _safe_float(s0.get("ret_1d_pct"), 0.0) or 0.0,
        }

    vni_val = _safe_float(sp.get("vnindex")) if (is_prov and sp.get("vnindex")) else float(m_cur["vnindex_close"])
    vni_chg = _safe_float(sp.get("vnindex_chg_pct")) if (is_prov and sp.get("vnindex_chg_pct") is not None) else _chg("vnindex_close")
    vnf_val = _safe_float(sp.get("vnfin")) if (is_prov and sp.get("vnfin")) else (_safe_float(m_cur.get("vnfin_close")))
    vnf_chg = _safe_float(sp.get("vnfin_chg_pct")) if (is_prov and sp.get("vnfin_chg_pct") is not None) else _chg("vnfin_close")

    upd_raw = str(sp.get("updated_at") or "")
    upd_hm = upd_raw[11:16] if len(upd_raw) >= 16 else ""

    return {
        "latest_date_str": latest_px_dt.strftime("%d/%m/%Y"),
        "is_provisional": is_prov,
        "session_label": session_label,
        "updated_at_str": upd_hm,
        "vnindex": float(vni_val) if vni_val is not None else float(m_cur["vnindex_close"]),
        "vnindex_chg_pct": float(vni_chg) if vni_chg is not None else 0.0,
        "vn30": float(m_cur["vn30_close"]) if pd.notna(m_cur.get("vn30_close")) else None,
        "vnfin": vnf_val,
        "vnfin_chg_pct": float(vnf_chg) if vnf_chg is not None else 0.0,
        "representatives": reps,
        "breadth": {"up": up_cnt, "flat": flat_cnt, "down": down_cnt},
        "top_surge": top_surge,
        "sbv_rate": float(m_cur["sbv_refinancing_rate"]) if pd.notna(m_cur.get("sbv_refinancing_rate")) else 4.5,
        "usdvnd": float(m_cur["usdvnd_rate"]) if pd.notna(m_cur.get("usdvnd_rate")) else 25889.0,
    }


@st.cache_data(ttl=3600, show_spinner=False)
def get_pb_history(ticker: str, mode: str = "auto") -> pd.DataFrame:
    df = load_ratios_quarterly(mode)
    sub = df[df["ticker"] == ticker.upper()].sort_values(["fiscal_year", "fiscal_quarter"]).copy()
    if sub.empty:
        return sub
    sub["quarter_label"] = sub["fiscal_year"].astype(str) + "Q" + sub["fiscal_quarter"].astype(str)
    valid_pb = sub["pb_ratio"].where(sub["pb_ratio"] > 0.1).dropna()
    if not valid_pb.empty:
        sub["p10"] = float(valid_pb.quantile(0.10))
        sub["p25"] = float(valid_pb.quantile(0.25))
        sub["p50"] = float(valid_pb.quantile(0.50))
        sub["p75"] = float(valid_pb.quantile(0.75))
        sub["p90"] = float(valid_pb.quantile(0.90))
    return sub


# ---------------------------------------------------------------------------
# P3 (Head-to-Head Comparison) & P6 (Detailed Bank Profile Drill-Through) Cached Queries
# ---------------------------------------------------------------------------
@st.cache_data(ttl=3600, show_spinner=False)
def get_rebased_price_comparison(
    tickers: Tuple[str, ...],
    window: str = "1Y",
    mode: str = "auto",
) -> Tuple[pd.DataFrame, Dict[str, Dict[str, float]]]:
    """Compute Rebased=100 cumulative price series (+ VN-Index benchmark) & Max Drawdown."""
    days_map = {"3M": 90, "6M": 180, "1Y": 365, "3Y": 1095}
    lookback = days_map.get(window, 365)

    ohlcv = load_ohlcv_daily(mode)
    macro = load_macro_daily(mode)
    if ohlcv.empty or not tickers:
        return pd.DataFrame(), {}

    max_dt = ohlcv["trading_date"].max()
    min_dt = max_dt - pd.Timedelta(days=lookback)
    sub = ohlcv[(ohlcv["ticker"].isin(list(tickers))) & (ohlcv["trading_date"] >= min_dt)].copy()
    if sub.empty:
        return pd.DataFrame(), {}

    piv = sub.pivot(index="trading_date", columns="ticker", values="close_price").sort_index()
    if not macro.empty:
        vni = macro[macro["trading_date"] >= min_dt].set_index("trading_date")["vnindex_close"].sort_index()
        piv["VNINDEX"] = vni.reindex(piv.index).ffill()

    rebased = pd.DataFrame(index=piv.index)
    stats_out: Dict[str, Dict[str, float]] = {}
    for col in piv.columns:
        s = piv[col].dropna()
        if s.empty or float(s.iloc[0]) <= 0:
            continue
        norm_s = s / float(s.iloc[0]) * 100.0
        rebased[col] = norm_s.reindex(piv.index)
        dd = (norm_s / norm_s.cummax() - 1.0) * 100.0
        stats_out[col] = {
            "latest_price": float(s.iloc[-1]),
            "cum_return_pct": round(float(norm_s.iloc[-1] - 100.0), 2),
            "max_drawdown_pct": round(float(dd.min()), 2),
        }

    return rebased.reset_index(), stats_out


@st.cache_data(ttl=3600, show_spinner=False)
def get_multi_quarter_history(
    tickers: Tuple[str, ...],
    mode: str = "auto",
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Return 35-quarter history for selected banks + sector median across 2018Q1-2026Q3."""
    ratios = load_ratios_quarterly(mode)
    if ratios.empty:
        return pd.DataFrame(), pd.DataFrame()

    df = ratios.sort_values(["fiscal_year", "fiscal_quarter"]).copy()
    df["quarter_label"] = df["fiscal_year"].astype(str) + "Q" + df["fiscal_quarter"].astype(str)
    df["roe_pct"] = df["roe"] * 100.0
    df["nim_pct"] = df["net_interest_margin"] * 100.0
    df["npl_pct"] = df["npl_ratio"] * 100.0
    df["llr_pct"] = df["loan_loss_reserve_to_npls"] * 100.0
    df["loan_growth_yoy_pct"] = df["loan_growth_yoy"] * 100.0
    df["deposit_growth_yoy_pct"] = df["deposit_growth_yoy"] * 100.0
    df["ldr_pct"] = df["ldr_simple"] * 100.0

    banks_df = df[df["ticker"].isin(list(tickers))].copy()
    med_df = (
        df.groupby(["fiscal_year", "fiscal_quarter", "quarter_label"], sort=True)[
            ["roe_pct", "nim_pct", "npl_pct", "llr_pct", "pb_ratio"]
        ]
        .median()
        .reset_index()
    )
    return banks_df, med_df


@st.cache_data(ttl=3600, show_spinner=False)
def get_bank_360_bundle(ticker: str, quarter_str: str, mode: str = "auto") -> Dict[str, Any]:
    """Assemble full detailed drill-through bundle for 1 bank (KPIs, medians, 35Q history, Waterfall, PDF, Governance)."""
    tk = ticker.upper()
    panel = get_quarter_panel(quarter_str, mode)
    row_df = panel[panel["ticker"] == tk] if not panel.empty else pd.DataFrame()
    row = row_df.iloc[0].to_dict() if not row_df.empty else {}

    medians: Dict[str, float] = {}
    if not panel.empty:
        for col in [
            "roe_pct", "pb_ratio", "npl_pct", "llr_pct", "nim_pct", "cir_pct", "casa_pct", "ldr_pct",
            "camels_c", "camels_a", "camels_m", "camels_e", "camels_l", "camels_s", "camels_composite",
            "effective_group_2_ratio_pct", "effective_accrued_interest_to_assets_pct",
            "effective_corp_bond_to_loans_pct", "effective_re_lending_ratio_pct",
        ]:
            if col in panel.columns and panel[col].notna().any():
                medians[col] = float(panel[col].median())

    hist_df, med_hist_df = get_multi_quarter_history((tk,), mode)

    # Exact non-double-counted P&L Waterfall (Billion VND)
    waterfall = compute_waterfall_components(row) if row else {}

    # Real PDF notes & citations: match target quarter if present, else fall back to latest available PDF quarter
    pdf_all = load_pdf_financial_notes(mode)
    pdf_hist = pd.DataFrame()
    pdf_row_df = pd.DataFrame()
    yr_b, qtr_b = parse_quarter_str(quarter_str)
    if not pdf_all.empty:
        pdf_hist = pdf_all[pdf_all["ticker"] == tk].sort_values(["fiscal_year", "fiscal_quarter"]).reset_index(drop=True)
        match_q = pdf_hist[(pdf_hist["fiscal_year"] == yr_b) & (pdf_hist["fiscal_quarter"] == qtr_b)]
        pdf_row_df = match_q if not match_q.empty else pdf_hist.tail(1)
    pdf_dict = pdf_row_df.iloc[0].to_dict() if not pdf_row_df.empty else {}
    citations = {}
    variance_reasons: List[str] = []
    if pdf_dict:
        raw_cit = pdf_dict.get("citations_json")
        if isinstance(raw_cit, str) and raw_cit.strip():
            try:
                citations = json.loads(raw_cit)
            except Exception:
                citations = {}
        raw_reasons = pdf_dict.get("lnst_variance_reasons_json")
        if isinstance(raw_reasons, str) and raw_reasons.strip():
            try:
                parsed = json.loads(raw_reasons)
                if isinstance(parsed, list):
                    variance_reasons = [str(x) for x in parsed]
            except Exception:
                variance_reasons = []

    sh = load_shareholders()
    of = load_officers()
    sb = load_subsidiaries()
    ev = load_corporate_events()
    gov = {
        "shareholders": sh[sh["ticker"] == tk].sort_values("ownership_pct", ascending=False).reset_index(drop=True) if not sh.empty else pd.DataFrame(),
        "officers": of[of["ticker"] == tk].sort_values("shares_quantity", ascending=False).reset_index(drop=True) if not of.empty else pd.DataFrame(),
        "subsidiaries": sb[sb["ticker"] == tk].sort_values("ownership_pct", ascending=False).reset_index(drop=True) if not sb.empty else pd.DataFrame(),
        "events": ev[ev["ticker"] == tk].sort_values("exright_date", ascending=False, na_position="last").reset_index(drop=True) if not ev.empty else pd.DataFrame(),
    }

    return {
        "ticker": tk,
        "quarter": quarter_str,
        "row": row,
        "medians": medians,
        "history": hist_df,
        "median_history": med_hist_df,
        "waterfall": waterfall,
        "pdf": pdf_dict,
        "pdf_history": pdf_hist,
        "citations": citations,
        "variance_reasons": variance_reasons,
        "governance": gov,
    }


# ---------------------------------------------------------------------------
# P4 (Market Dynamics D/W/M & Axis-Separated Macro) Cached Queries
# ---------------------------------------------------------------------------
@st.cache_data(ttl=3600, show_spinner=False)
def get_p4_price_series(
    ticker: str,
    timeframe: str = "W",
    window: str = "1Y",
    mode: str = "auto",
) -> pd.DataFrame:
    """Return OHLCV + MA20/50 + RS vs VN-Index for D, W, or M timeframe."""
    days_map = {"6M": 180, "1Y": 365, "2Y": 730, "All": 10000}
    lookback = days_map.get(window, 365)
    tk = ticker.upper()

    if timeframe == "D":
        ohlcv = load_ohlcv_daily(mode)
        macro = load_macro_daily(mode)
        if ohlcv.empty:
            return pd.DataFrame()
        sub = ohlcv[ohlcv["ticker"] == tk].sort_values("trading_date").copy()
        if not macro.empty:
            vni = macro[["trading_date", "vnindex_close"]].drop_duplicates("trading_date")
            sub = sub.merge(vni, on="trading_date", how="left")
            sub["vnindex_close"] = sub["vnindex_close"].ffill()
            sub["rs_vs_vnindex"] = np.where(
                sub["vnindex_close"] > 0, sub["close_price"] / sub["vnindex_close"] * 100.0, np.nan
            )
        else:
            sub["rs_vs_vnindex"] = np.nan
        sub = sub.rename(columns={"trading_date": "date", "return_daily_pct": "return_pct"})
    else:
        per = load_periodic_market_summary(mode)
        if per.empty:
            return pd.DataFrame()
        sub = per[(per["ticker"] == tk) & (per["timeframe"] == timeframe)].sort_values("period_end").copy()
        sub = sub.rename(columns={"period_end": "date"})

    if sub.empty:
        return sub
    max_dt = pd.to_datetime(sub["date"]).max()
    if window != "All":
        sub = sub[pd.to_datetime(sub["date"]) >= (max_dt - pd.Timedelta(days=lookback))].copy()
    return sub.reset_index(drop=True)


@st.cache_data(ttl=3600, show_spinner=False)
def get_p4_macro_context(
    ticker: str,
    window: str = "1Y",
    mode: str = "auto",
) -> pd.DataFrame:
    """Return aligned Rebased=100 stock/VNFIN/VN-Index + separated SBV (%) and USD/VND."""
    days_map = {"6M": 180, "1Y": 365, "2Y": 730, "All": 10000}
    lookback = days_map.get(window, 365)

    ohlcv = load_ohlcv_daily(mode)
    macro = load_macro_daily(mode)
    if ohlcv.empty or macro.empty:
        return pd.DataFrame()

    sub_px = ohlcv[ohlcv["ticker"] == ticker.upper()][["trading_date", "close_price"]].sort_values("trading_date")
    merged = macro.merge(sub_px, on="trading_date", how="inner").sort_values("trading_date")
    if merged.empty:
        return merged

    max_dt = merged["trading_date"].max()
    if window != "All":
        merged = merged[merged["trading_date"] >= (max_dt - pd.Timedelta(days=lookback))].copy()
    if merged.empty:
        return merged

    for src_col, out_col in [("close_price", "bank_idx"), ("vnindex_close", "vnindex_idx"), ("vnfin_close", "vnfin_idx")]:
        s = merged[src_col].dropna()
        if not s.empty and float(s.iloc[0]) > 0:
            merged[out_col] = merged[src_col] / float(s.iloc[0]) * 100.0
        else:
            merged[out_col] = np.nan
    return merged.reset_index(drop=True)


# ---------------------------------------------------------------------------
# Backward-Compatible Aliases for Existing Unit & Domain Sanity Tests
# ---------------------------------------------------------------------------
def get_sector_technical_snapshot() -> pd.DataFrame:
    mode = get_active_data_mode()
    ohlcv = load_ohlcv_daily(mode)
    latest = ohlcv.sort_values("trading_date").groupby("ticker").tail(1).reset_index(drop=True)
    return latest


def get_camels_peer_comparison(quarter: str = "2026Q3") -> pd.DataFrame:
    mode = get_active_data_mode()
    panel = get_quarter_panel(quarter, mode)
    if panel.empty:
        return panel
    return panel.assign(
        m_management_cir=panel["cir_pct"],
        a_provision_llr=panel["llr_pct"],
    )


def get_earnings_quality_breakdown(ticker: str, limit_quarters: int = 4) -> pd.DataFrame:
    mode = get_active_data_mode()
    fs = load_financials_quarterly(mode)
    sub = fs[fs["ticker"] == ticker.upper()].sort_values(["fiscal_year", "fiscal_quarter"]).tail(limit_quarters).copy()
    sub["toi"] = sub["total_operating_income"]
    sub["opex"] = sub["general_and_admin_expenses"].abs()
    sub["pbt"] = sub["net_profit_before_tax"]
    return sub


def get_macro_market_correlation(days: int = 90, ticker: str = "VCB") -> pd.DataFrame:
    mode = get_active_data_mode()
    macro = load_macro_daily(mode).sort_values("trading_date").tail(days)
    ohlcv = load_ohlcv_daily(mode)
    tk_px = ohlcv[ohlcv["ticker"] == ticker.upper()][["trading_date", "close_price", "return_daily_pct"]]
    return macro.merge(tk_px, on="trading_date", how="left")


def get_real_bctc_pdfs(ticker: str, limit: int = 5) -> pd.DataFrame:
    disc = load_disclosures_feed()
    if disc.empty:
        return disc
    sub = disc[(disc["ticker"] == ticker.upper()) & (disc["has_attachment_pdf"] == True)].head(limit)
    return sub
