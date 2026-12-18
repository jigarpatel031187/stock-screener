"""
9:45 AM IST Live Trade Confirmation & Money Rotation Shift Engine.

Runs strictly against yesterday's 5:00 PM Research baseline (data/trade_plan.json &
data/sector_rotation.json) WITHOUT mutating data/trades.json, data/trade_plan_prev.json,
or telegram_dispatched_market_date.

Answers two live opening-session questions at 9:45 AM IST:
  1. Trade Confirmation: Which 5 PM setups passed opening Gap (<= +2.5%), SL/GTT Guard,
     and same-time-of-day Volume Pace checks, vs which should be SKIPPED (chase) or WAITED?
     Plus live T1 / Hard-GTT / Spring-Reclaim alerts on open positions.
  2. Money Rotation Shift: Did Cap-Tier or Sector JdK RRG leadership (Quadrant, Heading,
     1D Relative Alpha, RS-Ratio delta) rotate since yesterday's 5:00 PM close?
"""

import argparse
import datetime
import json
import logging
import math
import os
import re
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import yfinance as yf

from yf_safe import init_yfinance_safe, safe_yf_download

from sector_rotation_engine import (
    CAP_INDEX_SPECS,
    SECTOR_SPECS,
    _build_equal_weight_series,
    _compute_period_returns,
    _derive_quad_and_heading,
    _normalize_series_index,
    compute_jdk_rrg_trail,
    load_sector_rotation_cache,
)
from trade_plan_agent import (
    _md_label,
    _md_safe,
    _short_sec,
    load_trade_plan_cache,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
CONFIRM_945_CACHE_PATH = os.path.join(DATA_DIR, "confirm_945.json")
DASHBOARD_URL = "https://jigarpatel031187.github.io/stock-screener/"
MAX_GAP_CHASE_PCT = 2.5
MAX_ATR_EXTENSION = 2.5


def save_confirm_945_cache(payload: dict, cache_path: str = CONFIRM_945_CACHE_PATH) -> str:
    """Writes confirm_945 payload atomically without touching EOD caches."""
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    tmp_path = cache_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    os.replace(tmp_path, cache_path)
    return cache_path


def load_confirm_945_cache(cache_path: str = CONFIRM_945_CACHE_PATH) -> Optional[dict]:
    if os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None
    return None


def _yf_batch(tickers: List[str], period: str, interval: str, chunk_size: int = 80) -> Dict[str, pd.DataFrame]:
    """Thread-safe batch OHLCV fetcher with sequential fallback on SQLite/network hiccups."""
    return safe_yf_download(
        tickers,
        period=period,
        interval=interval,
        chunk_size=chunk_size,
        min_rows=1,
        retries=3,
        retry_sleep=2.0,
    )


def _collect_synthetic_proxies(sr_cache: dict, max_per_group: int = 8) -> Tuple[Dict[str, List[str]], List[str]]:
    """Collects constituent proxies for Cap/Sector specs lacking direct Yahoo Finance tickers."""
    by_node_id = sr_cache.get("sector_constituents") or {}
    group_members: Dict[str, List[str]] = {}
    all_proxy_syms: List[str] = []

    for spec in CAP_INDEX_SPECS + SECTOR_SPECS:
        if spec.get("yf"):
            continue
        nid = spec["id"]
        syms = [f"{c['ticker']}.NS" for c in (by_node_id.get(nid) or [])[:max_per_group] if c.get("ticker")]
        if not syms and spec.get("tickers_proxy"):
            syms = list(spec["tickers_proxy"])[:max_per_group]
        if syms:
            group_members[nid] = syms
            all_proxy_syms.extend(syms)
    return group_members, sorted(set(all_proxy_syms))


def _collect_plan_symbols(trade_plan: dict) -> List[str]:
    """Gathers clean NSE tickers from 5 PM Trade Plan candidates + Open Ledger + top Watchlist Coils."""
    aud = trade_plan.get("portfolio_audit") or {}
    raw = []
    for row in trade_plan.get("common_dual") or []:
        raw.append(row.get("ticker"))
    for row in trade_plan.get("confirm_swing") or trade_plan.get("swing_queue") or []:
        raw.append(row.get("ticker"))
    for row in aud.get("open_actions") or []:
        raw.append(row.get("symbol"))
    for row in (trade_plan.get("watchlist") or [])[:12]:
        raw.append(row.get("ticker"))
    return sorted({f"{str(t).replace('.NS', '').strip()}.NS" for t in raw if t and str(t).strip() != "NSE"})


def _build_live_quote_and_pace(
    sym_ns: str,
    daily_df: Optional[pd.DataFrame],
    intra_df: Optional[pd.DataFrame],
    fallback_prev_close: float = 0.0,
    live_date: Optional[datetime.date] = None,
) -> Optional[dict]:
    """
    Combines 15-minute live morning bars + daily history to extract accurate:
      - prevClose, todayOpen, todayHigh, todayLow, liveCmp
      - gapPct, dayChgPct, volPace (apples-to-apples cumulative volume up to same HH:MM IST)
    """
    prev_close = float(fallback_prev_close or 0.0)
    today_open = 0.0
    today_high = 0.0
    today_low = 0.0
    live_cmp = 0.0
    vol_pace: Optional[float] = None
    today_cum_vol = 0

    if daily_df is not None and not daily_df.empty:
        d_norm = _normalize_series_index(daily_df["Close"])
        if live_date is not None:
            prior = d_norm[d_norm.index.date < live_date]
            if not prior.empty:
                prev_close = float(prior.iloc[-1])
        elif len(d_norm) >= 2:
            prev_close = float(d_norm.iloc[-2])

        d_idx = pd.to_datetime(daily_df.index)
        if d_idx.tz is not None:
            d_idx = d_idx.tz_localize(None)
        today_daily = daily_df[d_idx.date == live_date] if live_date else daily_df.iloc[-1:]
        if not today_daily.empty:
            today_open = float(today_daily["Open"].iloc[-1])
            today_high = float(today_daily["High"].iloc[-1])
            today_low = float(today_daily["Low"].iloc[-1])
            live_cmp = float(today_daily["Close"].iloc[-1])

    if intra_df is not None and not intra_df.empty:
        idf = intra_df.copy()
        idx = pd.to_datetime(idf.index)
        idx = idx.tz_convert("Asia/Kolkata") if idx.tz is not None else idx.tz_localize("Asia/Kolkata")
        idf.index = idx
        dates = sorted(set(idx.date))
        target_dt = live_date if (live_date in dates) else dates[-1]
        today_bars = idf[idx.date == target_dt]
        if not today_bars.empty:
            today_open = float(today_bars["Open"].iloc[0])
            today_high = float(today_bars["High"].max())
            today_low = float(today_bars["Low"].min())
            live_cmp = float(today_bars["Close"].iloc[-1])
            today_cum_vol = int(today_bars["Volume"].fillna(0).sum())

            cutoff_time = today_bars.index[-1].time()
            prior_vols = []
            for dt in dates:
                if dt >= target_dt:
                    continue
                prior_slice = idf[(idx.date == dt) & (idx.time <= cutoff_time)]
                if not prior_slice.empty:
                    v = float(prior_slice["Volume"].fillna(0).sum())
                    if v > 0:
                        prior_vols.append(v)
            if prior_vols and today_cum_vol > 0:
                avg_prior_vol = sum(prior_vols) / len(prior_vols)
                if avg_prior_vol > 0:
                    vol_pace = round(today_cum_vol / avg_prior_vol, 2)

            if prev_close <= 0:
                prev_days = [d for d in dates if d < target_dt]
                if prev_days:
                    prev_bars = idf[idx.date == prev_days[-1]]
                    if not prev_bars.empty:
                        prev_close = float(prev_bars["Close"].iloc[-1])

    if live_cmp <= 0:
        return None
    if prev_close <= 0:
        prev_close = today_open or live_cmp
    if today_open <= 0:
        today_open = live_cmp

    gap_pct = round(((today_open - prev_close) / prev_close) * 100.0, 2) if prev_close > 0 else 0.0
    day_chg_pct = round(((live_cmp - prev_close) / prev_close) * 100.0, 2) if prev_close > 0 else 0.0
    intraday_hold_pct = round(((live_cmp - today_open) / today_open) * 100.0, 2) if today_open > 0 else 0.0

    return {
        "prevClose": round(prev_close, 2),
        "todayOpen": round(today_open, 2),
        "todayHigh": round(today_high or live_cmp, 2),
        "todayLow": round(today_low or live_cmp, 2),
        "liveCmp": round(live_cmp, 2),
        "gapPct": gap_pct,
        "dayChgPct": day_chg_pct,
        "intradayHoldPct": intraday_hold_pct,
        "volPace": vol_pace,
        "todayCumVol": today_cum_vol,
    }


def evaluate_money_rotation_945(
    sr_cache: dict,
    daily_hist: Dict[str, pd.DataFrame],
    group_members: Dict[str, List[str]],
) -> dict:
    """
    Computes live Cap-Tier & Sector JdK RRG positioning and flags every Quadrant Flip,
    Compass Heading Turn (toward NE/E/N Leadership), Top Inflows & Outflows vs 5 PM close.
    """
    bench_df = daily_hist.get("^CRSLDX")
    if bench_df is None or len(bench_df) < 60:
        bench_df = daily_hist.get("^NSEI")
    bench_norm = _normalize_series_index(bench_df["Close"]) if (bench_df is not None and not bench_df.empty) else pd.Series(dtype=float)
    n50_df = daily_hist.get("^NSEI")
    vix_df = daily_hist.get("^INDIAVIX")

    n50_ret = _compute_period_returns(n50_df["Close"]) if (n50_df is not None and len(n50_df) >= 2) else {"d1": 0.0, "last": 0.0}
    bench_ret = _compute_period_returns(bench_norm, pre_normalized=True) if len(bench_norm) >= 2 else n50_ret
    vix_ret = _compute_period_returns(vix_df["Close"]) if (vix_df is not None and len(vix_df) >= 2) else {"d1": 0.0, "last": 0.0}

    prev_nodes_by_id = {n["id"]: n for n in (sr_cache.get("universe_nodes") or []) if n.get("id")}
    positive_turns = {"NE", "E", "N"}

    cap_shifts = []
    sector_shifts = []
    quad_flips = []
    heading_turns = []

    for spec in CAP_INDEX_SPECS + SECTOR_SPECS:
        nid = spec["id"]
        kind = spec.get("kind", "sector")
        prev_n = prev_nodes_by_id.get(nid, {})
        prev_quad = prev_n.get("quadrant", "")
        prev_head = prev_n.get("heading", "")
        prev_tail = prev_n.get("dailyTail") or []
        prev_x = float(prev_tail[-1]["x"]) if prev_tail else 0.0
        prev_y = float(prev_tail[-1]["y"]) if prev_tail else 0.0

        price_series = pd.Series(dtype=float)
        if spec.get("yf"):
            hdf = daily_hist.get(spec["yf"])
            if hdf is not None and len(hdf) >= 45:
                price_series = _normalize_series_index(hdf["Close"])
        if price_series.empty and nid in group_members:
            price_series = _build_equal_weight_series(group_members[nid], daily_hist)

        if price_series.empty or bench_norm.empty:
            continue

        rets = _compute_period_returns(price_series, pre_normalized=True)
        rrg = compute_jdk_rrg_trail(price_series, bench_norm, is_weekly=False, tail_len=6, pre_normalized=True)
        if not rrg:
            continue

        angle, radius, tail = rrg
        quad, heading = _derive_quad_and_heading(tail, angle)
        curr_x = float(tail[-1]["x"])
        curr_y = float(tail[-1]["y"])
        base_x = float(tail[-2]["x"]) if len(tail) >= 2 else prev_x
        base_y = float(tail[-2]["y"]) if len(tail) >= 2 else prev_y
        dx = round(curr_x - base_x, 2)
        dy = round(curr_y - base_y, 2)
        alpha_1d = round(rets["d1"] - n50_ret["d1"], 2)

        prev_bar_quad = ""
        if len(tail) >= 2:
            ang_prev = (math.degrees(math.atan2(tail[-2]["y"], tail[-2]["x"])) + 360.0) % 360.0
            prev_bar_quad = "Leading" if ang_prev < 90 else ("Improving" if ang_prev < 180 else ("Lagging" if ang_prev < 270 else "Weakening"))

        ref_quad = prev_quad or prev_bar_quad
        quad_changed = bool(ref_quad and ref_quad != quad)
        turned_bullish = bool(prev_head and prev_head not in positive_turns and heading in positive_turns and (dx > 0 or dy > 0))

        row = {
            "id": nid,
            "kind": kind,
            "group": spec["group"],
            "short": spec.get("short") or spec["group"],
            "dayChg": rets["d1"],
            "alphaVsN50": alpha_1d,
            "quadrant": quad,
            "prevQuad": ref_quad,
            "heading": heading,
            "prevHeading": prev_head,
            "x": curr_x,
            "y": curr_y,
            "dx": dx,
            "dy": dy,
            "angle": angle,
            "prevTier": prev_n.get("preExplodeTier", "NEUTRAL"),
            "prevScore": prev_n.get("preExplodeScore", 0),
            "quadFlipped": quad_changed,
            "turnedBullish": turned_bullish,
        }
        if kind == "cap":
            cap_shifts.append(row)
        else:
            sector_shifts.append(row)

        if quad_changed:
            quad_flips.append(row)
        elif turned_bullish:
            heading_turns.append(row)

    cap_sorted = sorted(cap_shifts, key=lambda r: (r["dayChg"], r["dy"] + r["dx"]), reverse=True)
    sec_sorted = sorted(sector_shifts, key=lambda r: (r["dayChg"], r["alphaVsN50"], r["dy"]), reverse=True)

    n50_node = next((c for c in cap_shifts if c["id"] == "NIFTY_50"), None)
    broad_caps = [c for c in cap_shifts if c["id"] in ("NIFTY_MID150", "NIFTY_SML250", "NIFTY_MIC250")]
    broad_avg = sum(c["dayChg"] for c in broad_caps) / len(broad_caps) if broad_caps else n50_ret["d1"]
    n50_chg = n50_node["dayChg"] if n50_node else n50_ret["d1"]

    if broad_avg - n50_chg >= 0.25:
        cap_regime = "BROADER RISK-ON (Mid/Small Leading Nifty)"
    elif n50_chg - broad_avg >= 0.25:
        cap_regime = "LARGE-CAP DEFENSIVE ROTATION"
    else:
        cap_regime = "BALANCED CAP FLOW"

    return {
        "nifty50": n50_ret,
        "nifty500": bench_ret,
        "vix": vix_ret,
        "capRegime": cap_regime,
        "capShifts": cap_sorted,
        "sectorShifts": sec_sorted,
        "topInflows": sec_sorted[:3],
        "bottomOutflows": list(reversed(sec_sorted[-3:])) if len(sec_sorted) >= 3 else sec_sorted[-3:],
        "quadFlips": quad_flips,
        "headingTurns": heading_turns,
    }


def evaluate_trade_confirmations_945(
    trade_plan: dict,
    daily_hist: Dict[str, pd.DataFrame],
    intra_hist: Dict[str, pd.DataFrame],
    rotation: dict,
    live_date: Optional[datetime.date],
) -> dict:
    """Audits planned 5 PM setups, Open Ledger rows, and Watchlist Coils against live 9:45 AM price & pace."""
    sec_by_group = {s["group"]: s for s in (rotation.get("sectorShifts") or [])}
    aud = trade_plan.get("portfolio_audit") or {}
    lookup = trade_plan.get("stock_lookup") or {}

    # 1. Deduplicated Planned Candidates (Common Dual first, then Confirm 1-2M)
    planned_pool = []
    seen_tk = set()
    for is_dual, bucket_list in [
        (True, trade_plan.get("common_dual") or []),
        (False, trade_plan.get("confirm_swing") or trade_plan.get("swing_queue") or []),
    ]:
        for t in bucket_list:
            tk = str(t.get("ticker") or "").upper()
            if not tk or tk in seen_tk:
                continue
            seen_tk.add(tk)
            planned_pool.append((is_dual, t))

    confirmed_buys = []
    skip_chases = []
    wait_pivots = []
    below_gtt = []

    for is_dual, t in planned_pool:
        tk = t["ticker"]
        sym_ns = f"{tk}.NS"
        q = _build_live_quote_and_pace(
            sym_ns, daily_hist.get(sym_ns), intra_hist.get(sym_ns),
            fallback_prev_close=float(t.get("price") or 0.0), live_date=live_date,
        )
        if not q:
            continue

        sw = t.get("swing") or {}
        entry_ref = float(sw.get("entryRef") or t.get("price") or q["prevClose"])
        soft_sl = float(sw.get("softEodSl") or entry_ref * 0.94)
        hard_sl = float(sw.get("hardGttSl") or entry_ref * 0.92)
        t1 = float(sw.get("t1_2r") or entry_ref * 1.12)
        dma20 = float(t.get("dma20") or entry_ref)
        atr14 = max(0.5, float(t.get("atr14") or entry_ref * 0.025))
        atr_ext = round((q["liveCmp"] - dma20) / atr14, 2)
        sec_info = sec_by_group.get(t.get("sector", ""), {})
        sec_chg = float(sec_info.get("dayChg") or 0.0)
        sec_quad = sec_info.get("quadrant") or ""

        vp = q["volPace"]
        vp_ok = (vp is None and q["dayChgPct"] >= 0.4) or (vp is not None and vp >= 1.05)
        entry_ext_pct = round(((q["liveCmp"] - entry_ref) / entry_ref) * 100.0, 1) if entry_ref > 0 else 0.0

        if q["gapPct"] > MAX_GAP_CHASE_PCT or entry_ext_pct > MAX_GAP_CHASE_PCT or atr_ext > MAX_ATR_EXTENSION:
            verdict = "SKIP_CHASE"
            reason = f"Gap {q['gapPct']:+.1f}% · {entry_ext_pct:+.1f}% vs Ref · {atr_ext:.1f}×ATR"
        elif q["liveCmp"] <= hard_sl or q["todayLow"] <= hard_sl:
            verdict = "BELOW_GTT"
            reason = f"Weak open / dipped <= Hard GTT ₹{hard_sl:.1f}"
        elif q["liveCmp"] >= entry_ref * 0.997 and q["liveCmp"] > soft_sl and q["dayChgPct"] >= 0.0 and q["intradayHoldPct"] >= -0.25 and vp_ok:
            verdict = "CONFIRMED_BUY"
            pace_s = f"Vol {vp}x" if vp is not None else "Price Hold"
            reason = f"Inside Buy Band · {pace_s} · {sec_quad or t.get('sectorTier', '')} ({sec_chg:+.1f}%)"
        else:
            verdict = "WAIT_PIVOT"
            reason = f"Above SL ₹{hard_sl:.1f}; awaiting pivot ₹{entry_ref:.1f}"

        item = {
            "ticker": tk,
            "sector": t.get("sector", "Equities"),
            "isCommonDual": bool(is_dual or t.get("isCommonDual")),
            "guard": t.get("guard", ""),
            "stockScore": t.get("stockScore", 0),
            "entryRef": round(entry_ref, 2),
            "hardGttSl": round(hard_sl, 1),
            "softEodSl": round(soft_sl, 1),
            "t1_2r": round(t1, 1),
            "atrExt": atr_ext,
            "entryExtPct": entry_ext_pct,
            "sectorDayChg": sec_chg,
            "sectorQuad": sec_quad,
            "verdict": verdict,
            "reason": reason,
            **q,
        }
        if verdict == "CONFIRMED_BUY":
            confirmed_buys.append(item)
        elif verdict == "SKIP_CHASE":
            skip_chases.append(item)
        elif verdict == "BELOW_GTT":
            below_gtt.append(item)
        else:
            wait_pivots.append(item)

    confirmed_buys.sort(key=lambda x: (1 if x["isCommonDual"] else 0, x.get("volPace") or 0.0, x["stockScore"]), reverse=True)

    # 2. Open Ledger, Pending GTT & Spring Reclaim Live Morning Check
    open_alerts = []
    open_holds = []
    for a in aud.get("open_actions") or []:
        sym = a["symbol"]
        sym_ns = f"{sym}.NS"
        q = _build_live_quote_and_pace(
            sym_ns, daily_hist.get(sym_ns), intra_hist.get(sym_ns),
            fallback_prev_close=float(a.get("cmp") or a.get("entry") or 0.0), live_date=live_date,
        )
        if not q:
            continue
        status = a.get("status", "")
        sl = float(a.get("sl") or 0.0)
        t1 = float(a.get("t1") or 0.0)
        entry = float(a.get("entry") or q["prevClose"])
        vp = q["volPace"]

        if status == "SPRING_RECLAIM":
            if q["liveCmp"] >= entry * 0.995 and q["dayChgPct"] >= 0.0 and (vp is None or vp >= 1.0):
                alert_code = "SPRING_TRIGGERED"
                note = f"Spring Reclaim active @ ₹{q['liveCmp']} ({q['dayChgPct']:+.1f}%)"
            elif q["liveCmp"] <= sl:
                alert_code = "SPRING_ABORT"
                note = f"Fell <= SL ₹{sl} — keep standing down"
            else:
                alert_code = "HOLD_WATCH"
                note = "Watching reclaim level"
        elif status == "PENDING_TRIGGER":
            if q["liveCmp"] >= entry and q["gapPct"] <= MAX_GAP_CHASE_PCT:
                alert_code = "PENDING_TRIGGERED"
                note = f"Crossed GTT ₹{entry} cleanly (Gap {q['gapPct']:+.1f}%)"
            elif q["gapPct"] > MAX_GAP_CHASE_PCT:
                alert_code = "PENDING_SKIP_CHASE"
                note = f"Gapped {q['gapPct']:+.1f}% above GTT ₹{entry} — skip chase"
            else:
                alert_code = "PENDING_WAITING"
                note = f"Live ₹{q['liveCmp']} vs GTT ₹{entry}"
        else:
            if t1 > 0 and q["liveCmp"] >= t1 and status == "ACTIVE":
                alert_code = "T1_BOOK_40"
                note = f"Crossed T1 ₹{t1}! Book 40% & move SL >= Entry ₹{entry}"
            elif sl > 0 and (q["liveCmp"] <= sl * 0.992 or q["todayLow"] <= sl * 0.985):
                alert_code = "GTT_RISK_ALERT"
                note = f"Trading near/below SL ₹{sl} (Low ₹{q['todayLow']})"
            elif q["dayChgPct"] >= 1.5 and (a.get("pnlR") or 0) >= 0.8:
                alert_code = "PYRAMID_HOLD"
                note = f"Strong continuation ({q['dayChgPct']:+.1f}%) — trail 10/20-EMA"
            else:
                alert_code = "HOLD_STABLE"
                note = "Respecting levels cleanly"

        row_out = {
            "symbol": sym,
            "sector": a.get("sector", "Equities"),
            "ledgerStatus": status,
            "entry": entry,
            "sl": sl,
            "t1": t1,
            "alertCode": alert_code,
            "note": note,
            **q,
        }
        if alert_code in ("T1_BOOK_40", "GTT_RISK_ALERT", "SPRING_TRIGGERED", "PENDING_TRIGGERED", "PENDING_SKIP_CHASE"):
            open_alerts.append(row_out)
        else:
            open_holds.append(row_out)

    # 3. Top Watchlist Coils showing early 9:45 AM surge
    coil_surges = []
    for w in (trade_plan.get("watchlist") or [])[:12]:
        tk = w.get("ticker")
        if not tk or tk in seen_tk:
            continue
        sym_ns = f"{tk}.NS"
        q = _build_live_quote_and_pace(
            sym_ns, daily_hist.get(sym_ns), intra_hist.get(sym_ns),
            fallback_prev_close=float(w.get("price") or 0.0), live_date=live_date,
        )
        if not q:
            continue
        vp = q["volPace"] or 0.0
        if q["dayChgPct"] >= 1.25 and q["gapPct"] <= MAX_GAP_CHASE_PCT and (vp >= 1.35 or q["dayChgPct"] >= 2.2):
            sw = (lookup.get(tk) or w).get("swing") or {}
            coil_surges.append({
                "ticker": tk,
                "sector": w.get("sector", "Equities"),
                "stockScore": w.get("stockScore", 0),
                "hardGttSl": sw.get("hardGttSl"),
                "t1_2r": sw.get("t1_2r"),
                **q,
            })
    coil_surges.sort(key=lambda x: (x.get("volPace") or 0.0, x["dayChgPct"]), reverse=True)

    return {
        "confirmedBuys": confirmed_buys,
        "skipChases": skip_chases,
        "belowGtt": below_gtt,
        "waitPivots": wait_pivots,
        "openAlerts": open_alerts,
        "openHoldsCount": len(open_holds),
        "coilSurges": coil_surges[:5],
    }


def _detect_live_market_date(today_ist: datetime.date) -> Tuple[Optional[datetime.date], Dict[str, pd.DataFrame]]:
    """
    Determines the latest NSE trading session date using Yahoo daily + 15m intraday bars,
    falling back from ^NSEI -> ^CRSLDX -> bellwether equities if a feed glitches.
    """
    init_yfinance_safe()
    bench_daily = safe_yf_download(["^NSEI", "^CRSLDX", "^INDIAVIX"], period="5d", interval="1d", threads=False, retries=3)

    latest_dt: Optional[datetime.date] = None
    for key in ("^NSEI", "^CRSLDX"):
        df = bench_daily.get(key)
        if df is not None and not df.empty:
            dt = _normalize_series_index(df["Close"]).index[-1].date()
            if latest_dt is None or dt > latest_dt:
                latest_dt = dt

    # At 9:45 AM IST Yahoo's daily candle can occasionally lag 1-2 mins while 15m candles already trade
    if latest_dt != today_ist:
        intra_probe = safe_yf_download(
            ["^NSEI", "RELIANCE.NS", "HDFCBANK.NS"],
            period="5d",
            interval="15m",
            threads=False,
            retries=2,
        )
        for key in ("^NSEI", "RELIANCE.NS", "HDFCBANK.NS"):
            idf = intra_probe.get(key)
            if idf is not None and not idf.empty:
                idx = pd.to_datetime(idf.index)
                idx = idx.tz_convert("Asia/Kolkata") if idx.tz is not None else idx.tz_localize("Asia/Kolkata")
                dt_i = idx[-1].date()
                if latest_dt is None or dt_i > latest_dt:
                    latest_dt = dt_i

    if latest_dt is None:
        bell_daily = safe_yf_download(["RELIANCE.NS", "HDFCBANK.NS", "TCS.NS"], period="5d", interval="1d", threads=False, retries=2)
        for df in bell_daily.values():
            if df is not None and not df.empty:
                dt_b = _normalize_series_index(df["Close"]).index[-1].date()
                if latest_dt is None or dt_b > latest_dt:
                    latest_dt = dt_b

    return latest_dt, bench_daily


def build_confirm_945_payload(allow_closed: bool = False) -> Tuple[Optional[dict], str]:
    """
    Runs the 9:45 AM live check against cached 5 PM Research files without altering EOD state.
    Returns (payload, status) where status is 'ok', 'market_closed', or 'fetch_failed'.
    """
    now_ist = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    trade_plan = load_trade_plan_cache() or {}
    sr_cache = load_sector_rotation_cache() or {}

    if not trade_plan or not sr_cache:
        logger.error("Missing data/trade_plan.json or data/sector_rotation.json baseline.")
        return None, "fetch_failed"

    today_ist = now_ist.date()
    latest_mkt_dt, bench_chk = _detect_live_market_date(today_ist)
    if latest_mkt_dt is None:
        logger.error("Could not load ^NSEI / market benchmark from Yahoo Finance after retries.")
        return None, "fetch_failed"

    is_live_session = (latest_mkt_dt == today_ist)
    if not is_live_session and not allow_closed:
        logger.info(f"Market closed/holiday today ({today_ist}; latest bar {latest_mkt_dt}). Skipping 9:45 AM confirmation.")
        return None, "market_closed"

    group_members, proxy_syms = _collect_synthetic_proxies(sr_cache, max_per_group=8)
    index_syms = ["^NSEI", "^CRSLDX", "^INDIAVIX"] + [s["yf"] for s in CAP_INDEX_SPECS + SECTOR_SPECS if s.get("yf")]
    plan_syms = _collect_plan_symbols(trade_plan)

    all_daily_syms = sorted(set(index_syms + proxy_syms + plan_syms))
    logger.info(f"Fetching 9:45 AM live snapshot for {len(all_daily_syms)} daily + {len(plan_syms)} 15m symbols...")
    daily_hist = _yf_batch(all_daily_syms, period="6mo", interval="1d", chunk_size=80)
    for k, v in bench_chk.items():
        if k not in daily_hist or daily_hist[k].empty:
            daily_hist[k] = v
    if not daily_hist:
        logger.error("Zero daily market series downloaded at 9:45 AM; aborting with failure.")
        return None, "fetch_failed"
    intra_hist = _yf_batch(plan_syms, period="5d", interval="15m", chunk_size=60)

    rotation = evaluate_money_rotation_945(sr_cache, daily_hist, group_members)
    trades_eval = evaluate_trade_confirmations_945(trade_plan, daily_hist, intra_hist, rotation, live_date=latest_mkt_dt)
    from astro_engine import build_astro_quant_snapshot
    astro_quant = build_astro_quant_snapshot(now_ist)

    return {
        "generated_at": now_ist.strftime("%b %d, %Y (%I:%M %p IST)"),
        "market_date": latest_mkt_dt.strftime("%Y-%m-%d"),
        "baseline_research_date": trade_plan.get("market_date") or "",
        "baseline_generated_at": trade_plan.get("generated_at") or "",
        "is_live_session": is_live_session,
        "astro_quant": astro_quant,
        "rotation": rotation,
        "confirmations": trades_eval,
    }, "ok"


def build_confirm_945_telegram(payload: dict) -> str:
    """Formats a crisp, mobile-first 9:45 AM Telegram brief with strict legacy Markdown safety."""
    rot = payload.get("rotation") or {}
    conf = payload.get("confirmations") or {}
    n50 = rot.get("nifty50") or {}
    n500 = rot.get("nifty500") or {}
    vix = rot.get("vix") or {}
    sep = "━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

    lines = [
        f"🌅 *9:45 AM TRADE CONFIRM & ROTATION*",
        f"_{_md_safe(payload.get('generated_at', 'Live'))} | vs EOD {_md_safe(payload.get('baseline_research_date', '--'))}_",
        sep,
        f"📈 *Market Open:* Nifty `{n50.get('last', 0)}` (`{n50.get('d1', 0):+.2f}%`) · N500 `{n500.get('d1', 0):+.2f}%` · VIX `{vix.get('last', 0)}` (`{vix.get('d1', 0):+.1f}%`)",
        f"🧭 *Cap Flow:* *{_md_safe(rot.get('capRegime', 'BALANCED'))}*",
        "",
    ]

    # 1. Money Rotation Shifts (Cap Tiers + Quadrant/Heading Flips + Top/Bottom Sectors)
    cap_top = rot.get("capShifts") or []
    if cap_top:
        cap_line = " | ".join(f"`{c['short']}` {c['dayChg']:+.2f}% ({c['quadrant'][:4]} {c['heading']})" for c in cap_top[:4])
        lines.append(f"◆ *Cap Tiers:* {cap_line}")

    flips = rot.get("quadFlips") or []
    turns = rot.get("headingTurns") or []
    inflows = rot.get("topInflows") or []
    outflows = rot.get("bottomOutflows") or []

    lines.append("🔄 *SECTOR MONEY ROTATION SHIFT*")
    if flips:
        for fl in flips[:4]:
            lines.append(f"  ⚡ `{_short_sec(fl['group'])}` FLIP: `{fl['prevQuad']} → {fl['quadrant']}` ({fl['heading']} · `{fl['dayChg']:+.2f}%` · ΔX `{fl['dx']:+.2f}`)")
    if turns:
        t_str = ", ".join(f"`{_short_sec(t['group'])}` ({t['prevHeading']}→{t['heading']} {t['dayChg']:+.2f}%)" for t in turns[:4])
        lines.append(f"  ↗️ *Turning Up:* {t_str}")
    if not flips and not turns:
        lines.append("  • _Zero quadrant flips since 5 PM close — rotation trend intact_")

    if inflows:
        in_str = ", ".join(f"`{_short_sec(s['group'])}` `{s['dayChg']:+.2f}%` ({s['quadrant'][:4]} {s['heading']})" for s in inflows)
        lines.append(f"  🟢 *Inflows:* {in_str}")
    if outflows:
        out_str = ", ".join(f"`{_short_sec(s['group'])}` `{s['dayChg']:+.2f}%` ({s['quadrant'][:4]})" for s in outflows)
        lines.append(f"  🔴 *Outflows:* {out_str}")
    lines.append("")

    # 2. Live Open Position Alerts (T1 Hit, Hard GTT Risk, Spring Reclaim / Pending Trigger)
    o_alerts = conf.get("openAlerts") or []
    lines.append(sep)
    if o_alerts:
        lines.append(f"🛡️ *OPEN POSITION MORNING ALERTS ({len(o_alerts)})*")
        for oa in o_alerts[:6]:
            vp_s = f" · Vol `{oa['volPace']}x`" if oa.get("volPace") else ""
            lines.append(f"▸ `{oa['symbol']}` · *{_md_label(oa['alertCode'])}* @ `₹{oa['liveCmp']}` (`{oa['dayChgPct']:+.1f}%`{vp_s})")
            lines.append(f"   _{_md_safe(oa['note'])}_")
        lines.append("")

    # 3. Confirmed Buys (From 5 PM Research Plan)
    buys = conf.get("confirmedBuys") or []
    skips = conf.get("skipChases") or []
    gtts = conf.get("belowGtt") or []
    waits = conf.get("waitPivots") or []

    lines.append(f"✅ *CONFIRMED SETUPS TO EXECUTE ({len(buys)})*")
    if not buys:
        lines.append("  • _No 5 PM picks passed opening hold + pace trigger yet — stay patient._")
    else:
        for b in buys[:6]:
            d_tag = "Dual " if b.get("isCommonDual") else ""
            vp_s = f" · Pace `{b['volPace']}x`" if b.get("volPace") is not None else ""
            lines.append(f"  ➕ `{b['ticker']}` ({_short_sec(b['sector'])} {d_tag}`{b['dayChgPct']:+.1f}%`{vp_s})")
            lines.append(f"      CMP `₹{b['liveCmp']}` (Ref `₹{b['entryRef']}`) · GTT SL `₹{b['hardGttSl']}` · T1 `₹{b['t1_2r']}`")
    lines.append("")

    # 4. Skip Chase / GTT Caution / Wait Guards
    if skips or gtts:
        if skips:
            def _skip_lbl(x):
                if x.get("gapPct", 0) > MAX_GAP_CHASE_PCT:
                    return f"`{x['ticker']}` (`{x['gapPct']:+.1f}%` gap)"
                if x.get("entryExtPct", 0) > MAX_GAP_CHASE_PCT:
                    return f"`{x['ticker']}` (`{x['entryExtPct']:+.1f}%` >Ref)"
                return f"`{x['ticker']}` (`{x.get('atrExt', 0):.1f}×ATR` ext)"
            s_str = ", ".join(_skip_lbl(x) for x in skips)
            lines.append(f"⛔ *SKIP CHASE (>2.5% Gap/Ext):* {s_str}")
        if gtts:
            g_str = ", ".join(f"`{x['ticker']}` (`₹{x['liveCmp']}`)" for x in gtts)
            lines.append(f"🛑 *WEAK / GTT WATCH:* {g_str}")
        lines.append("")

    if waits:
        w_str = ", ".join(f"`{x['ticker']}` (`₹{x['liveCmp']}/{x['entryRef']}`)" for x in waits[:12])
        extra_w = " · " + ", ".join(f"`{x['ticker']}`" for x in waits[12:]) if len(waits) > 12 else ""
        lines.append(f"⏳ *WAIT PIVOT ({len(waits)}):* {w_str}{extra_w}")

    surges = conf.get("coilSurges") or []
    if surges:
        sg_str = ", ".join(f"`{x['ticker']}` (`{x['dayChgPct']:+.1f}%` · `{x.get('volPace') or '--'}x`)" for x in surges[:5])
        lines.append(f"🔥 *WATCHLIST COIL SURGES (Non-Plan Alerts):* {sg_str}")

    lines.append(sep)
    lines.append(f"📌 _{conf.get('openHoldsCount', 0)} open trades holding cleanly · Full EOD Research runs 5:00 PM IST_")
    lines.append(f"🌐 [Open Live F5 Execution Desk]({DASHBOARD_URL})")
    return "\n".join(lines)


def _rebuild_dashboard_preserving_eod(confirm_payload: dict) -> None:
    """Re-renders docs/index.html & dashboard.html with confirm_945 embedded while leaving Track A/B & EOD Plan intact."""
    from generate_dashboard import save_dashboard
    from trade_tracker import compute_strategy_metrics, load_trade_ledger

    tp = load_trade_plan_cache() or {}
    sr = load_sector_rotation_cache() or {}
    trades = load_trade_ledger()
    metrics = compute_strategy_metrics(trades)

    docs_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs", "index.html")
    track_a, track_b, tot_scanned = [], [], 750
    if os.path.exists(docs_file):
        html_prev = open(docs_file, encoding="utf-8").read()
        m_a = re.search(r"const trackAData = (.*?);\n\s*const trackBData", html_prev, re.S)
        m_b = re.search(r"const trackBData = (.*?);\n\s*const tradesData", html_prev, re.S)
        m_tot = re.search(r"UNIVERSE:\s*(\d+)\s*STOCKS", html_prev)
        if m_a:
            track_a = json.loads(m_a.group(1))
        if m_b:
            track_b = json.loads(m_b.group(1))
        if m_tot:
            tot_scanned = int(m_tot.group(1))

    save_dashboard(
        track_a, track_b, benchmark_indices=[], total_scanned=tot_scanned,
        trades=trades, strategy_metrics=metrics, sector_rotation=sr,
        trade_plan=tp, confirm_945=confirm_payload,
    )


def main():
    parser = argparse.ArgumentParser(description="AntiGravity 9:45 AM Trade Confirmation & Money Rotation Engine")
    parser.add_argument("--allow-closed", action="store_true", help="Allow dry-run even on closed/holiday market bars")
    parser.add_argument("--no-telegram", action="store_true", help="Do not dispatch Telegram message")
    parser.add_argument("--no-save", action="store_true", help="Do not write data/confirm_945.json or rebuild HTML")
    args = parser.parse_args()

    event_name = os.environ.get("GITHUB_EVENT_NAME", "")
    today_str = (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)).date().strftime("%Y-%m-%d")
    if event_name in ("schedule", "repository_dispatch"):
        prev_c = load_confirm_945_cache() or {}
        prev_done = str(prev_c.get("telegram_dispatched_market_date") or prev_c.get("market_date") or "")
        if prev_done >= today_str:
            logger.info(
                f"Skipping duplicate 9:45 AM confirmation for {today_str} on '{event_name}' trigger (already delivered {prev_done})."
            )
            return

    payload, status = build_confirm_945_payload(allow_closed=args.allow_closed)
    if not payload:
        if status == "market_closed":
            return
        sys.exit(1)

    msg = build_confirm_945_telegram(payload)
    telegram_failed = False
    if not args.no_telegram:
        from nifty_momentum_bot import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, send_telegram_alert
        if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID:
            ok = send_telegram_alert(msg)
            if not ok:
                time.sleep(3)
                ok = send_telegram_alert(msg)
            logger.info(f"9:45 AM Telegram confirm dispatched: ok={ok}")
            if ok:
                payload["telegram_dispatched_market_date"] = payload["market_date"]
            else:
                telegram_failed = True
        else:
            logger.info("Telegram credentials not set; printing 9:45 AM brief instead.")
            print(msg)
    else:
        print(msg)

    if not args.no_save:
        save_confirm_945_cache(payload)
        _rebuild_dashboard_preserving_eod(payload)
        logger.info(f"Saved {CONFIRM_945_CACHE_PATH} and updated HTML dashboards cleanly.")

    if telegram_failed:
        logger.error("9:45 AM Telegram dispatch failed after retry.")
        sys.exit(1)


if __name__ == "__main__":
    main()
