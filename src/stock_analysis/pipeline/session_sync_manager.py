"""2-Session Market Sync (Midday Provisional + Official ATC EOD), Hourly News Sync & 23:00 Catch-Up Manager."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd

try:
    import vnai.beam.quota

    vnai.beam.quota.CleanErrorContext.__exit__ = lambda self, exc_type, exc_val, exc_tb: False
except Exception:
    pass

from stock_analysis.common.paths import (
    CODE_ROOT,
    DATA_SNAPSHOT_DIR,
    RUNTIME_DIR,
    setup_logger,
)
from stock_analysis.ingestion.fetch_macro_banking_rss import run_news_hub_refresh
from stock_analysis.pipeline.run_daily_pipeline import (
    BANKING_TICKERS,
    HISTORICAL_PARQUET,
    run_pipeline as run_daily_pipeline_eod,
)

logger = setup_logger("session_sync_manager", "pipeline.log")

SYNC_STATE_PATH = RUNTIME_DIR / "state" / "sync_state.json"
SESSION_PULSE_PATH = DATA_SNAPSHOT_DIR / "session_pulse.json"
OHLCV_SNAPSHOT_PATH = DATA_SNAPSHOT_DIR / "ohlcv_daily.parquet"
MACRO_SNAPSHOT_PATH = DATA_SNAPSHOT_DIR / "macro_daily.parquet"


def _atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    os.replace(tmp_path, path)


def _read_json(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _read_sync_state() -> Dict[str, Any]:
    return _read_json(SYNC_STATE_PATH)


def _write_sync_state(state: Dict[str, Any]) -> None:
    _atomic_write_json(SYNC_STATE_PATH, state)


def _last_trading_day(dt: Optional[date] = None) -> date:
    cur = dt or date.today()
    while cur.weekday() >= 5:
        cur -= timedelta(days=1)
    return cur


def _get_latest_ohlcv_date() -> Optional[date]:
    for p, col in (
        (OHLCV_SNAPSHOT_PATH, "trading_date"),
        (HISTORICAL_PARQUET, "time"),
    ):
        if p.exists():
            try:
                df = pd.read_parquet(p, columns=[col])
                mx = pd.to_datetime(df[col], errors="coerce").max()
                if pd.notna(mx):
                    return mx.date()
            except Exception:
                continue
    return None


def _is_news_stale(state: Dict[str, Any], max_age_minutes: int = 60, now_dt: Optional[datetime] = None) -> bool:
    last_iso = state.get("last_news_rss_at")
    if not last_iso:
        return True
    try:
        last_dt = datetime.fromisoformat(str(last_iso))
        now = now_dt or datetime.now()
        if last_dt.tzinfo is not None and now.tzinfo is None:
            now = now.replace(tzinfo=last_dt.tzinfo)
        return (now - last_dt).total_seconds() >= max_age_minutes * 60
    except Exception:
        return True


def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        if val is None or pd.isna(val):
            return default
        return float(val)
    except Exception:
        return default


def _safe_int(val: Any, default: int = 0) -> int:
    try:
        if val is None or pd.isna(val):
            return default
        return int(float(val))
    except Exception:
        return default


def _fetch_midday_price_board(now_dt: Optional[datetime] = None) -> Dict[str, Any]:
    """Fetch 27-bank intraday price board in 1 batch request + lightweight VNINDEX/VNFIN quote."""
    from vnstock.explorer.vci.quote import Quote as VCIQuote
    from vnstock.explorer.vci.trading import Trading as VCITrading

    now = now_dt or datetime.now()
    client = VCITrading(symbol="VCB")
    board_df = client.price_board(symbols_list=BANKING_TICKERS)

    banks: Dict[str, Dict[str, Any]] = {}
    session_dates: list[str] = []

    if board_df is not None and not board_df.empty:
        for _, row in board_df.iterrows():
            tk = str(row.get(("listing", "symbol")) or "").strip().upper()
            if not tk:
                continue
            ref_px = _safe_float(row.get(("listing", "ref_price")), 0.0)
            match_px = _safe_float(row.get(("match", "match_price")), 0.0)
            if match_px <= 0:
                match_px = ref_px
            open_px = _safe_float(row.get(("match", "open_price")), match_px) or match_px
            high_px = _safe_float(row.get(("match", "highest")), match_px) or match_px
            low_px = _safe_float(row.get(("match", "lowest")), match_px) or match_px
            vol = _safe_int(row.get(("match", "accumulated_volume")), 0)
            val = _safe_float(row.get(("match", "accumulated_value")), 0.0)
            ret_1d = round(((match_px / ref_px) - 1.0) * 100.0, 2) if ref_px > 0 else 0.0

            td_raw = str(row.get(("listing", "trading_date")) or "")[:10]
            if td_raw:
                session_dates.append(td_raw)

            banks[tk] = {
                "close_price": match_px,
                "ref_price": ref_px,
                "open_price": open_px,
                "high_price": high_px,
                "low_price": low_px,
                "volume": vol,
                "turnover_vnd": val,
                "ret_1d_pct": ret_1d,
            }

    trading_date_str = max(session_dates) if session_dates else _last_trading_day(now.date()).strftime("%Y-%m-%d")

    # Lightweight index update (2 requests) with graceful Parquet fallback
    vni_val: Optional[float] = None
    vni_chg: Optional[float] = None
    vnf_val: Optional[float] = None
    vnf_chg: Optional[float] = None
    start_q = (now.date() - timedelta(days=12)).strftime("%Y-%m-%d")
    end_q = now.date().strftime("%Y-%m-%d")

    for sym in ("VNINDEX", "VNFINLEAD"):
        try:
            q_df = VCIQuote(symbol=sym).history(start=start_q, end=end_q)
            if q_df is not None and not q_df.empty:
                q_df = q_df.sort_values("time").reset_index(drop=True)
                last_c = _safe_float(q_df.iloc[-1].get("close"))
                prev_c = _safe_float(q_df.iloc[-2].get("close")) if len(q_df) >= 2 else last_c
                chg = round(((last_c / prev_c) - 1.0) * 100.0, 2) if prev_c > 0 else 0.0
                if sym == "VNINDEX":
                    vni_val, vni_chg = last_c, chg
                else:
                    vnf_val, vnf_chg = last_c, chg
        except Exception as exc:
            logger.warning("Index midday fetch skipped for %s: %s", sym, exc)

    return {
        "session_phase": "MIDDAY_PROVISIONAL",
        "session_label": "Tạm tính phiên sáng (11:30)",
        "is_provisional": True,
        "trading_date": trading_date_str,
        "updated_at": now.isoformat(timespec="seconds"),
        "vnindex": vni_val,
        "vnindex_chg_pct": vni_chg,
        "vnfin": vnf_val,
        "vnfin_chg_pct": vnf_chg,
        "banks": banks,
    }


def _is_git_push_cooldown(
    state: Dict[str, Any],
    min_interval_minutes: int,
    now_dt: Optional[datetime] = None,
) -> bool:
    if min_interval_minutes <= 0:
        return False
    if state.get("last_git_push_status") != "SUCCESS":
        return False
    last_iso = state.get("last_git_push_at")
    if not last_iso:
        return False
    try:
        last_dt = datetime.fromisoformat(str(last_iso))
        now = now_dt or datetime.now()
        if last_dt.tzinfo is not None and now.tzinfo is None:
            now = now.replace(tzinfo=last_dt.tzinfo)
        return (now - last_dt).total_seconds() < min_interval_minutes * 60
    except Exception:
        return False


def _git_publish_snapshots(
    reason: str,
    min_interval_minutes: int = 0,
    now_dt: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Commit and push ONLY data_snapshot/ to origin/main with safe guards and cooldown."""
    now = now_dt or datetime.now()
    state = _read_sync_state()

    if _is_git_push_cooldown(state, min_interval_minutes=min_interval_minutes, now_dt=now):
        logger.info("[GIT PUBLISH] Bỏ qua (%s): chưa qua cooldown %d phút.", reason, min_interval_minutes)
        return {"status": "SKIPPED_COOLDOWN", "reason": reason}

    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0

    def _run_git(args: list[str], timeout: int = 60) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *args],
            cwd=str(CODE_ROOT),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            creationflags=creation_flags,
        )

    def _record_failure(err_msg: str) -> Dict[str, Any]:
        short_err = (err_msg or "").strip()[-400:]
        logger.warning("[GIT PUBLISH] Thất bại (%s): %s", reason, short_err)
        st = _read_sync_state()
        st["last_git_push_status"] = "FAILED"
        st["last_git_push_error"] = short_err
        st["last_git_push_reason"] = reason
        _write_sync_state(st)
        return {"status": "FAILED", "reason": reason, "error": short_err}

    try:
        branch_res = _run_git(["rev-parse", "--abbrev-ref", "HEAD"])
        if branch_res.returncode != 0:
            return _record_failure(branch_res.stderr or branch_res.stdout or "rev-parse failed")
        branch = (branch_res.stdout or "").strip()
        if branch != "main":
            logger.info("[GIT PUBLISH] Bỏ qua (%s): branch hiện tại là '%s' (không phải main).", reason, branch)
            return {"status": "SKIPPED_BRANCH", "branch": branch}

        add_res = _run_git(["add", "--", "data_snapshot/"])
        if add_res.returncode != 0:
            return _record_failure(add_res.stderr or add_res.stdout or "git add failed")

        diff_res = _run_git(["diff", "--cached", "--quiet", "--", "data_snapshot/"])
        if diff_res.returncode == 0:
            logger.info("[GIT PUBLISH] Không có thay đổi mới trong data_snapshot/ (%s).", reason)
            return {"status": "NO_CHANGES", "reason": reason}
        if diff_res.returncode != 1:
            return _record_failure(diff_res.stderr or diff_res.stdout or "git diff failed")

        commit_msg = f"chore(data): auto-sync snapshot ({reason}, {now:%Y-%m-%d %H:%M})"
        commit_res = _run_git(["commit", "--only", "data_snapshot", "-m", commit_msg])
        if commit_res.returncode != 0:
            return _record_failure(commit_res.stderr or commit_res.stdout or "git commit failed")

        push_res = _run_git(["push", "origin", "main"])
        if push_res.returncode != 0:
            return _record_failure(push_res.stderr or push_res.stdout or "git push failed")

        st = _read_sync_state()
        st["last_git_push_at"] = now.isoformat(timespec="seconds")
        st["last_git_push_status"] = "SUCCESS"
        st["last_git_push_reason"] = reason
        st.pop("last_git_push_error", None)
        _write_sync_state(st)

        logger.info("[GIT PUBLISH] Đã commit & push data_snapshot/ lên origin/main (%s).", reason)
        return {"status": "SUCCESS", "reason": reason, "pushed_at": st["last_git_push_at"]}
    except Exception as exc:
        return _record_failure(str(exc))


def run_news_hourly_sync(
    force: bool = False,
    now_dt: Optional[datetime] = None,
    publish: bool = False,
) -> Dict[str, Any]:
    """Run incremental 10-feed RSS + 27-bank news hub refresh and record timestamp."""
    now = now_dt or datetime.now()
    logger.info(">>> [HOURLY NEWS SYNC] Bắt đầu đồng bộ tin tức RSS & Hub...")
    counts = run_news_hub_refresh()
    state = _read_sync_state()
    state["last_news_rss_at"] = now.isoformat(timespec="seconds")
    state["last_news_counts"] = counts
    _write_sync_state(state)
    logger.info(">>> [HOURLY NEWS SYNC] Hoàn tất: %s", counts)
    res: Dict[str, Any] = {"status": "SUCCESS", "counts": counts, "updated_at": state["last_news_rss_at"]}
    if publish:
        res["git_publish"] = _git_publish_snapshots(reason="news", min_interval_minutes=360, now_dt=now)
    return res


def run_midday_session_sync(
    force: bool = False,
    now_dt: Optional[datetime] = None,
) -> Dict[str, Any]:
    """
    Midday provisional sync (scheduled 12:00 Mon-Fri).
    If executed after 15:05 on a trading day (missed morning, caught up in afternoon),
    automatically promotes to full EOD ATC sync instead of writing provisional data.
    """
    now = now_dt or datetime.now()
    if not force and now.weekday() >= 5:
        logger.info("[MIDDAY] Cuối tuần (%s) — bỏ qua đồng bộ phiên sáng.", now.date())
        return {"status": "SKIPPED_WEEKEND", "date": now.date().isoformat()}

    if not force and (now.hour > 15 or (now.hour == 15 and now.minute >= 5)):
        logger.info("[MIDDAY] Hiện tại %s đã qua giờ chốt ATC (15:05) — tự động nâng cấp lên EOD.", now.strftime("%H:%M"))
        return run_eod_session_sync(force=False, now_dt=now)

    logger.info(">>> [MIDDAY SYNC] Lấy bảng giá tạm tính phiên sáng cho %d ngân hàng...", len(BANKING_TICKERS))
    pulse_payload = _fetch_midday_price_board(now_dt=now)
    _atomic_write_json(SESSION_PULSE_PATH, pulse_payload)

    state = _read_sync_state()
    state["last_midday_date"] = pulse_payload["trading_date"]
    state["last_midday_at"] = pulse_payload["updated_at"]
    _write_sync_state(state)

    if _is_news_stale(state, max_age_minutes=60, now_dt=now):
        run_news_hourly_sync(now_dt=now)

    git_publish = _git_publish_snapshots(reason="midday", min_interval_minutes=180, now_dt=now)

    logger.info(
        ">>> [MIDDAY SYNC] Hoàn tất tạm tính phiên sáng: %d NH | trading_date=%s",
        len(pulse_payload.get("banks") or {}),
        pulse_payload["trading_date"],
    )
    return {
        "status": "MIDDAY_PROVISIONAL",
        "trading_date": pulse_payload["trading_date"],
        "bank_count": len(pulse_payload.get("banks") or {}),
        "git_publish": git_publish,
    }


def _rebuild_snapshots_subprocess() -> bool:
    script_path = CODE_ROOT / "scripts" / "build_cloud_snapshot.py"
    if not script_path.exists():
        return False
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(
        [str(CODE_ROOT / "src"), str(CODE_ROOT), str(CODE_ROOT / "apps")]
    )
    py_exe = sys.executable
    if os.name == "nt" and Path(py_exe).name.lower() == "pythonw.exe":
        cand = Path(py_exe).with_name("python.exe")
        if cand.exists():
            py_exe = str(cand)
    creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
    res = subprocess.run(
        [py_exe, str(script_path)],
        cwd=str(CODE_ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
        creationflags=creation_flags,
    )
    if res.returncode != 0:
        logger.warning("build_cloud_snapshot exited %s: %s", res.returncode, (res.stderr or "")[-400:])
        return False
    logger.info("[✓] Rebuilt Parquet snapshots cleanly via build_cloud_snapshot.py")
    return True


def run_eod_session_sync(
    force: bool = False,
    skip_api: bool = False,
    now_dt: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Full End-of-Day ATC sync (scheduled 15:45 Mon-Fri & used by 23:00 catch-up)."""
    now = now_dt or datetime.now()
    if not force and now.weekday() >= 5:
        latest_existing = _get_latest_ohlcv_date()
        expected = _last_trading_day(now.date())
        if latest_existing and latest_existing >= expected:
            logger.info("[EOD] Cuối tuần & dữ liệu đã đủ đến %s — bỏ qua.", expected)
            return {"status": "SKIPPED_WEEKEND", "trading_date": str(latest_existing)}

    logger.info(">>> [EOD SYNC] Chạy pipeline thị trường chính thức sau ATC...")
    pipeline_ok = False
    try:
        pipeline_ok = bool(run_daily_pipeline_eod(force=force, skip_api=skip_api))
    except Exception as exc:
        logger.warning("[EOD SYNC] Pipeline chính gặp lỗi (tiếp tục cập nhật tin tức): %s", exc)

    news_res = run_news_hourly_sync(now_dt=now)

    snapshot_ok = False
    if pipeline_ok:
        try:
            snapshot_ok = _rebuild_snapshots_subprocess()
        except Exception as exc:
            logger.warning("[EOD SYNC] Snapshot rebuild lỗi: %s", exc)

    final_dt = _get_latest_ohlcv_date() or _last_trading_day(now.date())
    final_str = final_dt.strftime("%Y-%m-%d")
    eod_pulse = {
        "session_phase": "EOD_FINAL",
        "session_label": "Chốt phiên ATC",
        "is_provisional": False,
        "trading_date": final_str,
        "updated_at": now.isoformat(timespec="seconds"),
        "banks": {},
    }
    _atomic_write_json(SESSION_PULSE_PATH, eod_pulse)

    state = _read_sync_state()
    state["last_eod_date"] = final_str
    state["last_eod_at"] = now.isoformat(timespec="seconds")
    state["last_eod_pipeline_ok"] = pipeline_ok
    state["last_eod_snapshot_ok"] = snapshot_ok
    _write_sync_state(state)

    git_publish = _git_publish_snapshots(reason=f"eod-{final_str}", min_interval_minutes=0, now_dt=now)

    logger.info(
        ">>> [EOD SYNC] Hoàn tất: trading_date=%s | pipeline_ok=%s | snapshot_ok=%s | git_publish=%s",
        final_str,
        pipeline_ok,
        snapshot_ok,
        git_publish.get("status"),
    )
    return {
        "status": "EOD_FINAL",
        "trading_date": final_str,
        "pipeline_ok": pipeline_ok,
        "snapshot_ok": snapshot_ok,
        "news": news_res,
        "git_publish": git_publish,
    }


def run_night_catchup_sync(
    force: bool = False,
    now_dt: Optional[datetime] = None,
) -> Dict[str, Any]:
    """
    23:00 Safety-Net Catch-Up:
    - Verifies whether the expected latest trading day's EOD data exists in sync_state & ohlcv_daily.
    - If missed (e.g., PC was off at 12:00 / 15:45), triggers full EOD catch-up automatically.
    - If already up-to-date, skips all market price API calls (0 requests) and only refreshes news if >60m stale.
    """
    now = now_dt or datetime.now()
    expected_eod = _last_trading_day(now.date())
    expected_str = expected_eod.strftime("%Y-%m-%d")

    state = _read_sync_state()
    state_eod = str(state.get("last_eod_date") or "")
    actual_ohlcv_dt = _get_latest_ohlcv_date()

    need_eod = (
        force
        or (actual_ohlcv_dt is None)
        or (actual_ohlcv_dt < expected_eod)
    )

    if need_eod:
        logger.info(
            ">>> [23:00 CATCH-UP] Phát hiện thiếu phiên EOD %s (actual=%s, state=%s) -> Chạy bù EOD toàn phần...",
            expected_str,
            actual_ohlcv_dt,
            state_eod or "none",
        )
        res = run_eod_session_sync(force=True, now_dt=now)
        res["catchup_triggered_eod"] = True
        return res

    # Normalize stale midday pulse if EOD data is already closed
    cur_pulse = _read_json(SESSION_PULSE_PATH)
    if cur_pulse.get("is_provisional") or cur_pulse.get("session_phase") != "EOD_FINAL":
        _atomic_write_json(
            SESSION_PULSE_PATH,
            {
                "session_phase": "EOD_FINAL",
                "session_label": "Chốt phiên ATC",
                "is_provisional": False,
                "trading_date": actual_ohlcv_dt.strftime("%Y-%m-%d"),
                "updated_at": now.isoformat(timespec="seconds"),
                "banks": {},
            },
        )

    if not state_eod or state_eod < actual_ohlcv_dt.strftime("%Y-%m-%d"):
        state["last_eod_date"] = actual_ohlcv_dt.strftime("%Y-%m-%d")
        state["last_eod_at"] = state.get("last_eod_at") or now.isoformat(timespec="seconds")

    news_refreshed = False
    if _is_news_stale(state, max_age_minutes=60, now_dt=now):
        run_news_hourly_sync(now_dt=now)
        news_refreshed = True
        state = _read_sync_state()

    git_publish: Optional[Dict[str, Any]] = None
    if news_refreshed or state.get("last_git_push_status") != "SUCCESS":
        git_publish = _git_publish_snapshots(reason="catchup", min_interval_minutes=360, now_dt=now)
        state = _read_sync_state()

    state["last_catchup_check_at"] = now.isoformat(timespec="seconds")
    state["last_catchup_status"] = "UP_TO_DATE"
    _write_sync_state(state)

    logger.info(
        ">>> [23:00 CATCH-UP] Dữ liệu giá đã đủ đến %s (0 API calls giá) · news_refreshed=%s.",
        actual_ohlcv_dt,
        news_refreshed,
    )
    return {
        "status": "UP_TO_DATE",
        "catchup_triggered_eod": False,
        "latest_ohlcv_date": actual_ohlcv_dt.strftime("%Y-%m-%d"),
        "news_refreshed": news_refreshed,
        "git_publish": git_publish,
    }
