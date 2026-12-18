"""
Trade Plan Agent Engine for AntiGravity Smart Money Dual Track Radar.

Combines:
  1. Market Regime & Cap-Tier Budget Allocator (Swing % / Core % / GTT Reserve %)
  2. Exclusive Confirm 1-2M Gate ((Stock P3 OR Track A/B P2) + Sector P2/P3, <=2/sector, max 10 active swings)
     plus Track A/B in P1 sectors flagged explicitly as 0.5R PILOT WATCH
  3. Confirm 8-12M Gate with Live Yahoo Finance Fundamentals (ROE >= 12%, Sector D/E, Valuation)
     cached with 7-day TTL (data/fundamentals_cache.json) across Stage-2 candidates (~40-65 stocks)
  4. Common in Both (Confirm 1-2M ∩ Confirm 8-12M) & Watchlist (24 Curated + Top Tight P1/P2 Coils)
  5. Asymmetric Sizing (1.25R Common+Dual+Track in Risk-On / 1.0R Confirm / 0.5R Watch)
     & Profit Pyramiding Schedule (40% Pilot / 45% +1R EMA-Retest / 15% Sector RS>100)
  6. Exit & Free-Roll Architecture: 40% T1 (+2R -> 0% Heat) / 35% T2 (+3.5R) / 25% Uncapped 20-EMA Runner
     + 18-Session Stale Time-Stop Rotation + Anti-Stop-Hunt Two-Tier SL
  7. Smart Telegram Cadence: Mon-Thu Change Diff + Rationale; Every Friday Evening Full Weekly Review
"""

import argparse
import datetime
import json
import logging
import math
import os
import re
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
TRADE_PLAN_CACHE_PATH = os.path.join(DATA_DIR, "trade_plan.json")
PREV_TRADE_PLAN_PATH = os.path.join(DATA_DIR, "trade_plan_prev.json")
FUNDAMENTALS_CACHE_PATH = os.path.join(DATA_DIR, "fundamentals_cache.json")

DEFAULT_CAPITAL_INR = 1_000_000.0
DEFAULT_SWING_RISK_PCT = 0.75
MAX_PORTFOLIO_HEAT_PCT = 4.5
MAX_SECTOR_SLOTS = 2
MAX_ACTIVE_SWINGS = 10
TIME_STOP_SESSIONS = 18
MIN_CORE_ROE = 12.0
MAX_CORE_PE = 90.0
FUND_TTL_DAYS = 7

SECTOR_ACCOUNT_ROUTER = {
    "IT": "Kritika",
    "Capital Markets": "Kritika",
    "Telecom": "Kritika",
    "Auto": "Kritika",
    "FMCG & Consumer": "Kritika",
    "Consumer Durables": "Kritika",
    "Media & Entertainment": "Kritika",
    "Textiles": "Kritika",
    "Services & Logistics": "Kritika",
    "Financials": "Vina",
    "PSU Banks": "Vina",
    "Capital Goods": "Vina",
    "Pharmaceuticals": "Vina",
    "Metals & Mining": "Vina",
    "Energy & Power": "Vina",
    "Infrastructure": "Vina",
    "Chemicals": "Vina",
    "Real Estate": "Vina",
}


def _sector_de_cap(sector_name: str, yf_sector_ind: str = "") -> Tuple[Optional[float], str]:
    """Maps sector/industry to prudent Debt-to-Equity limit (BFSI exempt)."""
    s = f"{sector_name} {yf_sector_ind}".lower()
    if any(k in s for k in ["bank", "nbfc", "financial", "insurance", "housing finance", "broking", "lending"]):
        return None, "BFSI"
    if re.search(r"\b(it|software|tech|technology|digital|internet)\b", s):
        return 0.35, "IT & Tech"
    if any(k in s for k in ["fmcg", "consumer", "food", "beverage", "retail", "media", "durable"]):
        return 0.60, "Consumer"
    if any(k in s for k in ["pharma", "health", "hospital", "biotech", "life science"]):
        return 0.60, "Healthcare"
    if any(k in s for k in ["metal", "mining", "cement", "steel", "mineral"]):
        return 1.20, "Metals & Materials"
    if any(k in s for k in ["real estate", "realty", "power", "telecom", "utility", "infra", "energy", "oil", "gas"]):
        return 1.80, "Capital Intensive"
    return 0.90, "Industrial / General"


def _round_cluster_guard(level: float) -> float:
    """Shifts stops slightly below round numbers (50 / 100 / 500 / 1000) to dodge liquidity sweeps."""
    if level <= 5.0:
        return round(level, 2)
    step = 100.0 if level >= 1500 else (50.0 if level >= 400 else 10.0)
    nearest = round(level / step) * step
    if abs(level - nearest) <= max(1.0, level * 0.0025):
        level = nearest - max(1.5, round(level * 0.0035, 1))
    return round(level, 1)


def load_fundamentals_cache(cache_path: str = FUNDAMENTALS_CACHE_PATH) -> dict:
    if os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_fundamentals_cache(cache: dict, cache_path: str = FUNDAMENTALS_CACHE_PATH) -> str:
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    tmp_path = cache_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2)
    os.replace(tmp_path, cache_path)
    return cache_path


def _evaluate_fundamental_quality(
    ticker: str,
    sector: str,
    info: dict,
) -> dict:
    """Evaluates ROE >= 12%, Sector D/E cap, and P/E / P/B valuation sanity from yfinance .info."""
    mcap = info.get("marketCap")
    mcap_cr = round(mcap / 10_000_000.0, 1) if mcap else None

    tr_pe = info.get("trailingPE")
    fw_pe = info.get("forwardPE")
    pe_raw = fw_pe if (fw_pe and fw_pe > 0) else tr_pe
    pe_val = round(float(pe_raw), 2) if (pe_raw and pe_raw > 0) else None
    pb_raw = info.get("priceToBook")
    pb_val = round(float(pb_raw), 2) if (pb_raw and pb_raw > 0) else None

    peg_val = None
    for pk in ("trailingPegRatio", "pegRatio"):
        pv = info.get(pk)
        try:
            if pv is not None and 0.0 < float(pv) < 12.0:
                peg_val = round(float(pv), 2)
                break
        except (ValueError, TypeError):
            pass
    eg_raw = info.get("earningsGrowth") or info.get("earningsQuarterlyGrowth")
    eg_pct = None
    try:
        if eg_raw is not None:
            eg_pct = round(float(eg_raw) * 100.0, 1)
            if peg_val is None and pe_val is not None and float(eg_raw) > 0.03:
                calc_peg = pe_val / (float(eg_raw) * 100.0)
                if 0.0 < calc_peg < 12.0:
                    peg_val = round(calc_peg, 2)
    except (ValueError, TypeError):
        pass
    if peg_val is None and pe_val is not None:
        try:
            tr_eps = info.get("trailingEps")
            fw_eps = info.get("forwardEps")
            if tr_eps and fw_eps and float(tr_eps) > 0 and float(fw_eps) > float(tr_eps) * 1.03:
                imp_g = ((float(fw_eps) - float(tr_eps)) / float(tr_eps)) * 100.0
                if imp_g > 3.0:
                    calc_peg = pe_val / imp_g
                    if 0.0 < calc_peg < 12.0:
                        peg_val = round(calc_peg, 2)
        except (ValueError, TypeError):
            pass

    de_raw = info.get("debtToEquity")
    de_ratio = round(float(de_raw) / 100.0, 2) if de_raw is not None else None

    roe_raw = info.get("returnOnEquity")
    book_val = info.get("bookValue")
    shares = info.get("sharesOutstanding")
    net_inc = info.get("netIncomeToCommon")
    equity = (float(book_val) * float(shares)) if (book_val and shares) else None
    if roe_raw is not None:
        roe_pct = round(float(roe_raw) * 100.0, 1)
    elif net_inc and equity and equity > 0:
        roe_pct = round((float(net_inc) / equity) * 100.0, 1)
    else:
        roe_pct = None

    max_de, sec_cat = _sector_de_cap(sector, f"{info.get('sector', '')} {info.get('industry', '')}")
    is_bfsi = (max_de is None)

    c_roe = (roe_pct is not None and roe_pct >= MIN_CORE_ROE)
    c_de = True if is_bfsi else (de_ratio is None or de_ratio <= max_de)
    if pe_val is not None:
        c_val = (0 < pe_val <= MAX_CORE_PE)
    elif is_bfsi and pb_val is not None:
        c_val = (0 < pb_val <= 6.0)
    else:
        c_val = False

    fails = []
    if not c_roe:
        fails.append(f"ROE {roe_pct if roe_pct is not None else 'N/A'}% < {MIN_CORE_ROE}%")
    if not c_de:
        fails.append(f"D/E {de_ratio} > {max_de} ({sec_cat})")
    if not c_val:
        fails.append(f"Val P/E {pe_val} P/B {pb_val} out of bounds")

    qualifies = bool(c_roe and c_de and c_val)
    summary = (
        f"ROE {roe_pct}% | D/E {'BFSI' if is_bfsi else (de_ratio if de_ratio is not None else '--')} | P/E {pe_val or pb_val or '--'}"
        + (f" | PEG {peg_val}" if peg_val is not None else "")
        if qualifies
        else "; ".join(fails)
    )
    return {
        "ticker": ticker,
        "roePct": roe_pct,
        "deRatio": de_ratio,
        "peRatio": pe_val,
        "pbRatio": pb_val,
        "pegRatio": peg_val,
        "earningsGrowthPct": eg_pct,
        "isBfsi": bool(is_bfsi),
        "mcapCr": mcap_cr,
        "qualifiesCore": qualifies,
        "fundReason": summary,
        "fundSchema": 2,
    }


def fetch_stage2_fundamentals(
    candidates: List[dict],
    cache_path: str = FUNDAMENTALS_CACHE_PATH,
    ttl_days: int = FUND_TTL_DAYS,
    max_live_fetches: int = 180,
    allow_network: bool = True,
) -> Dict[str, dict]:
    """
    Fetches & caches live Yahoo Finance fundamentals with a 7-day cache TTL
    and incremental schema v2 backfill (adds PEG & BFSI flag cleanly).
    """
    cache = load_fundamentals_cache(cache_path)
    today = (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)).date()
    today_str = today.strftime("%Y-%m-%d")

    to_fetch = []
    seen_fetch = set()
    for st in candidates:
        if len(to_fetch) >= max_live_fetches:
            break
        tk = st.get("ticker", "")
        if not tk or tk == "NSE" or tk in seen_fetch:
            continue
        seen_fetch.add(tk)
        entry = cache.get(tk)
        stale = True
        if entry and entry.get("fetched_at") and int(entry.get("fundSchema") or 0) >= 2:
            try:
                f_dt = datetime.datetime.strptime(entry["fetched_at"], "%Y-%m-%d").date()
                stale = (today - f_dt).days >= ttl_days
            except Exception:
                stale = True
        if stale:
            to_fetch.append((tk, st.get("sector", "Equities")))

    if allow_network and to_fetch:
        try:
            import yfinance as yf
            from yf_safe import init_yfinance_safe

            init_yfinance_safe()
        except Exception:
            yf = None

        if yf is not None:
            changed = False
            for tk, sec in to_fetch:
                try:
                    info = yf.Ticker(f"{tk}.NS").info or {}
                    if info:
                        ev = _evaluate_fundamental_quality(tk, sec, info)
                        ev["fetched_at"] = today_str
                        cache[tk] = ev
                        changed = True
                except Exception as e:
                    logger.debug(f"Yahoo fundamental fetch skipped for {tk}: {e}")
            if changed:
                save_fundamentals_cache(cache, cache_path)

    return cache


def compute_market_regime(tape: dict, universe_nodes: list) -> dict:
    """Derives equity risk regime and Swing/Core/GTT allocation from Breadth, VIX, and Cap Phases."""
    adv = int((tape or {}).get("adv", 0) or 0)
    dec = int((tape or {}).get("dec", 0) or 0)
    total = adv + dec
    breadth_pct = round((adv / total) * 100.0, 1) if total > 0 else 55.0
    vix = float(((tape or {}).get("vix") or {}).get("last") or 16.5)

    cap_map = {n.get("id"): n for n in (universe_nodes or []) if n.get("kind") == "cap"}
    mid_tier = (cap_map.get("NIFTY_MID150") or {}).get("preExplodeTier", "NEUTRAL")
    sml_tier = (cap_map.get("NIFTY_SML250") or {}).get("preExplodeTier", "NEUTRAL")

    if breadth_pct >= 55.0 and vix < 18.5 and (mid_tier in ("PHASE_3", "PHASE_2") or sml_tier in ("PHASE_3", "PHASE_2")):
        regime = "RISK_ON_EXPANSION"
        label = "RISK-ON EXPANSION"
        swing_pct, core_pct, gtt_pct, risk_pct = 45, 55, 25, 0.75
    elif breadth_pct < 42.0 or vix >= 21.0:
        regime = "DEFENSIVE_PRESERVATION"
        label = "DEFENSIVE PRESERVATION"
        swing_pct, core_pct, gtt_pct, risk_pct = 15, 85, 55, 0.50
    else:
        regime = "SELECTIVE_ROTATION"
        label = "SELECTIVE ROTATION"
        swing_pct, core_pct, gtt_pct, risk_pct = 30, 70, 40, 0.65

    return {
        "regime": regime,
        "label": label,
        "breadth_pct": breadth_pct,
        "adv": adv,
        "dec": dec,
        "vix": round(vix, 2),
        "midcap_tier": mid_tier,
        "smallcap_tier": sml_tier,
        "swing_budget_pct": swing_pct,
        "core_budget_pct": core_pct,
        "gtt_cash_reserve_pct": gtt_pct,
        "recommended_risk_pct": risk_pct,
        "max_heat_pct": MAX_PORTFOLIO_HEAT_PCT,
    }


def compute_sweep_proof_stops(
    price: float,
    swing_low: float,
    dma20: float,
    ema20: float,
    dma150: float,
    atr14: float,
    entry_ref: Optional[float] = None,
    shelf_low_5d: Optional[float] = None,
) -> dict:
    """
    Two-Tier Anti-Stop-Hunt Risk Geometry (Unified with Track A/B Bot):
      - softEodSl: Closing-basis 1R anchor from min(5D Shelf Low - 0.75*ATR, Entry - 1.5*ATR),
                   nudged off round clusters BEFORE clamping strictly within 4.0% - 8.0%
      - hardGttSl: Wide disaster GTT circuit breaker 0.5*ATR deeper than softEodSl
      - beTrailSl: Post-T1 Free-Roll trailing SL guaranteed >= entry_ref
      - coreStructSl: 150-DMA - 1.0*ATR for 8-12M Core compounding
    """
    cmp_val = float(price or 1.0)
    atr = float(atr14) if (atr14 and atr14 > 0) else round(cmp_val * 0.025, 1)
    ref = float(entry_ref) if (entry_ref and entry_ref > 0) else cmp_val
    d20 = float(dma20) if (dma20 and dma20 > 0) else cmp_val * 0.97
    e20 = float(ema20) if (ema20 and ema20 > 0) else d20
    d150 = float(dma150) if (dma150 and dma150 > 0) else cmp_val * 0.88
    sw_low = float(swing_low) if (swing_low and swing_low > 0) else cmp_val * 0.93
    shelf5d = float(shelf_low_5d) if (shelf_low_5d and shelf_low_5d > 0) else max(sw_low, d20 - 0.5 * atr)

    # Precision-safe rounding (2 decimals below Rs.100 so penny/low-price stocks keep exact 4%-8% band)
    nd = 2 if ref < 100.0 else 1
    scale = 10 ** nd
    min_sl_strict = math.ceil((ref * 0.92) * scale) / scale
    max_sl_strict = math.floor((ref * 0.96) * scale) / scale
    if max_sl_strict <= min_sl_strict:
        max_sl_strict = min_sl_strict

    # Apply round-cluster guard BEFORE 4%-8% clamp so Risk% NEVER overflows 8.0%
    raw_struct = min(shelf5d - (0.75 * atr), ref - (1.5 * atr))
    guarded_eod = _round_cluster_guard(raw_struct)
    soft_eod_sl = round(max(min_sl_strict, min(max_sl_strict, guarded_eod)), nd)
    if soft_eod_sl >= ref:
        soft_eod_sl = round(ref * 0.955, nd)

    unit_risk = max(0.05 if ref < 50.0 else 0.1, round(ref - soft_eod_sl, nd))
    risk_pct = round((unit_risk / ref) * 100.0, 2) if ref > 0 else 5.0

    # Disaster Intraday GTT Floor sits ~0.5*ATR deeper than Soft EOD Stop (capped at max 10%)
    hard_gtt_raw = _round_cluster_guard(soft_eod_sl - (0.5 * atr))
    hard_gtt_sl = round(max(ref * 0.90, min(soft_eod_sl * 0.992, hard_gtt_raw)), nd)

    t1_2r = round(ref + (2.0 * unit_risk), nd)
    t2_35r = round(ref + (3.5 * unit_risk), nd)
    be_trail_sl = round(max(ref * 1.002, _round_cluster_guard(max(e20 - (0.4 * atr), ref + 0.1 * atr))), nd)

    core_struct_sl = round(_round_cluster_guard(min(ref * 0.90, d150 - (1.0 * atr))), nd)
    return {
        "entryRef": round(ref, 2),
        "entryBand": f"{round(min(ref, d20), nd if ref < 100 else 0):.{nd if ref < 100 else 0}f}-{round(ref + 0.5 * atr, nd if ref < 100 else 0):.{nd if ref < 100 else 0}f}",
        "hardGttSl": hard_gtt_sl,
        "softEodSl": soft_eod_sl,
        "beTrailSl": be_trail_sl,
        "riskPerShare": unit_risk,
        "riskPct": risk_pct,
        "t1_2r": t1_2r,
        "t2_35r": t2_35r,
        "coreStructSl": core_struct_sl,
    }


_RESOLVED_LEDGER_STATUSES = frozenset({
    "T2_HIT", "RUNNER_EXITED", "T1_HIT", "RUNNER_ACTIVE",
    "STOPPED_OUT", "STOPPED_OUT_BE", "TIME_STOP_EXITED",
})
_ACTIVE_MTM_STATUSES = frozenset({"ACTIVE", "T1_HIT", "RUNNER_ACTIVE"})


def _calc_ledger_stats_block(
    closed_rows: list,
    open_rows: list,
    pending_count: int,
    expired_count: int,
    spring_count: int,
    total_count: int,
    capital: float,
    one_r_inr: float,
) -> dict:
    """Computes uniform Win Rate, Net Return, Profit Factor, Payoff Edge, Lifecycle & INR P&L."""
    wins = [r for r in closed_rows if float(r.get("pnlR") or 0.0) > 0]
    losses = [r for r in closed_rows if float(r.get("pnlR") or 0.0) <= 0]
    win_count = len(wins)
    loss_count = len(losses)
    resolved_count = len(closed_rows)
    win_rate_pct = round((win_count / resolved_count) * 100.0, 1) if resolved_count else 0.0

    gross_gains_r = round(sum(float(r.get("pnlR") or 0.0) for r in wins), 2)
    gross_losses_r = round(abs(sum(float(r.get("pnlR") or 0.0) for r in losses)), 2)
    realized_net_r = round(gross_gains_r - gross_losses_r, 2)
    profit_factor = (
        round(gross_gains_r / gross_losses_r, 2)
        if gross_losses_r > 0
        else (round(gross_gains_r, 2) if gross_gains_r > 0 else 0.0)
    )

    avg_win_pct = round(sum(float(r.get("pnlPct") or 0.0) for r in wins) / win_count, 2) if win_count else 0.0
    avg_loss_pct = round(abs(sum(float(r.get("pnlPct") or 0.0) for r in losses)) / loss_count, 2) if loss_count else 0.0
    edge_ratio_pct = round(avg_win_pct / avg_loss_pct, 2) if avg_loss_pct > 0 else (round(avg_win_pct, 2) if avg_win_pct > 0 else 1.0)

    avg_win_r = round(gross_gains_r / win_count, 2) if win_count else 0.0
    avg_loss_r = round(gross_losses_r / loss_count, 2) if loss_count else 0.0
    edge_ratio_r = round(avg_win_r / avg_loss_r, 2) if avg_loss_r > 0 else (round(avg_win_r, 2) if avg_win_r > 0 else 1.0)
    expectancy_r = round(realized_net_r / resolved_count, 2) if resolved_count else 0.0

    # Purely unrealized MTM from ACTIVE trades (avoid double-counting T1_HIT/RUNNER_ACTIVE already in closed_rows)
    open_pure = [r for r in open_rows if r.get("status") == "ACTIVE"]
    open_active_count = len(open_rows)
    open_green_count = sum(1 for r in open_rows if float(r.get("pnlR") or 0.0) > 0)
    open_mtm_r = round(sum(float(r.get("pnlR") or 0.0) for r in open_pure), 2)
    combined_net_r = round(realized_net_r + open_mtm_r, 2)

    cap_safe = max(1.0, float(capital or DEFAULT_CAPITAL_INR))
    realized_gross_win_inr = round(gross_gains_r * one_r_inr, 0)
    realized_gross_loss_inr = round(gross_losses_r * one_r_inr, 0)
    realized_pnl_inr = round(realized_net_r * one_r_inr, 0)
    open_mtm_pnl_inr = round(open_mtm_r * one_r_inr, 0)
    combined_pnl_inr = round(combined_net_r * one_r_inr, 0)

    realized_return_pct = round((realized_pnl_inr / cap_safe) * 100.0, 2)
    combined_return_pct = round((combined_pnl_inr / cap_safe) * 100.0, 2)

    lifecycle = {
        "active": sum(1 for r in open_rows if r.get("status") == "ACTIVE"),
        "t1_hit": sum(1 for r in open_rows if r.get("status") == "T1_HIT"),
        "runner_active": sum(1 for r in open_rows if r.get("status") == "RUNNER_ACTIVE"),
        "pending_trigger": pending_count,
        "spring_reclaim": spring_count,
        "t2_hit": sum(1 for r in closed_rows if r.get("status") == "T2_HIT"),
        "runner_exited": sum(1 for r in closed_rows if r.get("status") == "RUNNER_EXITED"),
        "stopped_be": sum(1 for r in closed_rows if r.get("status") == "STOPPED_OUT_BE"),
        "time_stop_exited": sum(1 for r in closed_rows if r.get("status") == "TIME_STOP_EXITED"),
        "stopped_out": sum(1 for r in closed_rows if r.get("status") == "STOPPED_OUT"),
        "expired": expired_count,
    }

    return {
        "total_signals": total_count,
        "resolved_count": resolved_count,
        "win_count": win_count,
        "loss_count": loss_count,
        "win_rate_pct": win_rate_pct,
        "gross_gains_r": gross_gains_r,
        "gross_losses_r": gross_losses_r,
        "realized_net_r": realized_net_r,
        "profit_factor": profit_factor,
        "avg_win_pct": avg_win_pct,
        "avg_loss_pct": avg_loss_pct,
        "edge_ratio_pct": edge_ratio_pct,
        "avg_win_r": avg_win_r,
        "avg_loss_r": avg_loss_r,
        "edge_ratio_r": edge_ratio_r,
        "expectancy_r": expectancy_r,
        "open_active_count": open_active_count,
        "open_green_count": open_green_count,
        "open_mtm_r": open_mtm_r,
        "combined_net_r": combined_net_r,
        "realized_return_pct": realized_return_pct,
        "combined_return_pct": combined_return_pct,
        "realized_gross_win_inr": realized_gross_win_inr,
        "realized_gross_loss_inr": realized_gross_loss_inr,
        "realized_pnl_inr": realized_pnl_inr,
        "open_mtm_pnl_inr": open_mtm_pnl_inr,
        "combined_pnl_inr": combined_pnl_inr,
        "lifecycle": lifecycle,
    }


def evaluate_open_trades(
    trades: list,
    stock_lookup: dict,
    sector_map: dict,
    capital: float = DEFAULT_CAPITAL_INR,
    risk_pct: float = DEFAULT_SWING_RISK_PCT,
) -> dict:
    """
    Audits live & historical ledger positions:
      - T1_HIT / RUNNER_ACTIVE with SL >= Entry count as Free-Roll (0% heat & frees sector/swing slot!)
      - ACTIVE held >= 18 sessions & < +0.5R while Home Sector rose -> TIME_STOP_ROTATE
      - RUNNER_ACTIVE -> trails remaining 25% uncapped on Daily/Weekly Close < 20-EMA / 50-DMA
      - Recent <= 7D stops -> Spring & Reclaim watch
      - Computes full Strategy Win Rate, Net Return, Profit Factor, Payoff Edge, Lifecycle & INR P&L
    """
    open_actions = []
    closed_actions = []
    open_symbols = set()
    active_non_freeroll_count = 0
    sector_counts: Dict[str, int] = {}
    total_open_risk_inr = 0.0
    expired_count = 0

    now_ist = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    risk_inr_per_slot = capital * (risk_pct / 100.0)

    for tr in (trades or []):
        sym = str(tr.get("symbol", "")).replace(".NS", "")
        status = tr.get("status", "")
        sector = tr.get("sector", "Equities")
        st_live = stock_lookup.get(sym, {})
        cmp_val = float(st_live.get("price") or tr.get("current_price") or tr.get("entry_price") or 0.0)
        entry_p = float(tr.get("entry_price") or cmp_val or 1.0)
        curr_sl = float(tr.get("current_sl") or tr.get("initial_sl") or 0.0)
        t1 = float(tr.get("target_1_2r") or 0.0)
        t2 = float(tr.get("target_2_3r") or 0.0)
        r_mult = float(tr.get("pnl_r") or 0.0)
        days_held = int(tr.get("days_held") or 0)
        sec_key = st_live.get("sector") or sector
        sec_node = sector_map.get(sec_key) or {}
        sec_moved_up = (float(sec_node.get("w1", 0.0)) > 0.0) or (float(sec_node.get("m1", 0.0)) > 0.0)

        if status in ("ACTIVE", "T1_HIT", "RUNNER_ACTIVE", "PENDING_TRIGGER"):
            open_symbols.add(sym)
            is_free_roll = (
                status in ("T1_HIT", "RUNNER_ACTIVE")
                and (curr_sl >= entry_p * 0.999 or bool(tr.get("free_roll")))
            )
            time_stop = False

            if not is_free_roll:
                sector_counts[sec_key] = sector_counts.get(sec_key, 0) + 1
                if status != "PENDING_TRIGGER":
                    active_non_freeroll_count += 1

            if status == "RUNNER_ACTIVE":
                ema20_val = float(tr.get("latest_ema20") or st_live.get("ema20") or cmp_val)
                dma50_val = float(tr.get("latest_dma50") or st_live.get("dma50") or 0.0)
                trail_ref = max(curr_sl, round(ema20_val, 1))
                action = "TRAIL_RUNNER_25%"
                note = f"25% Uncapped Runner (0% Heat) — hold until Close < 20-EMA ₹{ema20_val:.0f}" + (
                    f" or 50-DMA ₹{dma50_val:.0f}" if dma50_val > 0 else ""
                )
            elif status == "T1_HIT":
                if not is_free_roll:
                    total_open_risk_inr += risk_inr_per_slot * 0.25
                action = "FREE_ROLL_HOLD" if is_free_roll else "TRAIL_TO_T2"
                note = (
                    f"Free-Roll (0% Heat, Slot Freed): 40% booked @ T1; hold 35% to T2 ₹{t2:.0f}, keep 25% uncapped runner"
                    if is_free_roll
                    else f"40% booked @ T1; move SL >= ₹{entry_p:.0f} to lock Free-Roll & target T2 ₹{t2:.0f}"
                )
            elif status == "ACTIVE":
                total_open_risk_inr += risk_inr_per_slot
                if days_held >= TIME_STOP_SESSIONS and r_mult < 0.5 and sec_moved_up:
                    time_stop = True
                    action = "TIME_STOP_ROTATE"
                    note = f"Stale {days_held}d (< +0.5R while {sec_key} rose) — exit at market & rotate slot to Confirm 1-2M"
                elif t1 > 0 and cmp_val >= t1 * 0.985:
                    action = "BOOK_T1_40%"
                    note = f"Near T1 ₹{t1:.0f} — book 40% & move SL >= ₹{entry_p:.0f} (frees slot & 0% heat)"
                elif r_mult >= 1.0:
                    ema20_v = float(st_live.get("ema20") or cmp_val)
                    atr_v = float(st_live.get("atr14") or cmp_val * 0.02)
                    trail_lvl = round(max(curr_sl, ema20_v - 0.5 * atr_v), 1)
                    action = "PYRAMID_+45%_EMA"
                    note = f"+{r_mult:.2f}R — eligible for +45% add-on holding 10/20-EMA; raise SL toward ₹{trail_lvl}"
                else:
                    action = "HOLD_MONITOR_EOD"
                    note = f"Day {days_held}/{TIME_STOP_SESSIONS} | Obey 3:15 PM Closing SL < ₹{curr_sl:.1f}"
            else:
                total_open_risk_inr += risk_inr_per_slot * 0.5
                action = "ARM_BUY_GTT"
                note = f"40% Pilot Buy-Stop GTT @ ₹{entry_p:.1f} | Wide SL ₹{curr_sl:.1f} | After 9:45 AM"

            open_actions.append({
                "symbol": sym,
                "name": tr.get("name", sym),
                "track": tr.get("track", "Track B"),
                "sector": sec_key,
                "status": status,
                "action": action,
                "freeRoll": is_free_roll,
                "timeStop": time_stop,
                "daysHeld": days_held,
                "cmp": round(cmp_val, 2),
                "entry": round(entry_p, 2),
                "sl": round(curr_sl, 1),
                "t1": round(t1, 1),
                "t2": round(t2, 1),
                "pnlPct": tr.get("pnl_pct", 0.0),
                "pnlR": r_mult,
                "oneRInr": round(risk_inr_per_slot, 2),
                "pnlInr": round(r_mult * risk_inr_per_slot, 0) if status != "PENDING_TRIGGER" else 0.0,
                "sectorTier": st_live.get("sectorTier", "NEUTRAL"),
                "stockTier": st_live.get("preExplodeTier", "NEUTRAL"),
                "note": note,
            })

        elif status in _RESOLVED_LEDGER_STATUSES or status == "EXPIRED":
            if status == "EXPIRED":
                expired_count += 1
            exit_p = float(tr.get("exit_price") or cmp_val or entry_p or 0.0)
            pct_v = float(tr.get("pnl_pct") or 0.0)
            is_split_anomaly = (status in ("STOPPED_OUT", "STOPPED_OUT_BE", "TIME_STOP_EXITED") and r_mult <= -4.0)
            closed_actions.append({
                "symbol": sym,
                "name": tr.get("name", sym),
                "track": tr.get("track", "Track B"),
                "sector": sec_key,
                "status": status,
                "detectedDate": tr.get("detected_date") or tr.get("entry_date") or "",
                "exitDate": tr.get("exit_date") or "",
                "daysHeld": days_held,
                "cmp": round(cmp_val, 2),
                "entry": round(entry_p, 2),
                "sl": round(float(tr.get("initial_sl") or curr_sl or 0.0), 1),
                "exitPrice": round(exit_p, 2),
                "pnlPct": pct_v,
                "pnlR": r_mult,
                "oneRInr": round(risk_inr_per_slot, 2),
                "pnlInr": round(r_mult * risk_inr_per_slot, 0) if status != "EXPIRED" else 0.0,
                "isSplitAnomaly": is_split_anomaly,
                "sectorTier": st_live.get("sectorTier", "NEUTRAL"),
                "stockTier": st_live.get("preExplodeTier", "NEUTRAL"),
                "notes": (
                    f"Split/corporate-action price mismatch ({entry_p} -> {exit_p})"
                    if is_split_anomaly
                    else str(tr.get("notes") or "")[:140]
                ),
            })

            if status in ("STOPPED_OUT", "STOPPED_OUT_BE"):
                exit_dt_str = tr.get("exit_date") or ""
                days_since_exit = 99
                if exit_dt_str:
                    try:
                        dt_ex = datetime.datetime.strptime(exit_dt_str, "%Y-%m-%d")
                        days_since_exit = (now_ist.replace(tzinfo=None) - dt_ex).days
                    except Exception:
                        pass
                init_sl = float(tr.get("initial_sl") or curr_sl or 0.0)
                dma20 = float(st_live.get("dma20") or cmp_val)
                if days_since_exit <= 7 and cmp_val > init_sl and cmp_val >= dma20 and init_sl > 0:
                    open_actions.append({
                        "symbol": sym,
                        "name": tr.get("name", sym),
                        "track": tr.get("track", "Track B"),
                        "sector": sec_key,
                        "status": "SPRING_RECLAIM",
                        "action": "REENTRY_WATCH",
                        "freeRoll": False,
                        "timeStop": False,
                        "daysHeld": days_held,
                        "cmp": round(cmp_val, 2),
                        "entry": round(cmp_val, 2),
                        "sl": round(init_sl * 0.985, 1),
                        "t1": round(t1, 1),
                        "t2": round(t2, 1),
                        "pnlPct": 0.0,
                        "pnlR": 0.0,
                        "oneRInr": round(risk_inr_per_slot, 2),
                        "pnlInr": 0.0,
                        "sectorTier": st_live.get("sectorTier", "NEUTRAL"),
                        "stockTier": st_live.get("preExplodeTier", "NEUTRAL"),
                        "note": f"Spring & Reclaim above SL ₹{init_sl:.0f} + 20DMA — 1-shot re-entry watch",
                    })

    closed_actions.sort(key=lambda x: x.get("exitDate") or x.get("detectedDate") or "", reverse=True)
    resolved_all = [x for x in closed_actions if x.get("status") in _RESOLVED_LEDGER_STATUSES]
    resolved_clean = [x for x in resolved_all if not x.get("isSplitAnomaly")]
    anomaly_syms = sorted({x["symbol"] for x in resolved_all if x.get("isSplitAnomaly")})

    active_rows_only = [x for x in open_actions if x.get("status") in _ACTIVE_MTM_STATUSES]
    pending_count = sum(1 for x in open_actions if x.get("status") == "PENDING_TRIGGER")
    spring_count = sum(1 for x in open_actions if x.get("status") == "SPRING_RECLAIM")
    total_cnt = len(trades or [])

    raw_block = _calc_ledger_stats_block(
        resolved_all, active_rows_only, pending_count, expired_count, spring_count,
        total_cnt, capital, risk_inr_per_slot,
    )
    clean_block = _calc_ledger_stats_block(
        resolved_clean, active_rows_only, pending_count, expired_count, spring_count,
        max(0, total_cnt - len(resolved_all) + len(resolved_clean)), capital, risk_inr_per_slot,
    )

    open_heat_pct = round((total_open_risk_inr / max(1.0, capital)) * 100.0, 2)
    return {
        "open_actions": open_actions,
        "closed_actions": closed_actions,
        "open_symbols": open_symbols,
        "active_swing_count": active_non_freeroll_count,
        "sector_counts": sector_counts,
        "open_heat_pct": open_heat_pct,
        "open_heat_inr": round(total_open_risk_inr, 0),
        "ledger_stats": {
            "baseline_capital": capital,
            "baseline_risk_pct": risk_pct,
            "one_r_inr": round(risk_inr_per_slot, 2),
            "anomaly_count": len(resolved_all) - len(resolved_clean),
            "anomaly_symbols": anomaly_syms,
            "raw": raw_block,
            "clean": clean_block,
        },
    }


def _compute_sector_peer_medians(fund_cache: dict, merged_map: dict) -> Dict[str, dict]:
    """Computes real sector-level median P/E and P/B from verified Yahoo fundamental entries."""
    import statistics

    sec_pes: Dict[str, List[float]] = {}
    sec_pbs: Dict[str, List[float]] = {}
    for tk, info in (fund_cache or {}).items():
        if not isinstance(info, dict):
            continue
        sec = (merged_map.get(tk) or {}).get("sector")
        if not sec:
            continue
        pe = info.get("peRatio")
        pb = info.get("pbRatio")
        if isinstance(pe, (int, float)) and 0 < float(pe) < 120:
            sec_pes.setdefault(sec, []).append(float(pe))
        if isinstance(pb, (int, float)) and 0 < float(pb) < 25:
            sec_pbs.setdefault(sec, []).append(float(pb))

    medians: Dict[str, dict] = {}
    for sec in set(sec_pes) | set(sec_pbs):
        pes = sec_pes.get(sec, [])
        pbs = sec_pbs.get(sec, [])
        medians[sec] = {
            "peMed": round(statistics.median(pes), 1) if len(pes) >= 3 else None,
            "peCount": len(pes),
            "pbMed": round(statistics.median(pbs), 2) if len(pbs) >= 3 else None,
            "pbCount": len(pbs),
        }
    return medians


def _enrich_candidate_ticket(
    st: dict,
    curated: Optional[dict],
    signal_item: Optional[dict],
    fund_info: Optional[dict],
    capital: float,
    risk_pct: float,
    swing_slot_inr: float,
    core_slot_inr: float,
    sector_router: Optional[Dict[str, str]] = None,
    peer_stats: Optional[dict] = None,
    deliv_info: Optional[dict] = None,
    deals_info: Optional[list] = None,
    shp_info: Optional[dict] = None,
) -> dict:
    """Computes complete live ticket with 40/45/15 Swing pyramiding and Yahoo-checked Core sizing."""
    price = float(st.get("price") or (curated or {}).get("price") or 0.0)
    if price <= 0:
        return {}

    entry_ref = float((signal_item or {}).get("entry_trigger") or price)
    stops = compute_sweep_proof_stops(
        price=price,
        swing_low=st.get("swingLow") or (curated or {}).get("swingLow") or price * 0.93,
        dma20=st.get("dma20") or (curated or {}).get("dma20") or price * 0.97,
        ema20=st.get("ema20") or st.get("dma20") or price * 0.97,
        dma150=st.get("dma150") or (curated or {}).get("dma150") or price * 0.88,
        atr14=st.get("atr14") or (curated or {}).get("atr14") or price * 0.025,
        entry_ref=entry_ref,
        shelf_low_5d=st.get("shelfLow5d"),
    )

    max_risk_inr = capital * (risk_pct / 100.0)
    risk_per_share = max(1.0, stops["riskPerShare"])
    qty_by_risk = int(max_risk_inr // risk_per_share)
    qty_by_cap = int(swing_slot_inr // max(1.0, stops["entryRef"]))
    swing_shares = max(0, min(qty_by_risk, qty_by_cap))
    swing_alloc_inr = round(swing_shares * stops["entryRef"], 0)

    # User-defined 40 / 45 / 15 Pyramiding Split
    sw_t1_sh = int(round(swing_shares * 0.40))
    sw_t2_sh = int(round(swing_shares * 0.45))
    sw_t3_sh = max(0, swing_shares - sw_t1_sh - sw_t2_sh)

    # Live Yahoo Finance Quality & Sector-Relative Valuation (zero fake targets when unverified)
    sector = st.get("sector") or "Equities"
    is_bfsi = bool((fund_info or {}).get("isBfsi")) if (fund_info and "isBfsi" in fund_info) else (_sector_de_cap(sector)[0] is None)
    f_qualifies = bool((fund_info or {}).get("qualifiesCore", False))
    roe_val = (fund_info or {}).get("roePct")
    de_val = (fund_info or {}).get("deRatio")
    pe_val = (fund_info or {}).get("peRatio")
    pb_val = (fund_info or {}).get("pbRatio")
    peg_val = (fund_info or {}).get("pegRatio")
    fund_reason = (fund_info or {}).get("fundReason") or "Pending Yahoo Q-Check"

    d150 = float(st.get("dma150") or price * 0.9)
    core_band = f"{round(min(price, d150)):.0f}-{round(price * 0.99):.0f}"

    has_verified_fund = (
        fund_info is not None
        and roe_val is not None
        and (pe_val is not None or (is_bfsi and pb_val is not None))
    )

    if not has_verified_fund:
        val_verdict = "UNVERIFIED"
        val_model = "Unverified (Pending Yahoo Q-Check)"
        core_base = None
        core_bull = None
        core_upside = None
    elif is_bfsi and pb_val is not None:
        peer_pb = (peer_stats or {}).get("pbMed") or 2.20
        peer_tag = f"Sec P/B {peer_pb}x" if (peer_stats or {}).get("pbMed") else "BFSI Ref P/B 2.2x"
        roe_adj = min(1.35, max(0.80, float(roe_val) / 14.0))
        fair_pb = max(0.7, peer_pb * roe_adj)
        rel_ratio = float(pb_val) / fair_pb
        if float(roe_val) >= 12.0 and rel_ratio <= 0.88:
            val_verdict = "UNDERVALUED"
            mult = min(1.35, max(1.12, 1.0 / max(0.72, rel_ratio)))
        elif float(roe_val) < 10.0 or rel_ratio >= 1.25:
            val_verdict = "OVERVALUED"
            mult = min(0.98, max(0.80, 1.0 / max(1.02, rel_ratio)))
        else:
            val_verdict = "FAIRLY VALUED"
            mult = min(1.15, max(0.95, 1.0 / max(0.85, rel_ratio)))
        core_base = round(price * mult, 0)
        core_bull = round(core_base * 1.15, 0)
        core_upside = round(((core_base - price) / price) * 100.0, 1)
        val_model = f"P/B-ROE ({peer_tag})"
    elif pe_val is not None:
        peer_pe = (peer_stats or {}).get("peMed") or 26.0
        peer_tag = f"Sec P/E {peer_pe}x" if (peer_stats or {}).get("peMed") else "Mkt Ref P/E 26x"
        roe_adj = min(1.28, max(0.80, float(roe_val) / 16.0))
        fair_pe = max(10.0, peer_pe * roe_adj)
        rel_ratio = float(pe_val) / fair_pe
        if float(roe_val) >= 12.0 and (rel_ratio <= 0.88 or (peg_val is not None and peg_val <= 0.95)):
            val_verdict = "UNDERVALUED"
            mult = min(1.35, max(1.12, 1.0 / max(0.72, rel_ratio)))
        elif (float(roe_val) < 12.0 and float(pe_val) > 22.0) or rel_ratio >= 1.30 or float(pe_val) > 60.0 or (peg_val is not None and peg_val > 2.2 and rel_ratio > 1.05):
            val_verdict = "OVERVALUED"
            mult = min(0.98, max(0.80, 1.0 / max(1.02, rel_ratio)))
        else:
            val_verdict = "FAIRLY VALUED"
            mult = min(1.15, max(0.95, 1.0 / max(0.85, rel_ratio)))
        core_base = round(price * mult, 0)
        core_bull = round(core_base * 1.15, 0)
        core_upside = round(((core_base - price) / price) * 100.0, 1)
        val_model = f"P/E-PEG ({peer_tag})"
    else:
        val_verdict = "UNVERIFIED"
        val_model = "Unverified (Insufficient Multiples)"
        core_base = None
        core_bull = None
        core_upside = None

    kpi_stop = f"Weekly Close < ₹{stops['coreStructSl']:.0f} (150DMA−1×ATR)"

    core_shares = max(0, int(core_slot_inr // price))
    cr_t1_sh = int(round(core_shares * 0.40))
    cr_t2_sh = int(round(core_shares * 0.35))
    cr_t3_sh = max(0, core_shares - cr_t1_sh - cr_t2_sh)

    assigned = (sector_router or SECTOR_ACCOUNT_ROUTER).get(sector, "Kritika")
    d20 = float(st.get("dma20") or price)
    atr14_v = max(0.5, float(st.get("atr14") or price * 0.025))
    atr_ext = round((price - d20) / atr14_v, 2)

    deliv_block = {
        "status": (deliv_info or {}).get("delivStatus") or "Unverified",
        "pct": (deliv_info or {}).get("delivPct"),
        "cr": (deliv_info or {}).get("delivCr"),
        "avg5dPct": (deliv_info or {}).get("avg5dDelivPct"),
        "avg20dPct": (deliv_info or {}).get("avg20dDelivPct"),
        "surgePct": (deliv_info or {}).get("delivSurgePct"),
        "days": (deliv_info or {}).get("delivDays", 0),
        "asOf": (deliv_info or {}).get("delivAsOf"),
        "bulkDeals": deals_info or [],
    }
    inst_block = {
        "status": (shp_info or {}).get("shpStatus") or "Unverified",
        "quarterDate": (shp_info or {}).get("quarterDate"),
        "promoterPct": (shp_info or {}).get("promoterPct"),
        "fiiPct": (shp_info or {}).get("fiiPct"),
        "diiPct": (shp_info or {}).get("diiPct"),
        "mfPct": (shp_info or {}).get("mfPct"),
        "fiiQoq": (shp_info or {}).get("fiiQoq"),
        "diiQoq": (shp_info or {}).get("diiQoq"),
        "mfQoq": (shp_info or {}).get("mfQoq"),
    }

    return {
        "ticker": st["ticker"],
        "name": st.get("name") or (curated or {}).get("name") or st["ticker"],
        "sector": sector,
        "bucket": st.get("bucket", "NSE"),
        "price": round(price, 2),
        "chg": st.get("chg", 0.0),
        "w1": st.get("w1", 0.0),
        "m1": st.get("m1", 0.0),
        "m3": st.get("m3", 0.0),
        "y1": st.get("y1", 0.0),
        "sectorTier": st.get("sectorTier") or "NEUTRAL",
        "sectorScore": st.get("sectorScore") or 0,
        "sectorRsRatio": st.get("sectorRsRatio") or 100.0,
        "stockTier": st.get("preExplodeTier") or "NEUTRAL",
        "stockScore": st.get("preExplodeScore") or 0,
        "confluence": st.get("confluence") or "STANDARD",
        "signalTag": st.get("signalTag"),
        "bbwPct": st.get("bbwPct", 50.0),
        "atrDecay": st.get("atrDecay", 1.0),
        "volDryRatio": st.get("volDryRatio", 1.0),
        "upDownVol": st.get("upDownVol", 1.0),
        "alphaSec1W": st.get("alphaSec1W", 0.0),
        "alphaSec1M": st.get("alphaSec1M", 0.0),
        "stage2Pass": bool(st.get("stage2Pass", False)),
        "reasons": st.get("preExplodeReasons", []),
        "account": assigned,
        "atr14": st.get("atr14", 0.0),
        "atrExt": atr_ext,
        "dma20": st.get("dma20", 0.0),
        "ema20": st.get("ema20", st.get("dma20", 0.0)),
        "dma150": st.get("dma150", 0.0),
        "swingLow": st.get("swingLow", 0.0),
        "qualifiesCore": f_qualifies,
        "roePct": roe_val,
        "deRatio": de_val,
        "peRatio": pe_val,
        "pegRatio": peg_val,
        "isBfsi": is_bfsi,
        "fundReason": fund_reason,
        "deliv": deliv_block,
        "inst": inst_block,
        "swing": {
            "entryRef": stops["entryRef"],
            "entryBand": stops["entryBand"],
            "hardGttSl": stops["hardGttSl"],
            "softEodSl": stops["softEodSl"],
            "beTrailSl": stops["beTrailSl"],
            "riskPerShare": stops["riskPerShare"],
            "riskPct": stops["riskPct"],
            "t1_2r": stops["t1_2r"],
            "t2_35r": stops["t2_35r"],
            "shares": swing_shares,
            "tranche1Shares": sw_t1_sh,
            "tranche2Shares": sw_t2_sh,
            "tranche3Shares": sw_t3_sh,
            "allocInr": swing_alloc_inr,
            "maxRiskInr": round(swing_shares * stops["riskPerShare"], 0),
        },
        "core": {
            "accumBand": core_band,
            "structSl": stops["coreStructSl"],
            "kpiStop": kpi_stop,
            "baseTarget": core_base,
            "bullTarget": core_bull,
            "upsidePct": core_upside,
            "valModel": val_model,
            "verdict": val_verdict,
            "roe": roe_val if roe_val is not None else "--",
            "pe": pe_val if pe_val is not None else "--",
            "pb": pb_val if pb_val is not None else "--",
            "peg": peg_val if peg_val is not None else "--",
            "de": "N/A (BFSI)" if is_bfsi else (de_val if de_val is not None else "--"),
            "isBfsi": is_bfsi,
            "shares": core_shares,
            "tranche1Shares": cr_t1_sh,
            "tranche2Shares": cr_t2_sh,
            "tranche3Shares": cr_t3_sh,
            "allocInr": round(core_shares * price, 0),
        },
        "isCurated": False,
        "isCore": f_qualifies,
        "isSwing": False,
        "isCommonDual": False,
        "watchRemark": "",
    }


def _apply_size_multiplier(ticket: dict, size_mult: float) -> dict:
    """Scales shares/risk/40-45-15 pyramiding tranches proportionally to size_mult (1.25 / 1.0 / 0.5)."""
    sw = dict(ticket["swing"])
    if size_mult != 1.0:
        scaled = max(1, int(round(sw["shares"] * size_mult))) if sw["shares"] > 0 else 0
        sw["shares"] = scaled
        sw["tranche1Shares"] = int(round(scaled * 0.40))
        sw["tranche2Shares"] = int(round(scaled * 0.45))
        sw["tranche3Shares"] = max(0, scaled - sw["tranche1Shares"] - sw["tranche2Shares"])
        sw["allocInr"] = round(scaled * sw["entryRef"], 0)
        sw["maxRiskInr"] = round(scaled * sw["riskPerShare"], 0)
    return {**ticket, "swing": sw, "sizeMult": size_mult}


def compute_trade_plan_diff(curr_tp: dict, prev_tp: Optional[dict]) -> dict:
    """
    Computes daily delta + rationale across ALL 5 buckets:
      confirm_swing (Confirm 1-2M), confirm_core (Confirm 8-12M),
      common_dual (Common in Both), open_positions (Open Ledger & Runners), watchlist.
    """
    if not prev_tp or not isinstance(prev_tp, dict):
        return {
            "has_prev": False,
            "total_changes": 0,
            "confirm_swing": {"added": [], "removed": []},
            "confirm_core": {"added": [], "removed": []},
            "common_dual": {"added": [], "removed": []},
            "open_positions": {"added": [], "removed": [], "status_changed": []},
            "watchlist": {"added": [], "removed": []},
        }

    curr_lookup = curr_tp.get("stock_lookup", {})

    def _get_list(tp_obj, new_key, old_key=None):
        lst = tp_obj.get(new_key)
        if lst is None and old_key:
            lst = tp_obj.get(old_key, [])
        return lst or []

    def _diff_queue(new_key, old_key=None):
        c_rows = {x.get("ticker"): x for x in _get_list(curr_tp, new_key, old_key) if x.get("ticker")}
        p_rows = {x.get("ticker"): x for x in _get_list(prev_tp, new_key, old_key) if x.get("ticker")}
        added = []
        for tk in sorted(set(c_rows.keys()) - set(p_rows.keys())):
            r = c_rows[tk]
            added.append({
                "ticker": tk,
                "reason": (
                    f"{r.get('sector')} {r.get('sectorTier')} | Stock {r.get('stockTier')} ({r.get('stockScore')})"
                    + (f" [{r.get('signalTag')}]" if r.get("signalTag") else "")
                    + (f" | ROE {r.get('roePct')}%" if r.get("roePct") is not None else "")
                ),
            })
        removed = []
        for tk in sorted(set(p_rows.keys()) - set(c_rows.keys())):
            now_st = curr_lookup.get(tk) or p_rows[tk]
            tier = now_st.get("stockTier", "N/A")
            sec_tier = now_st.get("sectorTier", "N/A")
            if tier == "EXTENDED":
                why = "Turned EXTENDED (>20% 1M or >2.5xATR — blocked by anti-chase)"
            elif new_key == "confirm_swing" and sec_tier not in ("PHASE_3", "PHASE_2") and not now_st.get("signalTag"):
                why = f"Sector {now_st.get('sector', '')} cooled to {sec_tier}"
            elif new_key == "confirm_core" and not now_st.get("qualifiesCore", True):
                why = f"Failed fundamental gate ({now_st.get('fundReason', 'ROE/Val')})"
            else:
                why = f"Rotated out (Stock {tier} {now_st.get('stockScore', 0)} / Sector {sec_tier})"
            removed.append({"ticker": tk, "reason": why})
        return {"added": added, "removed": removed}

    d_swing = _diff_queue("confirm_swing", "swing_queue")
    d_core = _diff_queue("confirm_core", "core_queue")
    d_common = _diff_queue("common_dual")
    d_watch = _diff_queue("watchlist")

    c_open = {x.get("symbol"): x for x in ((curr_tp.get("portfolio_audit") or {}).get("open_actions") or []) if x.get("symbol")}
    p_open = {x.get("symbol"): x for x in ((prev_tp.get("portfolio_audit") or {}).get("open_actions") or []) if x.get("symbol")}
    o_added = [{"ticker": s, "reason": f"{c_open[s].get('status')} -> {c_open[s].get('action')}"} for s in sorted(set(c_open) - set(p_open))]
    o_removed = [{"ticker": s, "reason": f"Closed / Exited ledger watch (was {p_open[s].get('status')})"} for s in sorted(set(p_open) - set(c_open))]
    o_changed = []
    for s in sorted(set(c_open) & set(p_open)):
        cs, ps = c_open[s], p_open[s]
        if cs.get("status") != ps.get("status") or cs.get("action") != ps.get("action"):
            o_changed.append({
                "ticker": s,
                "reason": f"{ps.get('status')}/{ps.get('action')} -> {cs.get('status')}/{cs.get('action')} ({cs.get('note', '')[:150]})",
            })

    total_changes = sum(
        len(d["added"]) + len(d["removed"])
        for d in (d_swing, d_core, d_common, d_watch)
    ) + len(o_added) + len(o_removed) + len(o_changed)

    return {
        "has_prev": True,
        "total_changes": total_changes,
        "confirm_swing": d_swing,
        "confirm_core": d_core,
        "common_dual": d_common,
        "open_positions": {"added": o_added, "removed": o_removed, "status_changed": o_changed},
        "watchlist": d_watch,
    }


def build_trade_plan_payload(
    sector_rotation: Optional[dict],
    trades: Optional[list] = None,
    active_breakouts: Optional[list] = None,
    pre_breakout_squeezes: Optional[list] = None,
    capital: float = DEFAULT_CAPITAL_INR,
    risk_pct: float = DEFAULT_SWING_RISK_PCT,
    fetch_live_fundamentals: bool = True,
    prev_trade_plan: Optional[dict] = None,
    nse_session: Optional[Any] = None,
) -> dict:
    """
    Produces complete Trade Plan payload consumed by Tab 4 [F5], Mon-Thu Delta / Friday Brief Telegram, and CLI.
    """
    sr = sector_rotation or {}
    universe_nodes = sr.get("universe_nodes", [])
    tape = sr.get("tape", {})
    all_scored = sr.get("all_stocks_scored", []) or sr.get("curated_stocks", [])

    sector_map = {n["group"]: n for n in universe_nodes if n.get("kind") == "sector"}

    sig_map: Dict[str, dict] = {}
    for x in (active_breakouts or []):
        sym = str(x.get("symbol", "")).replace(".NS", "")
        if sym:
            sig_map[sym] = {**x, "signalTag": "TRACK A"}
    for x in (pre_breakout_squeezes or []):
        sym = str(x.get("symbol", "")).replace(".NS", "")
        if sym and sym not in sig_map:
            sig_map[sym] = {**x, "signalTag": "TRACK B"}

    merged_map: Dict[str, dict] = {}
    for st in all_scored:
        tk = st.get("ticker")
        if not tk or tk == "NSE":
            continue
        sec = st.get("sector")
        sec_node = sector_map.get(sec)
        sec_rs = 100.0
        if sec_node and sec_node.get("dailyTail"):
            sec_rs = round(100.0 + float(sec_node["dailyTail"][-1].get("x", 0.0)), 2)
        enriched_st = dict(st)
        enriched_st["sectorRsRatio"] = sec_rs
        if sec_node and not enriched_st.get("sectorTier"):
            enriched_st["sectorTier"] = sec_node.get("preExplodeTier", "NEUTRAL")
            enriched_st["sectorScore"] = sec_node.get("preExplodeScore", 0)
        if tk in sig_map and not enriched_st.get("signalTag"):
            enriched_st["signalTag"] = sig_map[tk].get("signalTag")
        merged_map[tk] = enriched_st

    open_syms_hint = {
        str(t.get("symbol", "")).replace(".NS", "")
        for t in (trades or [])
        if t.get("status") in ("ACTIVE", "T1_HIT", "RUNNER_ACTIVE", "PENDING_TRIGGER")
    }

    # Prioritize Open Positions, Track A/B, Displayed Sector Constituents, and Stage-2 candidates first
    displayed_const_syms = {
        str(c.get("ticker", "")).strip()
        for clist in ((sr.get("sector_constituents") or {}).values())
        for c in (clist or [])
        if c.get("ticker")
    }
    fund_candidates = sorted(
        [st for st in merged_map.values() if st.get("preExplodeTier") != "EXTENDED"],
        key=lambda x: (
            1 if x.get("ticker") in open_syms_hint else 0,
            1 if x.get("signalTag") else 0,
            1 if (x.get("stage2Pass") and x.get("preExplodeTier") in ("PHASE_3", "PHASE_2", "PHASE_1")) else 0,
            1 if x.get("ticker") in displayed_const_syms else 0,
            1 if x.get("stage2Pass") else 0,
            x.get("preExplodeScore", 0) + (x.get("sectorScore", 0) * 0.4),
        ),
        reverse=True,
    )
    fund_cache = fetch_stage2_fundamentals(
        fund_candidates,
        max_live_fetches=180,
        allow_network=fetch_live_fundamentals,
    )
    peer_medians = _compute_sector_peer_medians(fund_cache, merged_map)

    from institutional_flow import (
        fetch_quarterly_institutional_shp,
        update_delivery_and_deals,
        update_fii_dii_history,
    )

    fii_dii_rolling = tape.get("fii_dii_rolling")
    if not fii_dii_rolling:
        fii_dii_rolling = update_fii_dii_history(nse_session=nse_session, fii_dii_live=None)

    deliv_map, deals_map = update_delivery_and_deals(
        list(merged_map.keys()),
        nse_session=nse_session,
        allow_network=fetch_live_fundamentals,
    )
    priority_shp_syms = [x["ticker"] for x in fund_candidates[:200]]
    shp_map = fetch_quarterly_institutional_shp(
        priority_shp_syms,
        nse_session=nse_session,
        allow_network=fetch_live_fundamentals,
        max_live_fetches=60,
    )

    from astro_engine import build_astro_quant_snapshot

    now_ist_astro = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    astro_quant = build_astro_quant_snapshot(now_ist_astro)
    live_router = (astro_quant.get("seg3") or {}).get("sectorRouter") or SECTOR_ACCOUNT_ROUTER

    regime = compute_market_regime(tape, universe_nodes)
    audit = evaluate_open_trades(trades or [], merged_map, sector_map, capital=capital, risk_pct=risk_pct)

    swing_capital = capital * (regime["swing_budget_pct"] / 100.0)
    core_capital = capital * (regime["core_budget_pct"] / 100.0)
    swing_slot_inr = max(50_000.0, swing_capital / 6.0)
    core_slot_inr = max(50_000.0, core_capital / 8.0)

    tickets: List[dict] = []
    for tk, st in merged_map.items():
        tkt = _enrich_candidate_ticket(
            st=st,
            curated=None,
            signal_item=sig_map.get(tk),
            fund_info=fund_cache.get(tk),
            capital=capital,
            risk_pct=risk_pct,
            swing_slot_inr=swing_slot_inr,
            core_slot_inr=core_slot_inr,
            sector_router=live_router,
            peer_stats=peer_medians.get(st.get("sector")),
            deliv_info=deliv_map.get(tk),
            deals_info=deals_map.get(tk),
            shp_info=shp_map.get(tk),
        )
        if tkt:
            tickets.append(tkt)

    # 1. Determine Confirm 8-12M FIRST (Strictly Yahoo-verified Stage-2 P1/P2/P3, ROE >= 12%, not OVERVALUED)
    core_candidates = [
        t for t in tickets
        if t["sectorTier"] != "EXTENDED"
        and t["stockTier"] != "EXTENDED"
        and t.get("roePct") is not None
        and float(t["roePct"]) >= MIN_CORE_ROE
        and t["stage2Pass"]
        and t["qualifiesCore"]
        and (t.get("core") or {}).get("verdict") in ("UNDERVALUED", "FAIRLY VALUED")
        and t["sectorTier"] in ("PHASE_2", "PHASE_1", "PHASE_3")
        and t["stockTier"] in ("PHASE_2", "PHASE_1", "PHASE_3")
    ]
    core_candidates.sort(
        key=lambda t: (
            1 if t["sectorTier"] in ("PHASE_2", "PHASE_3") else 0,
            1 if t["stockTier"] == "PHASE_3" else 0,
            (t["core"].get("upsidePct") or 0.0) * 0.4 + t["stockScore"] + t["sectorScore"] * 0.5,
        ),
        reverse=True,
    )
    confirm_core = []
    core_ticker_set = set()
    for t in core_candidates[:20]:
        st_phase = t["stockTier"]
        sec_phase = t["sectorTier"]
        if sec_phase == "PHASE_3" or st_phase == "PHASE_3":
            action = "CONFIRM_ADD_35%"
        elif sec_phase in ("PHASE_2", "PHASE_1") or st_phase in ("PHASE_2", "PHASE_1"):
            action = "PILOT_ACCUM_40%"
        else:
            action = "GTT_DIP_25%"
        confirm_core.append({**t, "coreAction": action})
        core_ticker_set.add(t["ticker"])

    # 2. Confirm 1-2M ((Stock PHASE_3 OR Track A/B in PHASE_2) within Sector PHASE_2/3, plus Track A/B in P1 Sector as 0.5R WATCH)
    swing_candidates = []
    for t in tickets:
        if t["stockTier"] == "EXTENDED" or t["sectorTier"] == "EXTENDED":
            continue
        sec_strong = t["sectorTier"] in ("PHASE_3", "PHASE_2")
        is_confirmed = sec_strong and (
            t["stockTier"] == "PHASE_3"
            or (t.get("signalTag") in ("TRACK A", "TRACK B") and t["stockTier"] == "PHASE_2")
        )
        is_p1_exception = (
            not is_confirmed
            and t.get("signalTag") in ("TRACK A", "TRACK B")
            and t["sectorTier"] == "PHASE_1"
        )
        if not (is_confirmed or is_p1_exception):
            continue
        if t["ticker"] in core_ticker_set:
            t["isCommonDual"] = True
        swing_candidates.append((t, is_p1_exception))

    swing_candidates.sort(
        key=lambda pair: (
            0 if pair[1] else 1,  # Confirmed Sector P2/P3 first, P1 Track A/B Watch after
            1 if pair[0]["isCommonDual"] else 0,
            1 if pair[0].get("signalTag") else 0,
            1 if pair[0]["confluence"] == "DUAL_CONFLUENCE" else 0,
            pair[0]["stockScore"] + int(pair[0]["sectorScore"] * 0.4),
        ),
        reverse=True,
    )

    sim_heat = float(audit["open_heat_pct"])
    sim_sectors = dict(audit["sector_counts"])
    sim_active_swings = int(audit["active_swing_count"])

    confirm_swing = []
    confirm_swing_tickers = set()
    for t, is_p1_watch in swing_candidates[:18]:
        tk = t["ticker"]
        sec = t["sector"]

        if is_p1_watch:
            size_mult = 0.5
            remark = f"⚠️ 0.5R WATCH: Home Sector ({sec}) in Early Base P1 — Wait for P2 or Half-Size Pilot Only"
        elif regime["regime"] == "RISK_ON_EXPANSION" and t["isCommonDual"] and t["confluence"] == "DUAL_CONFLUENCE" and t.get("signalTag"):
            size_mult = 1.25
            remark = f"🔥 1.25R MAX EDGE: Common Dual + {t['signalTag']} in {t['sectorTier']} Sector"
        elif regime["regime"] == "DEFENSIVE_PRESERVATION":
            size_mult = 0.5
            remark = "Defensive Regime — 0.5R Half Size Only"
        else:
            size_mult = 1.0
            st_short = t["stockTier"].replace("PHASE_", "P")
            sig_sfx = f" [{t['signalTag']}]" if t.get("signalTag") else ""
            remark = f"Sector {t['sectorTier']} ({t['sectorScore']}) -> Stock {st_short} ({t['stockScore']}){sig_sfx} | RS {t['sectorRsRatio']}"

        if tk in audit["open_symbols"]:
            guard = "ALREADY_OPEN"
        elif sim_active_swings >= MAX_ACTIVE_SWINGS:
            guard = "MAX_10_CAP"
        elif sim_sectors.get(sec, 0) >= MAX_SECTOR_SLOTS:
            guard = "SECTOR_CAP"
        elif sim_heat + (risk_pct * size_mult) > MAX_PORTFOLIO_HEAT_PCT:
            guard = "HEAT_CAP"
        elif is_p1_watch:
            guard = "0.5R_WATCH"
            sim_sectors[sec] = sim_sectors.get(sec, 0) + 1
            sim_active_swings += 1
            sim_heat += risk_pct * size_mult
        else:
            guard = "EXECUTE_GTT" if t.get("signalTag") == "TRACK B" else ("EXECUTE_ACTIVE" if t.get("signalTag") == "TRACK A" else ("READY_1.25R" if size_mult == 1.25 else "READY_1.0R"))
            sim_sectors[sec] = sim_sectors.get(sec, 0) + 1
            sim_active_swings += 1
            sim_heat += risk_pct * size_mult

        row = _apply_size_multiplier({**t, "guard": guard, "watchRemark": remark, "isP1Watch": is_p1_watch}, size_mult)
        confirm_swing.append(row)
        confirm_swing_tickers.add(tk)

    # 3. Common in Both (Confirm 1-2M ∩ Confirm 8-12M)
    core_by_tk = {c["ticker"]: c for c in confirm_core}
    common_dual = []
    for sw_row in confirm_swing:
        tk = sw_row["ticker"]
        if tk in core_by_tk:
            cr_row = core_by_tk[tk]
            common_dual.append({**sw_row, "coreAction": cr_row["coreAction"], "isCommonDual": True})

    # 4. Watchlist (Top 35 Live Tightest Non-Confirmed P2/P1 Coils across the 750 NSE Universe)
    radar_coils = [
        {**t, "watchTag": "COILING_RADAR"}
        for t in tickets
        if t["ticker"] not in confirm_swing_tickers
        and t["stockTier"] in ("PHASE_2", "PHASE_1")
        and t["sectorTier"] != "EXTENDED"
    ]
    radar_coils.sort(
        key=lambda x: (
            1 if x["stockTier"] == "PHASE_2" else 0,
            1 if x["sectorTier"] in ("PHASE_3", "PHASE_2") else 0,
            1 if x.get("stage2Pass") else 0,
            x["stockScore"],
            -x["bbwPct"],
        ),
        reverse=True,
    )
    watchlist = radar_coils[:35]

    # Single-ticker universal lookup (preserve isCommonDual & sizeMult on confirm rows)
    compact_pool = {t["ticker"]: t for t in tickets}
    for s in confirm_swing:
        compact_pool[s["ticker"]] = s

    now_ist = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    today_prefix = now_ist.strftime("%b %d, %Y")
    market_date = str((sector_rotation or {}).get("market_date") or now_ist.strftime("%Y-%m-%d"))
    raw_mkt_wd = (sector_rotation or {}).get("market_weekday")
    market_weekday = int(raw_mkt_wd) if raw_mkt_wd is not None else int(now_ist.weekday())

    # Resolve yesterday's baseline strictly forward (never overwrite prev_trade_plan backwards on stale YF bars)
    baseline_prev = prev_trade_plan
    cached_curr = None
    if baseline_prev is None:
        cached_curr = load_trade_plan_cache(TRADE_PLAN_CACHE_PATH)
        prev_mkt_date = str(cached_curr.get("market_date") or "") if cached_curr else ""
        if prev_mkt_date and prev_mkt_date > market_date:
            # Guard against transient Yahoo Finance CDN lag returning an older benchmark date
            market_date = prev_mkt_date
            if cached_curr.get("market_weekday") is not None:
                market_weekday = int(cached_curr["market_weekday"])
        is_new_session = (
            bool(cached_curr)
            and (
                (bool(prev_mkt_date) and market_date > prev_mkt_date)
                or (not prev_mkt_date and not str(cached_curr.get("generated_at", "")).startswith(today_prefix))
            )
        )
        if is_new_session:
            baseline_prev = cached_curr
            try:
                save_trade_plan_cache(cached_curr, PREV_TRADE_PLAN_PATH)
            except Exception:
                pass
        else:
            baseline_prev = load_trade_plan_cache(PREV_TRADE_PLAN_PATH)

    payload = {
        "generated_at": now_ist.strftime("%b %d, %Y (%I:%M %p IST)"),
        "market_date": market_date,
        "market_weekday": market_weekday,
        "telegram_dispatched_market_date": (
            cached_curr.get("telegram_dispatched_market_date")
            if (cached_curr and not prev_trade_plan)
            else None
        ),
        "capital": capital,
        "risk_pct": risk_pct,
        "astro_quant": astro_quant,
        "fii_dii_rolling": fii_dii_rolling,
        "regime": regime,
        "portfolio_audit": {
            "open_heat_pct": audit["open_heat_pct"],
            "open_heat_inr": audit["open_heat_inr"],
            "active_swing_count": audit["active_swing_count"],
            "max_active_swings": MAX_ACTIVE_SWINGS,
            "sector_counts": audit["sector_counts"],
            "open_actions": audit["open_actions"],
            "closed_actions": audit["closed_actions"],
            "ledger_stats": audit["ledger_stats"],
        },
        "confirm_swing": confirm_swing,
        "confirm_core": confirm_core,
        "common_dual": common_dual,
        "watchlist": watchlist,
        # Keep backward-compatible aliases
        "swing_queue": confirm_swing,
        "core_queue": confirm_core,
        "stock_lookup": compact_pool,
    }
    payload["diff_summary"] = compute_trade_plan_diff(payload, baseline_prev)
    return payload


def _md_safe(val: Any) -> str:
    """Normalizes dynamic text safely for Telegram legacy Markdown without literal backslashes."""
    s = str(val if val is not None else "")
    return (
        s.replace("_", " ")
        .replace("*", "×")
        .replace("`", "'")
        .replace("[", "(")
        .replace("]", ")")
    )


def _md_label(val: Any) -> str:
    """Formats internal SNAKE_CASE enums cleanly for Telegram bold/prose without underscores."""
    return _md_safe(val).strip()


def _short_sec(sector: str) -> str:
    """Compact readable sector tag for mobile-friendly Telegram lines."""
    m = {
        "Capital Goods": "CapGoods",
        "Pharmaceuticals": "Pharma",
        "Energy & Power": "Power",
        "Services & Logistics": "Logistics",
        "FMCG & Consumer": "FMCG",
        "Consumer Durables": "Durables",
        "Media & Entertainment": "Media",
        "Metals & Mining": "Metals",
        "Capital Markets": "CapMkts",
        "Infrastructure": "Infra",
    }
    return m.get(sector, sector or "NSE")


def _compact_exit_tag(reason: str, promoted_set: Optional[set] = None, ticker: str = "") -> str:
    """Shortens diff exit rationale into crisp mobile bracket tag."""
    if promoted_set and ticker in promoted_set:
        return "Upgraded"
    r = reason or ""
    if "EXTENDED" in r:
        return "Extended"
    if "cooled to" in r:
        part = r.split("cooled to")[-1].strip().replace("PHASE_", "P")
        return part
    if "Failed fundamental" in r:
        return "Fund Fail"
    if "PHASE_1" in r:
        return "P1"
    if "PHASE_2" in r:
        return "P2"
    return ""


def build_daily_trade_plan_telegram(
    trade_plan: dict,
    prev_trade_plan: Optional[dict] = None,
    force_friday_mode: Optional[bool] = None,
) -> str:
    """
    Smart Telegram Cadence (Mobile-First Clean Layout):
      - Mon-Thu (5 PM): Action alerts first, then compact grouped changes with actionable
        Buy / SL / T1 levels for new Dual-Confirm promotions.
      - Every Friday Evening: Daily changes + complete Weekly Roster across Common in Both,
        Confirm 1-2M, Confirm 8-12M, and Top Watchlist Coils.
    """
    now_ist = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    mkt_wd = trade_plan.get("market_weekday")
    if force_friday_mode is not None:
        is_friday = bool(force_friday_mode)
    elif mkt_wd is not None:
        is_friday = (int(mkt_wd) == 4)
    else:
        is_friday = (now_ist.weekday() == 4) or (now_ist.weekday() == 5 and now_ist.hour < 12)

    reg = trade_plan.get("regime", {})
    aud = trade_plan.get("portfolio_audit", {})
    swings = trade_plan.get("confirm_swing", trade_plan.get("swing_queue", []))
    cores = trade_plan.get("confirm_core", trade_plan.get("core_queue", []))
    commons = trade_plan.get("common_dual", [])
    watch = trade_plan.get("watchlist", [])
    lookup = trade_plan.get("stock_lookup", {})
    diff = compute_trade_plan_diff(trade_plan, prev_trade_plan) if prev_trade_plan is not None else trade_plan.get("diff_summary", {})
    gen_at = trade_plan.get("generated_at", "Live")
    mkt_date = trade_plan.get("market_date")
    mkt_suffix = f" | Close {mkt_date}" if mkt_date else ""
    cap = trade_plan.get("capital", DEFAULT_CAPITAL_INR)
    sep = "━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

    header_title = (
        f"📅 *FRIDAY WEEKLY TRADE PLAN*\n_{_md_safe(gen_at)}{_md_safe(mkt_suffix)}_"
        if is_friday
        else f"⚡ *5 PM TRADE PLAN BRIEF*\n_{_md_safe(gen_at)}{_md_safe(mkt_suffix)}_"
    )
    lines = [
        header_title,
        sep,
        f"🧭 *Regime:* `{reg.get('label', 'SELECTIVE')}` (`{reg.get('breadth_pct', 0)}% Adv` · VIX `{reg.get('vix', 0)}`)",
        f"💼 *Portfolio:* `{aud.get('active_swing_count', 0)}/{MAX_ACTIVE_SWINGS}` Slots · Heat `{aud.get('open_heat_pct', 0)}% / {MAX_PORTFOLIO_HEAT_PCT}%` · Cap `₹{cap/100000:.1f}L`",
        "",
    ]

    # Block 1: Immediate Execution & Position Triggers at VERY TOP
    urgent_actions = [
        a for a in aud.get("open_actions", [])
        if a.get("timeStop") or a.get("status") in ("T1_HIT", "RUNNER_ACTIVE", "SPRING_RECLAIM")
        or "BOOK_T1" in str(a.get("action")) or "PYRAMID" in str(a.get("action"))
    ]
    urgent_syms = {a.get("symbol") for a in urgent_actions}
    op = diff.get("open_positions", {})
    op_added = [x for x in op.get("added", []) if x.get("ticker") not in urgent_syms]
    op_removed = op.get("removed", [])

    if urgent_actions or op_added or op_removed:
        tot_act = len(urgent_actions) + len(op_added) + len(op_removed)
        lines.append(f"🛡️ *TODAY'S EXECUTION ALERTS ({tot_act})*")
        for a in urgent_actions[:6]:
            fr = " · 0% Heat" if a.get("freeRoll") else ""
            lines.append(
                f"▸ `{a['symbol']}` · *{_md_label(a['action'])}* @ `₹{a['cmp']}` (`{_md_label(a['status'])}`{fr})"
            )
            lines.append(f"   _{_md_safe(a['note'])}_")
        for x in op_added[:3]:
            lines.append(f"▸ *NEW:* `{x['ticker']}` · _{_md_safe(x['reason'])}_")
        for x in op_removed[:3]:
            lines.append(f"▸ *EXIT:* `{x['ticker']}` · _{_md_safe(x['reason'])}_")
        lines.append("")

    # Block 2: Clean Grouped Daily Changes (vs Prior Run)
    lines.append(sep)
    if not diff.get("has_prev"):
        lines.append("🔔 *DAILY CHANGES:* _Baseline snapshot initialized today; daily change briefs start next run._")
        if not is_friday:
            if commons:
                c_all = ", ".join(f"`{x['ticker']}`" for x in commons)
                lines.append(f"🔥 *COMMON IN BOTH ({len(commons)}):* {c_all}")
            if swings:
                s_all = ", ".join(f"`{x['ticker']}` ({x.get('stockScore', '')})" for x in swings)
                lines.append(f"⚡ *CONFIRM 1–2M FULL POOL ({len(swings)}):* {s_all}")
        lines.append("")
    elif diff.get("total_changes", 0) == 0:
        lines.append("🔔 *DAILY CHANGES:* _No additions or exits across any bucket today — stay anchored to current levels._")
        if not is_friday:
            if commons:
                c_all = ", ".join(f"`{x['ticker']}`" for x in commons)
                lines.append(f"🔥 *COMMON IN BOTH ({len(commons)} Active):* {c_all}")
            if swings:
                s_all = ", ".join(f"`{x['ticker']}` ({x.get('stockScore', '')})" for x in swings)
                lines.append(f"⚡ *CONFIRM 1–2M FULL POOL ({len(swings)} Active):* {s_all}")
        lines.append("")
    else:
        promoted_all = {
            item["ticker"]
            for bk in ("common_dual", "confirm_swing", "confirm_core")
            for item in (diff.get(bk, {}).get("added") or [])
        }

        # 2A. Common in Both Changes (Top 3 promoted with Buy/SL/T1 + all remaining & carry-overs)
        dc = diff.get("common_dual", {})
        c_add = dc.get("added", [])
        c_rem = dc.get("removed", [])
        c_add_set = {x["ticker"] for x in c_add}
        c_carry = [x for x in commons if x["ticker"] not in c_add_set]
        if c_add or c_rem or (not is_friday and commons):
            lines.append(f"🔥 *COMMON IN BOTH* (`{len(commons)}` Live · `+{len(c_add)} / -{len(c_rem)}`)")
            if c_add:
                scored_add = sorted(
                    c_add,
                    key=lambda x: ((lookup.get(x["ticker"]) or {}).get("stockScore", 0), (lookup.get(x["ticker"]) or {}).get("roePct") or 0),
                    reverse=True,
                )
                for item in scored_add[:3]:
                    tk = item["ticker"]
                    st = lookup.get(tk) or {}
                    sw = st.get("swing") or {}
                    sec_s = _short_sec(st.get("sector", ""))
                    s_tier = _md_label(st.get("stockTier", "")).replace("PHASE ", "P")
                    sec_tier = _md_label(st.get("sectorTier", "")).replace("PHASE ", "P")
                    roe_s = f" · ROE `{st.get('roePct')}%`" if st.get("roePct") is not None else ""
                    if sw.get("entryRef"):
                        lines.append(f"  ➕ `{tk}` ({sec_s} {sec_tier}→{s_tier} · SM {st.get('stockScore', '')}{roe_s})")
                        lines.append(f"      Buy `₹{sw['entryRef']}` · GTT SL `₹{sw['hardGttSl']}` · T1 `₹{sw['t1_2r']}`")
                    else:
                        lines.append(f"  ➕ `{tk}` · _{_md_safe(item['reason'])}_")
                if len(scored_add) > 3:
                    rest = ", ".join(f"`{x['ticker']}`" for x in scored_add[3:])
                    lines.append(f"  ➕ *More In ({len(scored_add) - 3}):* {rest}")
            if c_carry and not is_friday:
                carry_str = ", ".join(f"`{x['ticker']}`" for x in c_carry)
                lines.append(f"  🔄 *Carry-Over:* {carry_str}")
            if c_rem:
                rem_str = ", ".join(
                    f"`{x['ticker']}`" + (f" ({_compact_exit_tag(x['reason'])})" if _compact_exit_tag(x["reason"]) else "")
                    for x in c_rem
                )
                lines.append(f"  ➖ *Out:* {rem_str}")
            lines.append("")

        # 2B. Confirm 1-2M Changes (Complete un-truncated In/Out + Carry-Over so 100% of 9:45 pool is visible)
        ds = diff.get("confirm_swing", {})
        s_add = ds.get("added", [])
        s_rem = ds.get("removed", [])
        s_add_set = {x["ticker"] for x in s_add}
        s_carry = [x for x in swings if x["ticker"] not in s_add_set]
        if s_add or s_rem or (not is_friday and swings):
            lines.append(f"⚡ *CONFIRM 1–2M* (`{len(swings)}` Live · `+{len(s_add)} / -{len(s_rem)}`)")
            if s_add:
                s_sorted = sorted(s_add, key=lambda x: (lookup.get(x["ticker"]) or {}).get("stockScore", 0), reverse=True)
                in_str = ", ".join(
                    f"`{x['ticker']}` ({_short_sec((lookup.get(x['ticker']) or {}).get('sector', ''))} {(lookup.get(x['ticker']) or {}).get('stockScore', '')})"
                    for x in s_sorted
                )
                lines.append(f"  ➕ *In ({len(s_sorted)}):* {in_str}")
            if s_carry and not is_friday:
                carry_str = ", ".join(f"`{x['ticker']}` ({x.get('stockScore', '')})" for x in s_carry)
                lines.append(f"  🔄 *Carry-Over ({len(s_carry)}):* {carry_str}")
            if s_rem:
                out_str = ", ".join(
                    f"`{x['ticker']}`" + (f" ({_compact_exit_tag(x['reason'])})" if _compact_exit_tag(x["reason"]) else "")
                    for x in s_rem
                )
                lines.append(f"  ➖ *Out ({len(s_rem)}):* {out_str}")
            lines.append("")

        # 2C. Confirm 8-12M Changes
        dk = diff.get("confirm_core", {})
        k_add = dk.get("added", [])
        k_rem = dk.get("removed", [])
        if k_add or k_rem:
            lines.append(f"🏛 *CONFIRM 8–12M* (`{len(cores)}` Live · `+{len(k_add)} / -{len(k_rem)}`)")
            if k_add:
                k_str = ", ".join(
                    f"`{x['ticker']}`" + (f" (ROE {(lookup.get(x['ticker']) or {}).get('roePct')}%)" if (lookup.get(x["ticker"]) or {}).get("roePct") is not None else "")
                    for x in k_add[:5]
                )
                extra = f" _(+{len(k_add) - 5} more)_" if len(k_add) > 5 else ""
                lines.append(f"  ➕ *In:* {k_str}{extra}")
            if k_rem:
                k_out = ", ".join(
                    f"`{x['ticker']}`" + (f" ({_compact_exit_tag(x['reason'])})" if _compact_exit_tag(x["reason"]) else "")
                    for x in k_rem[:5]
                )
                extra = f" _(+{len(k_rem) - 5} more)_" if len(k_rem) > 5 else ""
                lines.append(f"  ➖ *Out:* {k_out}{extra}")
            lines.append("")

        # 2D. Watchlist Coils (Ultra-compact 2-line digest)
        dw = diff.get("watchlist", {})
        w_add = dw.get("added", [])
        w_rem = dw.get("removed", [])
        if w_add or w_rem:
            lines.append(f"📋 *WATCHLIST COILS* (`{len(watch)}` Live · `+{len(w_add)} / -{len(w_rem)}`)")
            if w_add:
                w_str = ", ".join(f"`{x['ticker']}` ({(lookup.get(x['ticker']) or {}).get('stockScore', '')})" for x in w_add[:5])
                extra = f" _(+{len(w_add) - 5} more)_" if len(w_add) > 5 else ""
                lines.append(f"  ➕ {w_str}{extra}")
            if w_rem:
                w_out = ", ".join(
                    f"`{x['ticker']}`" + (f" ({_compact_exit_tag(x['reason'], promoted_all, x['ticker'])})" if _compact_exit_tag(x["reason"], promoted_all, x["ticker"]) else "")
                    for x in w_rem[:5]
                )
                extra = f" _(+{len(w_rem) - 5} more)_" if len(w_rem) > 5 else ""
                lines.append(f"  ➖ {w_out}{extra}")
            lines.append("")

    # Section B: Friday Full Review of All Existing Rosters
    if is_friday or not diff.get("has_prev"):
        lines.append(sep)
        lines.append(f"🔥 *WEEKLY COMMON IN BOTH ({len(commons)} Dual Confirmed)*")
        if not commons:
            lines.append("• _None currently passing both gates simultaneously._")
        else:
            for s in commons:
                sw = s["swing"]
                lines.append(
                    f"• `{s['ticker']}` (`{s['sizeMult']}R` · SM `{s['stockScore']}` · ROE `{s.get('roePct', '--')}%`)\n"
                    f"  Buy `₹{sw['entryRef']}` ({sw['shares']}sh `40/45/15`) · GTT `₹{sw['hardGttSl']}` · EOD `₹{sw['softEodSl']}` · T1 `₹{sw['t1_2r']}`"
                )
        lines.append("")

        lines.append(f"⚡ *WEEKLY CONFIRM 1–2M ROSTER ({len(swings)} | Sector P2/P3 + Stock P3 / Track A-B P2)*")
        for s in swings:
            sw = s["swing"]
            w_tag = " `[0.5R WATCH]`" if s.get("isP1Watch") else f" `[{s['guard']}]`"
            lines.append(
                f"• `{s['ticker']}` ({_short_sec(s['sector'])} {s['stockScore']}){w_tag}: Buy `₹{sw['entryRef']}` ({sw['shares']}sh) · GTT `₹{sw['hardGttSl']}` · EOD `₹{sw['softEodSl']}`"
            )
        lines.append("")

        lines.append(f"🏛 *WEEKLY CONFIRM 8–12M CORE ({len(cores)} | ROE ≥12%)*")
        for c in cores[:10]:
            cr = c["core"]
            bt_str = f"₹{cr['baseTarget']:.0f}" if cr.get("baseTarget") is not None else "Unverified"
            act_str = _md_label(c.get("coreAction", "PILOT_ACCUM"))
            lines.append(
                f"• `{c['ticker']}` (ROE `{cr.get('roe', '--')}%` · P/E `{cr.get('pe', '--')}`): *{act_str}* @ `₹{cr['accumBand']}` · 150D `₹{cr['structSl']}` · Base `{bt_str}`"
            )
        lines.append("")

        p2_watch = watch[:5]
        if p2_watch:
            lines.append(f"📋 *TOP COILS ({len(watch)}):* " + ", ".join(f"`{w['ticker']}` ({w['stockScore']})" for w in p2_watch))
            lines.append("")

    lines.append(sep)
    lines.append(f"📊 *Summary:* `{len(commons)}` Common · `{len(swings)}` Swing · `{len(cores)}` Core · `{len(watch)}` Watch")
    lines.append("🌐 [Open Interactive F5 Execution Desk](https://jigarpatel031187.github.io/stock-screener/)")
    return "\n".join(lines)


def save_trade_plan_cache(payload: dict, cache_path: str = TRADE_PLAN_CACHE_PATH) -> str:
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    tmp_path = cache_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    os.replace(tmp_path, cache_path)
    return cache_path


def load_trade_plan_cache(cache_path: str = TRADE_PLAN_CACHE_PATH) -> Optional[dict]:
    if os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None
    return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AntiGravity Trade Plan Agent")
    parser.add_argument("--capital", type=float, default=DEFAULT_CAPITAL_INR, help="Total capital in INR")
    parser.add_argument("--risk", type=float, default=DEFAULT_SWING_RISK_PCT, help="1R Swing risk pct (e.g. 0.75)")
    parser.add_argument("--ticker", type=str, default=None, help="Inspect single NSE stock ticket")
    parser.add_argument("--friday", action="store_true", help="Preview full Friday weekly Telegram report")
    args = parser.parse_args()

    from sector_rotation_engine import load_sector_rotation_cache
    from trade_tracker import load_trade_ledger

    sr_cache = load_sector_rotation_cache() or {}
    ledger = load_trade_ledger()
    tp = build_trade_plan_payload(sr_cache, trades=ledger, capital=args.capital, risk_pct=args.risk)
    save_trade_plan_cache(tp)

    if args.ticker:
        sym = args.ticker.strip().upper().replace(".NS", "")
        tkt = tp["stock_lookup"].get(sym)
        print(json.dumps(tkt, indent=2) if tkt else f"Ticker {sym} not found in universe.")
    else:
        print(build_daily_trade_plan_telegram(tp, force_friday_mode=(True if args.friday else None)))
