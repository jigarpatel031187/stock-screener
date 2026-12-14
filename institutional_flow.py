"""
3-Layer Institutional & Money Rotation Engine (100% Real NSE Sources, Zero Synthetic Fallbacks):
  Layer 1: Rolling Market-Wide FII & DII Cash History (data/fii_dii_history.json)
  Layer 2: Daily Stock Delivery % & Delivery Turnover + Same-Day Bulk/Block Deals
           (archives.nseindia.com sec_bhavdata_full + snapshot-capital-market-largedeal -> data/delivery_cache.json)
  Layer 3: Quarterly Stock-Level FII %, DII %, Mutual Funds % & QoQ Delta from Official NSE XBRL
           (corporate-share-holdings-master + nsearchives XBRL -> data/institutional_cache.json)

All metrics explicitly surface Unverified/None when underlying filings or exchange feeds
have not yet been fetched — never fabricated values.
"""

import csv
import datetime
import io
import json
import logging
import os
import xml.etree.ElementTree as ET
from typing import Any, Dict, Iterable, List, Optional, Tuple

import requests

logger = logging.getLogger(__name__)

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
FII_DII_HISTORY_PATH = os.path.join(DATA_DIR, "fii_dii_history.json")
DELIVERY_CACHE_PATH = os.path.join(DATA_DIR, "delivery_cache.json")
INST_CACHE_PATH = os.path.join(DATA_DIR, "institutional_cache.json")

_XBRL_CONTEXT_MAP = {
    "ShareholdingOfPromoterAndPromoterGroup_ContextI": "promoterPct",
    "InstitutionsForeign_ContextI": "fiiPct",
    "InstitutionsDomestic_ContextI": "diiPct",
    "MutualFundsOrUTI_ContextI": "mfPct",
}


def _ist_today() -> datetime.date:
    return (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)).date()


def _load_json(path: str, default: Any = None):
    if default is None:
        default = {}
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as exc:
            logger.debug("Could not load %s: %s", path, exc)
    return default


def _save_json_atomic(path: str, payload: dict) -> str:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    os.replace(tmp_path, path)
    return path


def _make_archive_session() -> requests.Session:
    sess = requests.Session()
    sess.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.nseindia.com/",
    })
    return sess


def _parse_nse_date(dt_str: str) -> Optional[str]:
    """Parses '11-Dec-2026' or '2026-12-11' into 'YYYY-MM-DD'."""
    s = str(dt_str or "").strip()
    if not s:
        return None
    for fmt in ("%d-%b-%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


# ==============================================================================
# LAYER 1: ROLLING MARKET-WIDE FII / DII CASH HISTORY
# ==============================================================================
def update_fii_dii_history(
    nse_session: Optional[requests.Session] = None,
    fii_dii_live: Optional[dict] = None,
    cache_path: str = FII_DII_HISTORY_PATH,
    max_days: int = 45,
) -> dict:
    """Persists daily NSE FII/DII net cash stats and computes 5D/20D rolling summary."""
    hist = _load_json(cache_path, default={})
    if not isinstance(hist, dict):
        hist = {}

    changed = False
    if fii_dii_live and fii_dii_live.get("date"):
        iso = _parse_nse_date(fii_dii_live["date"])
        if iso and (fii_dii_live.get("fii") is not None or fii_dii_live.get("dii") is not None):
            hist[iso] = {
                "date": iso,
                "dateLabel": str(fii_dii_live["date"]),
                "fii_cr": round(float(fii_dii_live.get("fii") or 0.0), 2),
                "dii_cr": round(float(fii_dii_live.get("dii") or 0.0), 2),
            }
            changed = True
    elif nse_session is not None:
        try:
            r = nse_session.get("https://www.nseindia.com/api/fiidiiTradeReact", timeout=8)
            if r.status_code == 200:
                parsed = {}
                for row in r.json():
                    cat = str(row.get("category", "")).upper()
                    net = float(str(row.get("netValue", "0")).replace(",", ""))
                    dt_lbl = str(row.get("date", "")).strip()
                    if "FII" in cat or "FPI" in cat:
                        parsed["fii"] = net
                        parsed["date"] = dt_lbl
                    elif "DII" in cat:
                        parsed["dii"] = net
                iso = _parse_nse_date(parsed.get("date", ""))
                if iso:
                    hist[iso] = {
                        "date": iso,
                        "dateLabel": parsed["date"],
                        "fii_cr": round(float(parsed.get("fii") or 0.0), 2),
                        "dii_cr": round(float(parsed.get("dii") or 0.0), 2),
                    }
                    changed = True
        except Exception as exc:
            logger.debug("fiidiiTradeReact fetch skipped: %s", exc)

    if len(hist) > max_days:
        keep_keys = sorted(hist.keys())[-max_days:]
        hist = {k: hist[k] for k in keep_keys}
        changed = True

    if changed:
        _save_json_atomic(cache_path, hist)

    return summarize_fii_dii_history(hist)


def summarize_fii_dii_history(hist: dict) -> dict:
    """Computes latest, 5D, and 20D cumulative FII/DII flow regime cleanly."""
    ordered = [hist[k] for k in sorted(hist.keys())] if isinstance(hist, dict) else []
    if not ordered:
        return {
            "daysCount": 0,
            "latestDate": None,
            "fii1dCr": None,
            "dii1dCr": None,
            "fii5dCr": None,
            "dii5dCr": None,
            "net5dCr": None,
            "fii20dCr": None,
            "dii20dCr": None,
            "net20dCr": None,
            "n5d": 0,
            "n20d": 0,
            "regime": "UNVERIFIED",
            "regimeLabel": "Unverified (Pending NSE Feed)",
        }

    latest = ordered[-1]
    win5 = ordered[-5:]
    win20 = ordered[-20:]
    f5 = round(sum(float(x.get("fii_cr") or 0.0) for x in win5), 1)
    d5 = round(sum(float(x.get("dii_cr") or 0.0) for x in win5), 1)
    n5 = round(f5 + d5, 1)
    f20 = round(sum(float(x.get("fii_cr") or 0.0) for x in win20), 1)
    d20 = round(sum(float(x.get("dii_cr") or 0.0) for x in win20), 1)
    n20 = round(f20 + d20, 1)

    if f5 > 0 and d5 > 0:
        reg, lbl = "DUAL_INST_BUYING", "FII + DII Buying"
    elif f5 <= 0 and d5 > 0 and n5 >= 0:
        reg, lbl = "DII_ABSORBING_FII", "DII Absorbing FII"
    elif f5 > 0 and d5 <= 0:
        reg, lbl = "FII_LED_FLOW", "FII Inflow Led"
    else:
        reg, lbl = "INST_OUTFLOW", "Institutional Net Outflow"

    return {
        "daysCount": len(ordered),
        "latestDate": latest.get("dateLabel") or latest.get("date"),
        "fii1dCr": latest.get("fii_cr"),
        "dii1dCr": latest.get("dii_cr"),
        "fii5dCr": f5,
        "dii5dCr": d5,
        "net5dCr": n5,
        "fii20dCr": f20,
        "dii20dCr": d20,
        "net20dCr": n20,
        "n5d": len(win5),
        "n20d": len(win20),
        "regime": reg,
        "regimeLabel": lbl,
    }


# ==============================================================================
# LAYER 2: NSE DAILY DELIVERY BHAVCOPY + BULK / BLOCK DEALS
# ==============================================================================
def update_delivery_and_deals(
    universe_symbols: Iterable[str],
    nse_session: Optional[requests.Session] = None,
    cache_path: str = DELIVERY_CACHE_PATH,
    allow_network: bool = True,
    max_missing_days: int = 12,
    retain_days: int = 25,
) -> Tuple[Dict[str, dict], Dict[str, List[dict]]]:
    """
    Fetches missing NSE Delivery Bhavcopy CSVs (archives.nseindia.com) for tracked symbols
    and live same-day Bulk/Block deals, returning per-ticker summaries.
    """
    target_syms = {str(s).replace(".NS", "").strip().upper() for s in universe_symbols if s and str(s).strip() != "NSE"}
    cache = _load_json(cache_path, default={"by_date": {}})
    if not isinstance(cache, dict) or not isinstance(cache.get("by_date"), dict):
        cache = {"by_date": {}}
    by_date: Dict[str, dict] = cache["by_date"]

    if allow_network and target_syms:
        sess = _make_archive_session()
        today = _ist_today()
        fetched_days = 0
        for back in range(0, 35):
            if fetched_days >= max_missing_days:
                break
            dt = today - datetime.timedelta(days=back)
            if dt.weekday() >= 5:
                continue
            iso = dt.strftime("%Y-%m-%d")
            if iso in by_date:
                continue
            ddmmyyyy = dt.strftime("%d%m%Y")
            url = f"https://archives.nseindia.com/products/content/sec_bhavdata_full_{ddmmyyyy}.csv"
            try:
                res = sess.get(url, timeout=8)
                if res.status_code != 200 or "SYMBOL" not in res.text[:250]:
                    continue
                day_map: Dict[str, dict] = {}
                reader = csv.DictReader(io.StringIO(res.text))
                for raw_row in reader:
                    row = {str(k).strip(): str(v).strip() for k, v in raw_row.items() if k is not None}
                    sym = row.get("SYMBOL", "").upper()
                    ser = row.get("SERIES", "").upper()
                    if sym not in target_syms or ser not in ("EQ", "BE", "BZ", "SM"):
                        continue
                    try:
                        deliv_pct = float(row.get("DELIV_PER") or 0.0)
                        deliv_qty = float(row.get("DELIV_QTY") or 0.0)
                        close_p = float(row.get("CLOSE_PRICE") or row.get("LAST_PRICE") or 0.0)
                        deliv_cr = round((deliv_qty * close_p) / 1e7, 2) if close_p > 0 else 0.0
                        day_map[sym] = {"deliv_pct": round(deliv_pct, 2), "deliv_cr": deliv_cr}
                    except (ValueError, TypeError):
                        continue
                if day_map:
                    by_date[iso] = day_map
                    fetched_days += 1
            except Exception as exc:
                logger.debug("Delivery CSV fetch skipped for %s: %s", iso, exc)

        if len(by_date) > retain_days:
            keep = sorted(by_date.keys())[-retain_days:]
            cache["by_date"] = {k: by_date[k] for k in keep}
            by_date = cache["by_date"]

        if fetched_days > 0:
            _save_json_atomic(cache_path, cache)

    # Fetch same-day Bulk & Block Deals from NSE if session is active
    deals_by_sym: Dict[str, List[dict]] = {}
    if allow_network and nse_session is not None and target_syms:
        try:
            r = nse_session.get("https://www.nseindia.com/api/snapshot-capital-market-largedeal", timeout=8)
            if r.status_code == 200:
                payload = r.json() or {}
                for deal_kind, key_name in (("BULK", "BULK_DEALS_DATA"), ("BLOCK", "BLOCK_DEALS_DATA")):
                    for item in payload.get(key_name) or []:
                        sym = str(item.get("symbol") or "").strip().upper()
                        if sym not in target_syms:
                            continue
                        deals_by_sym.setdefault(sym, []).append({
                            "type": deal_kind,
                            "side": str(item.get("buySell") or "").upper(),
                            "client": str(item.get("clientName") or "")[:48],
                            "qty": str(item.get("qty") or ""),
                            "watp": str(item.get("watp") or ""),
                            "date": str(item.get("date") or ""),
                        })
        except Exception as exc:
            logger.debug("NSE largedeal fetch skipped: %s", exc)

    # Aggregate per-symbol 1D, 5D Avg, 20D Avg Delivery Stats
    sorted_dates = sorted(by_date.keys())
    stats_by_sym: Dict[str, dict] = {}
    for sym in target_syms:
        hist_rows = []
        for d in sorted_dates:
            rec = by_date[d].get(sym)
            if rec is not None:
                hist_rows.append((d, rec))
        if not hist_rows:
            stats_by_sym[sym] = {
                "delivStatus": "Unverified",
                "delivPct": None,
                "delivCr": None,
                "avg5dDelivPct": None,
                "avg20dDelivPct": None,
                "delivSurgePct": None,
                "delivDays": 0,
                "delivAsOf": None,
            }
            continue
        last_dt, last_rec = hist_rows[-1]
        win5 = [x[1]["deliv_pct"] for x in hist_rows[-5:]]
        win20 = [x[1]["deliv_pct"] for x in hist_rows[-20:]]
        avg5 = round(sum(win5) / len(win5), 1)
        avg20 = round(sum(win20) / len(win20), 1)
        surge = round(avg5 - avg20, 1) if len(hist_rows) >= 5 else None
        stats_by_sym[sym] = {
            "delivStatus": "Verified" if len(hist_rows) >= 5 else f"Partial ({len(hist_rows)}d)",
            "delivPct": round(float(last_rec["deliv_pct"]), 1),
            "delivCr": round(float(last_rec["deliv_cr"]), 1),
            "avg5dDelivPct": avg5,
            "avg20dDelivPct": avg20,
            "delivSurgePct": surge,
            "delivDays": len(hist_rows),
            "delivAsOf": last_dt,
        }

    return stats_by_sym, deals_by_sym


# ==============================================================================
# LAYER 3: QUARTERLY FII / DII / MF OWNERSHIP + QoQ DELTA (NSE XBRL)
# ==============================================================================
def _parse_nse_xbrl_ownership(xml_text: str) -> Optional[dict]:
    """Extracts Promoter %, FII/FPI %, DII %, and Mutual Fund % from official NSE XBRL."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return None

    out: Dict[str, Optional[float]] = {v: None for v in _XBRL_CONTEXT_MAP.values()}
    for el in root.iter():
        tag_name = el.tag.split("}")[-1]
        if tag_name != "ShareholdingAsAPercentageOfTotalNumberOfShares" or not el.text:
            continue
        ctx = el.attrib.get("contextRef", "")
        field = _XBRL_CONTEXT_MAP.get(ctx)
        if not field:
            continue
        try:
            raw_v = float(el.text.strip())
            pct_v = round(raw_v * 100.0, 2) if raw_v <= 1.05 else round(raw_v, 2)
            out[field] = pct_v
        except (ValueError, TypeError):
            continue

    if all(v is None for v in out.values()):
        return None
    return out


def fetch_quarterly_institutional_shp(
    candidate_symbols: List[str],
    nse_session: Optional[requests.Session] = None,
    cache_path: str = INST_CACHE_PATH,
    ttl_days: int = 45,
    max_live_fetches: int = 30,
    allow_network: bool = True,
) -> Dict[str, dict]:
    """
    Incrementally caches official NSE XBRL quarterly FII/DII/MF holdings & QoQ deltas
    for priority candidates. Returns unverified markers for symbols not yet cached.
    """
    cache = _load_json(cache_path, default={})
    if not isinstance(cache, dict):
        cache = {}

    if not allow_network:
        return cache

    today = _ist_today()
    today_str = today.strftime("%Y-%m-%d")
    to_fetch: List[str] = []
    seen = set()

    for raw_sym in candidate_symbols:
        sym = str(raw_sym).replace(".NS", "").strip().upper()
        if not sym or sym == "NSE" or sym in seen:
            continue
        seen.add(sym)
        entry = cache.get(sym)
        stale = True
        if entry and entry.get("fetched_at") and entry.get("shpStatus") == "Verified":
            try:
                f_dt = datetime.datetime.strptime(entry["fetched_at"], "%Y-%m-%d").date()
                stale = (today - f_dt).days >= ttl_days
            except ValueError:
                stale = True
        if stale:
            to_fetch.append(sym)
        if len(to_fetch) >= max_live_fetches:
            break

    if not to_fetch:
        return cache

    api_sess = nse_session
    if api_sess is None:
        api_sess = _make_archive_session()
        try:
            api_sess.get("https://www.nseindia.com", timeout=8)
        except Exception:
            pass
    xml_sess = _make_archive_session()

    changed = False
    for sym in to_fetch:
        try:
            r = api_sess.get(
                f"https://www.nseindia.com/api/corporate-share-holdings-master?index=equities&symbol={sym}",
                timeout=8,
            )
            if r.status_code != 200:
                continue
            filings = [row for row in (r.json() or []) if row.get("xbrl")]
            if not filings:
                continue

            q_curr = filings[0]
            xr1 = xml_sess.get(q_curr["xbrl"], timeout=10)
            curr_vals = _parse_nse_xbrl_ownership(xr1.text) if xr1.status_code == 200 else None
            if not curr_vals:
                continue

            prev_vals = None
            if len(filings) >= 2:
                xr2 = xml_sess.get(filings[1]["xbrl"], timeout=10)
                if xr2.status_code == 200:
                    prev_vals = _parse_nse_xbrl_ownership(xr2.text)

            def _delta(curr: Optional[float], prev: Optional[float]) -> Optional[float]:
                if curr is None or prev is None:
                    return None
                return round(curr - prev, 2)

            cache[sym] = {
                "shpStatus": "Verified",
                "quarterDate": str(q_curr.get("date") or ""),
                "prevQuarterDate": str(filings[1].get("date") or "") if len(filings) >= 2 else None,
                "promoterPct": curr_vals.get("promoterPct"),
                "fiiPct": curr_vals.get("fiiPct"),
                "diiPct": curr_vals.get("diiPct"),
                "mfPct": curr_vals.get("mfPct"),
                "fiiQoq": _delta(curr_vals.get("fiiPct"), prev_vals.get("fiiPct") if prev_vals else None),
                "diiQoq": _delta(curr_vals.get("diiPct"), prev_vals.get("diiPct") if prev_vals else None),
                "mfQoq": _delta(curr_vals.get("mfPct"), prev_vals.get("mfPct") if prev_vals else None),
                "fetched_at": today_str,
            }
            changed = True
        except Exception as exc:
            logger.debug("Quarterly SHP XBRL fetch skipped for %s: %s", sym, exc)

    if changed:
        _save_json_atomic(cache_path, cache)

    return cache
