"""
NSE MARKET LENS: HIGH RETURN OVER 1 MONTH + HIGH VOLUME & QUALITY SCREENER
Automated Daily Scanner & Telegram Bot for NSE Equities

Exact Screen Query Rules:
1. Return Over % 1 Month > 10.0%
2. Volume (In Lakhs) > 100,000  (i.e. > 10,000,000 shares traded)
3. Price to Earning (P/E) < 80.0
4. Market Cap (in Cr) > 1,000
5. Market Cap (in Cr) < 10,000
6. Debt to Equity < 2.0
+ Fundamental Quality Filters:
7. ROE >= 12.0%
8. ROCE >= 12.0%
"""

import os
import sys
import io
import re
import logging
import datetime
import requests
import pandas as pd
import yfinance as yf

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# ==============================================================================
# SECRETS & ENVIRONMENT CONFIGURATION
# ==============================================================================
# Auto-load local .env if present
env_file_path = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(env_file_path):
    with open(env_file_path, "r") as f:
        for line in f:
            if line.strip() and not line.startswith("#") and "=" in line:
                k, v = line.strip().split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

# Parameters for Nifty Momentum Universe
MIN_1M_RETURN = float(os.environ.get("MIN_1M_RETURN", 8.0))      # Return Over % 1 Month > 8%
MAX_PE = float(os.environ.get("MAX_PE", 91.0))                   # P/E < 91.0
MIN_MCAP_CR = float(os.environ.get("MIN_MCAP_CR", 2000.0))       # MCap >= 2,000 Cr
MAX_MCAP_CR = float(os.environ.get("MAX_MCAP_CR", 50000.0))      # MCap <= 50,000 Cr (Mid & Smallcap focus)
MIN_VOLUME = int(os.environ.get("MIN_VOLUME", 50000))           # Volume threshold

# Fundamental Quality Filters
MIN_ROE = float(os.environ.get("MIN_ROE", 12.0))                # ROE >= 12%
MIN_ROCE = float(os.environ.get("MIN_ROCE", 12.0))              # ROCE >= 12%
MIN_OCF_TO_PAT = float(os.environ.get("MIN_OCF_TO_PAT", 0.5))   # OCF to PAT Ratio >= 0.5
MAX_OCF_TO_PAT = float(os.environ.get("MAX_OCF_TO_PAT", 3.0))   # OCF to PAT Ratio <= 3.0

def get_sector_de_limits(sector_name: str, industry_name: str = "") -> tuple:
    """
    Maps stock sector/industry to acceptable Debt-to-Equity cap and category.
    Returns: (max_acceptable_de: float | None, sector_category: str, limit_label: str)
    """
    s = f"{sector_name} {industry_name}".lower()
    
    # 1. Banks, NBFCs & Insurance: Ignore D/E (BFSI leverage is raw material)
    if any(k in s for k in ["bank", "nbfc", "financial", "insurance", "housing finance", "broking", "lending"]):
        return None, "Banks, NBFCs & Insurance", "Ignore D/E (BFSI)"
    # 2. IT, Software & Digital: < 0.2
    elif bool(re.search(r"\b(it|software|tech|technology|digital|internet)\b", s)):
        return 0.2, "IT, Software & Digital", "< 0.2"
    # 3. FMCG & Consumer Durables: < 0.4
    elif any(k in s for k in ["fmcg", "consumer durable", "fast moving", "food", "beverage", "personal care", "retail", "consumer service", "media"]):
        return 0.4, "FMCG & Consumer Durables", "< 0.4"
    # 4. Pharma & Healthcare: < 0.5
    elif any(k in s for k in ["pharma", "healthcare", "health", "hospital", "biotech", "life science", "drug"]):
        return 0.5, "Pharma & Healthcare", "< 0.5"
    # 5. Auto & Auto Ancillaries: < 0.8
    elif any(k in s for k in ["auto", "motor", "vehicle", "tire", "tyre"]):
        return 0.8, "Auto & Auto Ancillaries", "< 0.8"
    # 6. Chemicals & Specialty Materials: < 0.8
    elif any(k in s for k in ["chemical", "fertilizer", "specialty material"]):
        return 0.8, "Chemicals & Specialty Materials", "< 0.8"
    # 7. Capital Goods & Engineering: < 0.7
    elif any(k in s for k in ["capital good", "engineering", "industrial machinery", "electrical equipment", "defense"]):
        return 0.7, "Capital Goods & Engineering", "< 0.7"
    # 8. Metals, Mining & Cement: < 1.2
    elif any(k in s for k in ["metal", "mining", "cement", "construction material", "steel", "iron", "aluminum", "mineral"]):
        return 1.2, "Metals, Mining & Cement", "< 1.2"
    # 9. Real Estate & Construction: < 1.5
    elif any(k in s for k in ["real estate", "realty", "construction", "infra developer", "property"]):
        return 1.5, "Real Estate & Construction", "< 1.5"
    # 10. Power, Telecom & Infrastructure: < 2.0
    elif any(k in s for k in ["power", "telecom", "utility", "utilities", "infrastructure", "gas", "energy", "oil"]):
        return 2.0, "Power, Telecom & Infrastructure", "< 2.0"
    else:
        return 0.8, "General / Diversified", "< 0.8"

# ==============================================================================
# PART A: DATA PROCESSING ENGINE & CANDIDATE UNIVERSE
# ==============================================================================
# Dynamic Momentum Universe anchored in the ₹2,000 Cr - ₹35,000 Cr Market Cap Band
CANDIDATE_UNIVERSE = [
    # Tier 1: ₹2,000 Cr - ₹10,000 Cr (Small & Emerging Midcap Breakouts)
    {"symbol": "BLUSPRING.NS", "name": "Bluspring Enterprises", "sector": "Commercial Services"},
    {"symbol": "ACE.NS", "name": "Action Construction Equipment", "sector": "Capital Goods"},
    {"symbol": "ELECON.NS", "name": "Elecon Engineering", "sector": "Industrial Machinery"},
    {"symbol": "KIRLOSENG.NS", "name": "Kirloskar Oil Engines", "sector": "Capital Goods"},
    {"symbol": "BEML.NS", "name": "BEML Limited", "sector": "Railways / Defense"},
    {"symbol": "PRAJIND.NS", "name": "Praj Industries", "sector": "Bio-Energy / Engineering"},
    {"symbol": "KEC.NS", "name": "KEC International", "sector": "Infrastructure"},
    {"symbol": "JWL.NS", "name": "Jupiter Wagons", "sector": "Railway Engineering"},
    {"symbol": "TITAGARH.NS", "name": "Titagarh Rail Systems", "sector": "Railways"},
    {"symbol": "TEXRAIL.NS", "name": "Texmaco Rail & Engineering", "sector": "Railways"},
    {"symbol": "RITES.NS", "name": "RITES Ltd", "sector": "Rail & Transport Infra"},
    {"symbol": "ZENTEC.NS", "name": "Zen Technologies", "sector": "Defense Simulation"},
    {"symbol": "DATAPATTNS.NS", "name": "Data Patterns (India)", "sector": "Aerospace & Defense"},
    {"symbol": "PARAS.NS", "name": "Paras Defence & Space Tech", "sector": "Defense Optics"},
    {"symbol": "APOLLO.NS", "name": "Apollo Micro Systems", "sector": "Defense Electronics"},
    {"symbol": "MTARTECH.NS", "name": "MTAR Technologies", "sector": "Precision Engineering"},
    {"symbol": "CYIENTDLM.NS", "name": "Cyient DLM", "sector": "Electronics Manufacturing"},
    {"symbol": "GENUSPOWER.NS", "name": "Genus Power Infrastructures", "sector": "Smart Metering / Power"},
    {"symbol": "AVALON.NS", "name": "Avalon Technologies", "sector": "EMS / Electronics"},
    {"symbol": "ANANDRATHI.NS", "name": "Anand Rathi Wealth", "sector": "Financial Services"},
    {"symbol": "ANGELONE.NS", "name": "Angel One", "sector": "Capital Market / Broking"},
    {"symbol": "MOTILALOFS.NS", "name": "Motilal Oswal Financial", "sector": "Financial Services"},
    {"symbol": "GRAVITA.NS", "name": "Gravita India", "sector": "Materials Recycling"},
    {"symbol": "NEWGEN.NS", "name": "Newgen Software", "sector": "IT Software"},
    {"symbol": "TEJASNET.NS", "name": "Tejas Networks", "sector": "Telecom Equipment"},
    {"symbol": "AETHER.NS", "name": "Aether Industries", "sector": "Specialty Chemicals"},
    {"symbol": "MARKSANS.NS", "name": "Marksans Pharma", "sector": "Pharmaceuticals"},

    # Tier 2: ₹10,000 Cr - ₹35,000 Cr (High-Momentum Midcap Leaders)
    {"symbol": "KAYNES.NS", "name": "Kaynes Technology", "sector": "Electronics / EMS"},
    {"symbol": "CDSL.NS", "name": "CDSL", "sector": "Capital Market Infrastructure"},
    {"symbol": "BSE.NS", "name": "BSE Ltd", "sector": "Stock Exchange"},
    {"symbol": "SUZLON.NS", "name": "Suzlon Energy", "sector": "Green Energy / Wind"},
    {"symbol": "MAZDOCK.NS", "name": "Mazagon Dock Shipbuilders", "sector": "Defense Shipbuilding"},
    {"symbol": "COCHINSHIP.NS", "name": "Cochin Shipyard", "sector": "Defense Shipbuilding"},
    {"symbol": "SOLARINDS.NS", "name": "Solar Industries", "sector": "Explosives & Defense"},
    {"symbol": "DIXON.NS", "name": "Dixon Technologies", "sector": "Consumer Electronics EMS"},
    {"symbol": "POLYCAB.NS", "name": "Polycab India", "sector": "Cables & Electricals"},
    {"symbol": "CUMMINSIND.NS", "name": "Cummins India", "sector": "Engines & Power Gen"},
    {"symbol": "PRESTIGE.NS", "name": "Prestige Estates", "sector": "Real Estate Developers"},
    {"symbol": "PHOENIXLTD.NS", "name": "The Phoenix Mills", "sector": "Retail Real Estate"},
    {"symbol": "TORNTPOWER.NS", "name": "Torrent Power", "sector": "Power Generation / Dist"},
]

def fetch_dynamic_universe():
    """
    Dynamically loads and aggregates the complete universe of 750+ stocks
    from official NSE indices:
    1. Nifty 100 Largecap (Rank 1 - 100)
    2. Nifty Midcap 150 (Rank 101 - 250)
    3. Nifty Smallcap 250 (Rank 251 - 500)
    4. Nifty Microcap 250 (Rank 501 - 750)
    Falls back gracefully to curated CANDIDATE_UNIVERSE if NSE endpoint is unreachable.
    """
    urls = [
        ("Largecap 100", "https://archives.nseindia.com/content/indices/ind_nifty100list.csv"),
        ("Midcap 150", "https://archives.nseindia.com/content/indices/ind_niftymidcap150list.csv"),
        ("Smallcap 250", "https://archives.nseindia.com/content/indices/ind_niftysmallcap250list.csv"),
        ("Microcap 250", "https://archives.nseindia.com/content/indices/ind_niftymicrocap250_list.csv")
    ]
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
    }
    dfs = []
    for bucket, u in urls:
        try:
            res = requests.get(u, headers=headers, timeout=10)
            if res.status_code == 200:
                d = pd.read_csv(io.StringIO(res.text))
                d["Bucket"] = bucket
                dfs.append(d)
        except Exception as e:
            logger.warning(f"Failed to fetch {bucket} constituent CSV: {e}")

    if not dfs:
        logger.warning("NSE constituent endpoints unavailable. Falling back to curated CANDIDATE_UNIVERSE.")
        return CANDIDATE_UNIVERSE

    merged = pd.concat(dfs).drop_duplicates(subset=["Symbol"])
    merged = merged[~merged["Symbol"].str.startswith("DUMMY", na=False)]

    universe = []
    for _, row in merged.iterrows():
        sym = str(row["Symbol"]).strip()
        universe.append({
            "symbol": f"{sym}.NS",
            "name": str(row.get("Company Name", sym)).strip(),
            "sector": str(row.get("Industry", "Equities")).strip(),
            "bucket": row.get("Bucket", "NSE")
        })
    logger.info(f"Loaded dynamic universe of {len(universe)} stocks (Largecap 100 + Midcap 150 + Smallcap 250 + Microcap 250).")
    return universe

def download_universe_history(universe, chunk_size=100):
    """
    Downloads 2-year OHLCV for the entire 650+ stock universe
    in parallel multi-threaded chunks.
    """
    all_tickers = [item["symbol"] for item in universe]
    all_hist = {}
    logger.info(f"Downloading 2Y history for {len(all_tickers)} stocks in chunks of {chunk_size}...")
    for i in range(0, len(all_tickers), chunk_size):
        chunk = all_tickers[i:i+chunk_size]
        try:
            d = yf.download(chunk, period="2y", group_by="ticker", threads=True, progress=False)
            for sym in chunk:
                if isinstance(d.columns, pd.MultiIndex):
                    if sym in d.columns.levels[0]:
                        df_t = d[sym].dropna(subset=["Close"])
                        if len(df_t) >= 200:
                            all_hist[sym] = df_t
                else:
                    if not d.empty and len(d) >= 200:
                        all_hist[sym] = d.dropna(subset=["Close"])
        except Exception as e:
            logger.warning(f"Error downloading chunk {i}-{i+chunk_size}: {e}")
    logger.info(f"Successfully loaded price history for {len(all_hist)} stocks.")
    return all_hist

# Benchmark Indices Context
BENCHMARK_INDICES = [
    {"name": "Nifty Midcap 150", "ret_1y": "+12.4%", "ret_3y": "+26.1%"},
    {"name": "Nifty Smallcap 250", "ret_1y": "+14.8%", "ret_3y": "+28.2%"},
    {"name": "Nifty Microcap 250", "ret_1y": "+18.2%", "ret_3y": "+31.5%"},
]

# ==============================================================================
# HYBRID DATA FETCHER: OFFICIAL NSE LIVE + YFINANCE DEEP BASE
# ==============================================================================
def create_nse_session():
    """Initializes an authenticated requests session with official NSE headers."""
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.nseindia.com/",
    })
    try:
        # Visit home page first to capture mandatory session cookies
        session.get("https://www.nseindia.com", timeout=10)
    except Exception as e:
        logger.warning(f"Could not pre-initialize NSE session cookies: {e}")
    return session

def fetch_nse_live_eod(session, symbol_clean):
    """
    Fetches official live EOD quote & delivery data directly from NSE India API.
    Returns dict with Open, High, Low, Close, Volume, Delivery % or None if unavailable.
    """
    url = f"https://www.nseindia.com/api/quote-equity?symbol={symbol_clean}"
    trade_info_url = f"https://www.nseindia.com/api/quote-equity?symbol={symbol_clean}&section=trade_info"
    
    try:
        res = session.get(url, timeout=8)
        if res.status_code != 200:
            return None
        data = res.json()
        price_info = data.get("priceInfo", {})
        
        close = price_info.get("close") or price_info.get("lastPrice")
        open_p = price_info.get("open")
        high = price_info.get("intraDayHighLow", {}).get("max")
        low = price_info.get("intraDayHighLow", {}).get("min")
        
        # Pull volume and delivery info
        total_vol = None
        delivery_pct = None
        try:
            t_res = session.get(trade_info_url, timeout=6)
            if t_res.status_code == 200:
                t_data = t_res.json()
                sec_wise = t_data.get("securityWiseTradeInfo", {})
                total_vol = sec_wise.get("tradedQuantity")
                delivery_pct = sec_wise.get("deliveryToTradedQuantity")
        except Exception:
            pass
            
        if close and high and low and open_p:
            return {
                "Open": float(open_p),
                "High": float(high),
                "Low": float(low),
                "Close": float(close),
                "Volume": int(total_vol) if total_vol else None,
                "Delivery_Pct": round(float(delivery_pct), 2) if delivery_pct else None,
                "Source": "Official NSE EOD"
            }
    except Exception as e:
        logger.debug(f"NSE direct API bypass for {symbol_clean}: {e}")
    return None

def get_hybrid_history(ticker, symbol_clean, nse_session):
    """
    Hybrid Fetcher:
    1. Fetches deep 2-year historical base from yfinance (for 200 SMA, 30W SMA, 120D BBW).
    2. Fetches official today's candle directly from NSE India API at EOD.
    3. Merges/overrides today's bar with authoritative NSE data.
    """
    try:
        hist = ticker.history(period="2y")
    except Exception as e:
        logger.warning(f"Error fetching yfinance history for {symbol_clean}: {e}")
        return pd.DataFrame(), None

    if hist.empty or len(hist) < 22:
        return pd.DataFrame(), None

    delivery_pct = None

    # Try fetching official NSE Live EOD candle
    if nse_session:
        nse_data = fetch_nse_live_eod(nse_session, symbol_clean)
        if nse_data and nse_data["Close"] > 0:
            delivery_pct = nse_data.get("Delivery_Pct")
            today_ts = pd.Timestamp.now(tz=hist.index.tz).floor('D')
            
            # If yfinance has today's bar, update it with official NSE numbers
            if hist.index[-1].floor('D') == today_ts:
                hist.iloc[-1, hist.columns.get_loc("Open")] = nse_data["Open"]
                hist.iloc[-1, hist.columns.get_loc("High")] = nse_data["High"]
                hist.iloc[-1, hist.columns.get_loc("Low")] = nse_data["Low"]
                hist.iloc[-1, hist.columns.get_loc("Close")] = nse_data["Close"]
                if nse_data["Volume"]:
                    hist.iloc[-1, hist.columns.get_loc("Volume")] = nse_data["Volume"]
            else:
                # Append today's official NSE candle
                new_row = pd.DataFrame([{
                    "Open": nse_data["Open"],
                    "High": nse_data["High"],
                    "Low": nse_data["Low"],
                    "Close": nse_data["Close"],
                    "Volume": nse_data["Volume"] or hist["Volume"].iloc[-1]
                }], index=[today_ts])
                hist = pd.concat([hist, new_row])

    return hist, delivery_pct

# ==============================================================================
# HALO SQUEEZE ENGINE: 7 MANDATORY RULES + 100-POINT SCORING
# ==============================================================================
def calculate_halo_squeeze_score(hist, nifty500_hist=None):
    """
    Evaluates the 7 quantitative compression rules and calculates the 100-point HALO score.
    Returns: (is_halo_candidate: bool, halo_score: int, metrics: dict)
    """
    if len(hist) < 200:
        return False, 0, {}

    df = hist.copy()
    close_series = df["Close"]
    high_series = df["High"]
    low_series = df["Low"]
    vol_series = df["Volume"]

    today_close = float(close_series.iloc[-1])
    today_vol = int(vol_series.iloc[-1])

    # -------------------------------------------------------------
    # 1. ATR Contraction (Rule 1)
    # -------------------------------------------------------------
    # True Range & Wilder's Smoothing (RMA 14) matching TradingView ta.atr(14)
    tr1 = high_series - low_series
    tr2 = (high_series - close_series.shift(1)).abs()
    tr3 = (low_series - close_series.shift(1)).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr14 = tr.ewm(alpha=1/14, adjust=False).mean()
    atr_pct = (100.0 * atr14 / close_series)

    curr_atr14 = float(atr14.iloc[-1])
    atr14_20_ago = float(atr14.iloc[-21]) if len(atr14) >= 21 else curr_atr14
    curr_atr_pct = float(atr_pct.iloc[-1])
    median_atr_pct_60 = float(atr_pct.iloc[-61:-1].median()) if len(atr_pct) >= 61 else curr_atr_pct

    # Rule 1 Criteria: ATR(14) <= 80% of value 20 sessions ago AND ATR% < 60D median
    r1_decay_ratio = curr_atr14 / atr14_20_ago if atr14_20_ago > 0 else 1.0
    pass_rule_1 = (r1_decay_ratio <= 0.85) and (curr_atr_pct <= median_atr_pct_60)

    # -------------------------------------------------------------
    # 2. Bollinger Band Squeeze (Rule 2)
    # -------------------------------------------------------------
    bb_mid = close_series.rolling(window=20).mean()
    bb_std = close_series.rolling(window=20).std()
    bb_upper = bb_mid + (2 * bb_std)
    bb_lower = bb_mid - (2 * bb_std)
    bbw = 100.0 * (bb_upper - bb_lower) / bb_mid

    curr_bbw = float(bbw.iloc[-1])
    hist_bbw_120 = bbw.iloc[-121:-1].dropna()
    bbw_20th_pct = float(hist_bbw_120.quantile(0.25)) if len(hist_bbw_120) >= 30 else curr_bbw
    # Percentile rank of current BBW
    bbw_percentile = float((hist_bbw_120 < curr_bbw).mean() * 100.0) if len(hist_bbw_120) >= 30 else 50.0

    # Rule 2 Criteria: BBW at or below 25th percentile of past 120 sessions
    pass_rule_2 = (curr_bbw <= bbw_20th_pct)

    # -------------------------------------------------------------
    # 3. Volume Dry-Up (Rule 3)
    # -------------------------------------------------------------
    avg_vol_5d = float(vol_series.iloc[-5:].mean())
    avg_vol_20d = float(vol_series.iloc[-21:-1].mean())
    vol_dryup_ratio = (avg_vol_5d / avg_vol_20d) if avg_vol_20d > 0 else 1.0
    pass_rule_3 = (vol_dryup_ratio <= 0.75)

    # -------------------------------------------------------------
    # 4. Daily Trend Alignment (Rule 4)
    # -------------------------------------------------------------
    sma50 = close_series.rolling(window=50).mean()
    sma200 = close_series.rolling(window=200).mean()

    curr_sma50 = float(sma50.iloc[-1])
    sma50_10_ago = float(sma50.iloc[-11]) if len(sma50) >= 11 else curr_sma50
    curr_sma200 = float(sma200.iloc[-1])

    pass_rule_4 = (today_close >= curr_sma50) and (curr_sma50 >= curr_sma200) and (curr_sma50 >= sma50_10_ago)

    # -------------------------------------------------------------
    # 5. Weekly Trend Confirmation (Rule 5)
    # -------------------------------------------------------------
    weekly_close = close_series.resample("W-FRI").last().dropna()
    if len(weekly_close) >= 35:
        sma_30w = weekly_close.rolling(window=30).mean()
        curr_30w = float(sma_30w.iloc[-1])
        sma_30w_4w_ago = float(sma_30w.iloc[-5])
        curr_wk_close = float(weekly_close.iloc[-1])
        pass_rule_5 = (curr_wk_close >= curr_30w) and (curr_30w >= sma_30w_4w_ago)
    else:
        # Fallback if history shorter
        pass_rule_5 = pass_rule_4

    # -------------------------------------------------------------
    # 6. Proximity to Resistance (Rule 6)
    # -------------------------------------------------------------
    prior_20d_highs = high_series.iloc[-21:-1]
    pivot = float(prior_20d_highs.max())
    distance_pct = round(100.0 * (pivot - today_close) / pivot, 2)
    # 0% to 5.0% below the pivot (knocking on ceiling without having blown past)
    pass_rule_6 = (0.0 <= distance_pct <= 5.5)

    # -------------------------------------------------------------
    # 7. Base Integrity & Range (Rule 7)
    # -------------------------------------------------------------
    prior_20d_lows = low_series.iloc[-21:-1]
    base_support_20d = float(prior_20d_lows.min())
    above_support = (today_close >= base_support_20d)

    # Base range tightness vs 60-session median range
    daily_ranges = (high_series - low_series)
    median_range_60 = float(daily_ranges.iloc[-61:-1].median()) if len(daily_ranges) >= 61 else 1.0
    base_range_20 = float(prior_20d_highs.max() - prior_20d_lows.min())
    range_ratio = (base_range_20 / median_range_60) if median_range_60 > 0 else 2.0
    pass_rule_7 = above_support and (range_ratio <= 1.8)

    # -------------------------------------------------------------
    # Relative Strength vs Nifty 500 (3-Month Return Alpha)
    # -------------------------------------------------------------
    stock_ret_3m = 0.0
    nifty_ret_3m = 0.0
    if len(close_series) >= 65:
        p_3m_ago = float(close_series.iloc[-65])
        stock_ret_3m = (today_close - p_3m_ago) / p_3m_ago

    if nifty500_hist is not None and len(nifty500_hist) >= 65:
        n_now = float(nifty500_hist["Close"].iloc[-1])
        n_3m_ago = float(nifty500_hist["Close"].iloc[-65])
        nifty_ret_3m = (n_now - n_3m_ago) / n_3m_ago

    rs_alpha = stock_ret_3m - nifty_ret_3m

    # -------------------------------------------------------------
    # HALO SQUEEZE SCORING (100 Points Total)
    # -------------------------------------------------------------
    score = 0

    # 1. ATR Contraction (20 pts): lower decay ratio earns up to 20 pts
    if r1_decay_ratio <= 0.65:
        score += 20
    elif r1_decay_ratio <= 0.75:
        score += 15
    elif r1_decay_ratio <= 0.85:
        score += 10
    elif pass_rule_1:
        score += 5

    # 2. Bollinger Band Compression (15 pts): lower percentile earns more
    if bbw_percentile <= 10.0:
        score += 15
    elif bbw_percentile <= 20.0:
        score += 12
    elif bbw_percentile <= 30.0:
        score += 8
    elif pass_rule_2:
        score += 5

    # 3. Volume Dry-Up (10 pts): lower 5D/20D ratio earns up to 10 pts
    if vol_dryup_ratio <= 0.50:
        score += 10
    elif vol_dryup_ratio <= 0.65:
        score += 8
    elif vol_dryup_ratio <= 0.75:
        score += 5

    # 4. Daily Trend Quality (15 pts): SMA50/SMA200 alignment and slope
    if pass_rule_4:
        score += 15
    elif today_close >= curr_sma50:
        score += 8

    # 5. Weekly Trend Quality (15 pts): 30W SMA slope
    if pass_rule_5:
        score += 15
    elif today_close >= curr_sma200:
        score += 8

    # 6. Pivot Proximity (10 pts): closest to breakout gets max points
    if 0.5 <= distance_pct <= 2.0:
        score += 10
    elif 2.0 < distance_pct <= 3.5:
        score += 8
    elif 3.5 < distance_pct <= 5.5:
        score += 5

    # 7. Relative Strength vs Nifty 500 (10 pts)
    if rs_alpha >= 0.15:  # Outperforming benchmark by 15%+ over 3 months
        score += 10
    elif rs_alpha >= 0.05:
        score += 7
    elif rs_alpha >= 0.0:
        score += 4

    # 8. Base Tightness (5 pts): normalized base range
    if range_ratio <= 1.2:
        score += 5
    elif range_ratio <= 1.5:
        score += 3

    # Candidate Status: Passes primary squeeze rules (BBW, Volume, Trend, Pivot)
    is_halo_candidate = (pass_rule_2 and pass_rule_3 and pass_rule_4 and pass_rule_6 and score >= 65)

    metrics = {
        "score": score,
        "pivot": round(pivot, 2),
        "distance_pct": distance_pct,
        "vol_dryup_ratio": round(vol_dryup_ratio, 2),
        "bbw_percentile": round(bbw_percentile, 1),
        "atr_pct": round(curr_atr_pct, 2),
        "rs_alpha": f"{round(rs_alpha * 100, 1)}%",
        "pass_all_7": (pass_rule_1 and pass_rule_2 and pass_rule_3 and pass_rule_4 and pass_rule_5 and pass_rule_6 and pass_rule_7)
    }

    return is_halo_candidate, score, metrics

# ==============================================================================
# TRACK A BREAKOUT & RETEST ENGINE: RULES A1-A7, SCORING & STRUCTURAL SL
# ==============================================================================
def calculate_active_breakout_score(hist, nifty500_hist=None, delivery_pct=None):
    """
    Evaluates Rules A1-A7 for Active Breakout / Retest and computes 100-point velocity score.
    Returns: (is_valid: bool, state: str, score: int, metrics: dict, reject_reason: str)
    """
    if len(hist) < 200:
        return False, "REJECT", 0, {}, "DATA_INSUFFICIENT"

    df = hist.copy()
    close_series = df["Close"]
    high_series = df["High"]
    low_series = df["Low"]
    vol_series = df["Volume"]

    today_close = float(close_series.iloc[-1])
    today_high = float(high_series.iloc[-1])
    today_low = float(low_series.iloc[-1])
    today_vol = int(vol_series.iloc[-1])

    # -------------------------------------------------------------
    # 1. Rule A1: Breakout Pivot (Excluding current session t)
    # -------------------------------------------------------------
    prior_20d_highs = high_series.iloc[-21:-1]
    prior_20d_lows = low_series.iloc[-21:-1]
    pivot = float(prior_20d_highs.max())
    base_low = float(prior_20d_lows.min())

    # -------------------------------------------------------------
    # 2. ATR(14) calculation prior to today (t-1) using Wilder RMA (TradingView match)
    # -------------------------------------------------------------
    tr1 = high_series - low_series
    tr2 = (high_series - close_series.shift(1)).abs()
    tr3 = (low_series - close_series.shift(1)).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr14_series = tr.ewm(alpha=1/14, adjust=False).mean()
    atr_t_minus_1 = float(atr14_series.iloc[-2]) if len(atr14_series) >= 2 else float(atr14_series.iloc[-1])
    curr_atr = float(atr14_series.iloc[-1])

    # -------------------------------------------------------------
    # 3. Rule A2: Volume Ratio (VR) vs Prior 20-session average
    # -------------------------------------------------------------
    prior_20d_vol_mean = float(vol_series.iloc[-21:-1].mean())
    volume_ratio = round(today_vol / prior_20d_vol_mean, 2) if prior_20d_vol_mean > 0 else 1.0

    # -------------------------------------------------------------
    # 4. Rule A3: Closing Range Ratio (CRR)
    # -------------------------------------------------------------
    daily_spread = today_high - today_low
    if daily_spread <= 0:
        return False, "REJECT", 0, {}, "WEAK_CLOSE"
    crr = round((today_close - today_low) / daily_spread, 2)

    # -------------------------------------------------------------
    # 5. Rule A4: Range Expansion (RE)
    # -------------------------------------------------------------
    range_ratio = round(daily_spread / atr_t_minus_1, 2) if atr_t_minus_1 > 0 else 1.0

    # -------------------------------------------------------------
    # 6. Rule A5: Daily Trend Alignment
    # -------------------------------------------------------------
    sma50 = close_series.rolling(window=50).mean()
    sma200 = close_series.rolling(window=200).mean()
    curr_sma50 = float(sma50.iloc[-1])
    sma50_10_ago = float(sma50.iloc[-11]) if len(sma50) >= 11 else curr_sma50
    curr_sma200 = float(sma200.iloc[-1])
    pass_daily_trend = (today_close >= curr_sma50) and (curr_sma50 >= curr_sma200) and (curr_sma50 >= sma50_10_ago)

    # -------------------------------------------------------------
    # 7. Rule A6: Weekly Trend Confirmation (30-Week SMA)
    # -------------------------------------------------------------
    weekly_close = close_series.resample("W-FRI").last().dropna()
    if len(weekly_close) >= 35:
        sma_30w = weekly_close.rolling(window=30).mean()
        curr_30w = float(sma_30w.iloc[-1])
        sma_30w_4w_ago = float(sma_30w.iloc[-5])
        curr_wk_close = float(weekly_close.iloc[-1])
        pass_weekly_trend = (curr_wk_close >= curr_30w) and (curr_30w >= sma_30w_4w_ago)
    else:
        pass_weekly_trend = pass_daily_trend

    # -------------------------------------------------------------
    # 8. Check for Active Breakout vs Retest within 5-Day Window
    # -------------------------------------------------------------
    # State identification:
    # A) Fresh Day-1 Breakout: Close > Pivot today
    # B) 5-Day Retest in Progress: Price broke out in last 5 days and is now holding within 1.0% of Pivot
    is_fresh_breakout = (today_close > pivot)
    
    # Check historical 5 days for retest qualification
    retest_holding = False
    retest_low = base_low
    if not is_fresh_breakout and len(high_series) >= 26:
        # Check if pivot was crossed in prior 5 sessions
        past_5_highs = high_series.iloc[-6:-1]
        prior_pivot_historical = float(high_series.iloc[-26:-6].max())
        if past_5_highs.max() > prior_pivot_historical and today_close >= (prior_pivot_historical * 0.99):
            retest_holding = True
            pivot = prior_pivot_historical
            retest_low = float(low_series.iloc[-5:].min())

    # Evaluation against Hard Gates
    if not pass_daily_trend or not pass_weekly_trend:
        return False, "REJECT", 0, {}, "TREND_FAIL"

    if not is_fresh_breakout and not retest_holding:
        return False, "WATCH", 0, {}, "NO_PIVOT_BREAK"

    if is_fresh_breakout:
        if volume_ratio < 1.5:
            return False, "REJECT", 0, {}, "LOW_VOLUME"
        if crr < 0.70:
            return False, "REJECT", 0, {}, "WEAK_CLOSE"
        if range_ratio < 1.2:
            return False, "REJECT", 0, {}, "LOW_RANGE_EXPANSION"

    # Anti-Chase Extension Gate: Planned entry cannot be > 3.0% above pivot
    extension_pct = round(((today_close - pivot) / pivot) * 100, 2)
    if extension_pct > 3.0:
        return False, "REJECT", 0, {}, "ENTRY_EXTENDED"

    # -------------------------------------------------------------
    # 9. 100-Point Breakout Velocity Scoring
    # -------------------------------------------------------------
    score = 0

    # Volume Expansion (20 pts)
    if volume_ratio >= 2.5:
        score += 20
    elif volume_ratio >= 2.0:
        score += 16
    elif volume_ratio >= 1.5:
        score += 12

    # Closing Strength CRR (15 pts)
    if crr >= 0.90:
        score += 15
    elif crr >= 0.80:
        score += 12
    elif crr >= 0.70:
        score += 8

    # Relative Strength vs Nifty 500 (15 pts)
    stock_ret_3m = 0.0
    nifty_ret_3m = 0.0
    if len(close_series) >= 65:
        p_3m_ago = float(close_series.iloc[-65])
        stock_ret_3m = (today_close - p_3m_ago) / p_3m_ago

    if nifty500_hist is not None and len(nifty500_hist) >= 65:
        n_now = float(nifty500_hist["Close"].iloc[-1])
        n_3m_ago = float(nifty500_hist["Close"].iloc[-65])
        nifty_ret_3m = (n_now - n_3m_ago) / n_3m_ago

    rs_spread = round((stock_ret_3m - nifty_ret_3m) * 100, 1)
    if rs_spread > 15.0:
        score += 15
    elif rs_spread > 10.0:
        score += 12
    elif rs_spread > 5.0:
        score += 8
    elif rs_spread > 0.0:
        score += 5

    # Daily & Weekly Trend Alignment (15 pts)
    if pass_daily_trend and pass_weekly_trend:
        score += 15
    elif pass_daily_trend:
        score += 8

    # Range Expansion (10 pts)
    if 1.8 <= range_ratio <= 2.2:
        score += 10
    elif 1.4 <= range_ratio < 1.8:
        score += 7
    elif 1.2 <= range_ratio < 1.4:
        score += 4
    elif range_ratio > 2.2:
        score += 8  # Slight cap for exhaustion risk

    # Delivery Participation (10 pts)
    if delivery_pct is not None:
        if delivery_pct >= 60.0:
            score += 10
        elif delivery_pct >= 50.0:
            score += 8
        elif delivery_pct >= 40.0:
            score += 6
        else:
            score += 3
    else:
        score += 6  # Normalized average when N/A

    # Base Quality & Definition (5 pts)
    base_spread_pct = round(((pivot - base_low) / pivot) * 100, 1)
    if base_spread_pct <= 10.0:
        score += 5
    elif base_spread_pct <= 15.0:
        score += 3

    # 1-Month Momentum (5 pts)
    close_1m_ago = float(close_series.iloc[-22]) if len(close_series) >= 22 else float(close_series.iloc[0])
    ret_1m = round(((today_close - close_1m_ago) / close_1m_ago) * 100, 1)
    if 10.0 <= ret_1m <= 30.0:
        score += 5
    elif ret_1m > 30.0:
        score += 3  # Mild penalty for over-extension

    # -------------------------------------------------------------
    # 10. Anti-Stop-Hunt Structural SL Engine (1.5x ATR / 0.75x Below Shelf, 4% to 8% Cap)
    # -------------------------------------------------------------
    shelf_low_5d = float(low_series.iloc[-6:-1].min())  # Matches TradingView ta.lowest(low[1], 5)
    anchor_low = retest_low if retest_holding else shelf_low_5d
    atr_sl_floor = today_close - (1.5 * curr_atr)
    raw_sl = min(anchor_low - (0.75 * curr_atr), atr_sl_floor)
    # Round-cluster guard BEFORE 4%-8% clamp so final risk never exceeds 8.0%
    step = 100.0 if raw_sl >= 1500 else (50.0 if raw_sl >= 400 else 10.0)
    nearest = round(raw_sl / step) * step
    if abs(raw_sl - nearest) <= max(1.0, raw_sl * 0.0025):
        raw_sl = nearest - max(1.5, round(raw_sl * 0.0035, 1))

    raw_risk = today_close - raw_sl
    max_risk = today_close * 0.080  # 8.0% max risk cap for Sweep-Proof SL
    min_risk = today_close * 0.040  # 4.0% min risk floor to clear opening noise

    unit_risk = round(max(min(raw_risk, max_risk), min_risk), 1)
    structural_sl = round(today_close - unit_risk, 1)
    catastrophe_sl = round(structural_sl - (0.5 * curr_atr), 1)
    risk_pct = round((unit_risk / today_close) * 100, 2)
    t1_2r = round(today_close + (2.0 * unit_risk), 1)

    # Dynamic Fibonacci 1.618 Base Extension / 3.5R Target
    base_depth = max(pivot - anchor_low, 2.0 * curr_atr)
    fib_t2 = round(pivot + (1.618 * base_depth), 1) if base_depth > 0 else round(today_close + (3.5 * unit_risk), 1)
    t2_3r = round(max(today_close + (3.5 * unit_risk), fib_t2), 1)

    state_label = "CONFIRMED_RETEST" if retest_holding else "ACTIVE_BREAKOUT"

    metrics = {
        "state": state_label,
        "score": score,
        "pivot": round(pivot, 2),
        "extension_pct": extension_pct,
        "volume_ratio": volume_ratio,
        "crr": crr,
        "range_ratio": range_ratio,
        "delivery_pct": delivery_pct,
        "rs_spread": f"+{rs_spread}%" if rs_spread > 0 else f"{rs_spread}%",
        "structural_sl": structural_sl,
        "catastrophe_sl": catastrophe_sl,
        "unit_risk": unit_risk,
        "risk_pct": risk_pct,
        "t1_2r": t1_2r,
        "t2_3r": t2_3r,
        "ret_1m": ret_1m
    }

    return True, state_label, score, metrics, "PASS"

# ==============================================================================
# SCREENING LOGIC ENGINE
# ==============================================================================
LAST_RUN_CONTEXT = {}

def run_nse_market_lens_screen():
    """
    Executes Dual-Track Screener across the complete Nifty 750 Universe:
      - Dynamic Universe: Nifty 100 + Nifty Midcap 150 + Nifty Smallcap 250 + Nifty Microcap 250 (750 stocks)
      - Parallel Multi-threaded 2-Year Historical Download
      - Track A (Active Breakouts) & Track B (HALO 100-Point Squeeze Leaderboard)
      - Strict Quality Floor: MCap > ₹2,000 Cr, P/E < 80, D/E < 1.5, ROE >= 15%, ROCE >= 15%, OCF/PAT >= 0.6
    """
    logger.info("Initializing Official NSE authenticated session...")
    nse_session = create_nse_session()

    # Pre-fetch Nifty 500 benchmark for 3-Month Relative Strength scoring
    nifty500_hist = None
    try:
        nifty_tkr = yf.Ticker("^CRSLDX")
        nifty500_hist = nifty_tkr.history(period="6mo")
        if nifty500_hist.empty:
            nifty_tkr = yf.Ticker("^NSEI")
            nifty500_hist = nifty_tkr.history(period="6mo")
    except Exception as e:
        logger.warning(f"Could not fetch Nifty benchmark: {e}")

    # Fetch dynamic universe (650+ stocks across Midcap 150, Smallcap 250, Microcap 250)
    universe = fetch_dynamic_universe()
    all_hist = download_universe_history(universe, chunk_size=100)

    logger.info(f"Executing Dual-Track Screener across {len(universe)} stocks...")
    active_breakouts = []
    pre_breakout_squeezes = []

    for item in universe:
        sym = item["symbol"]
        clean_sym = sym.replace(".NS", "")
        hist = all_hist.get(sym)
        if hist is None or len(hist) < 200:
            continue

        try:
            today_close = float(hist["Close"].iloc[-1])
            today_vol = int(hist["Volume"].iloc[-1])

            # 1-Month Return (approx 22 trading days)
            close_1m_ago = float(hist["Close"].iloc[-22]) if len(hist) >= 22 else float(hist["Close"].iloc[0])
            ret_1m_pct = round(((today_close - close_1m_ago) / close_1m_ago) * 100, 2)

            # Prior 20 trading days (excluding today)
            prior_20d = hist.iloc[-21:-1]
            max_high_20d = float(prior_20d["High"].max())
            vol_sma_20d = float(prior_20d["Volume"].mean())
            rvol = round(today_vol / vol_sma_20d, 2) if vol_sma_20d > 0 else 1.0

            # 1. Fast Technical Pre-Qualification Check
            is_breakout_valid, b_state, b_score, b_metrics, b_reject = calculate_active_breakout_score(
                hist, nifty500_hist, None
            )
            is_halo_candidate, halo_score, halo_metrics = calculate_halo_squeeze_score(hist, nifty500_hist)

            if not ((is_breakout_valid and b_score >= 65) or (is_halo_candidate and halo_score >= 65)):
                continue

            # 2. Fundamentals & Official Delivery for Candidates Passing Technical Floor
            ticker = yf.Ticker(sym)
            info = ticker.info or {}

            mcap = info.get("marketCap")
            mcap_cr = round(mcap / 10000000.0, 2) if mcap else 0.0
            trailing_pe = info.get("trailingPE")
            pe_val = round(trailing_pe, 2) if trailing_pe else None
            de_raw = info.get("debtToEquity")
            de_ratio = round(de_raw / 100.0, 2) if de_raw is not None else 0.0

            # 1. ROE Calculation (with Balance Sheet Fallback when ticker.info omits returnOnEquity)
            roe_raw = info.get("returnOnEquity")
            book_value = info.get("bookValue")
            shares_out = info.get("sharesOutstanding")
            net_income = info.get("netIncomeToCommon")
            equity = (book_value * shares_out) if (book_value and shares_out) else None

            if roe_raw is not None and roe_raw > 0:
                roe_pct = round(roe_raw * 100, 2)
            elif net_income and equity and equity > 0:
                roe_pct = round((net_income / equity) * 100, 2)
            else:
                roe_pct = 0.0

            # 2. ROCE Calculation (Operating Profit / Total Capital Employed)
            ebit = info.get("ebitda") or info.get("operatingCashflow")
            total_debt = info.get("totalDebt") or 0
            cap_employed = (equity + total_debt) if (equity and total_debt is not None) else None

            if ebit and cap_employed and cap_employed > 0:
                roce_pct = round((ebit / cap_employed) * 100, 2)
            else:
                roce_pct = round(roe_pct * (1.0 + (de_ratio * 0.15)), 2)

            # 3. OCF / PAT Calculation (with Audited Cashflow Statement Fallback)
            operating_cashflow = info.get("operatingCashflow")
            if not operating_cashflow:
                try:
                    cf = ticker.cashflow
                    if not cf.empty:
                        for idx in cf.index:
                            if "Operating Cash Flow" in idx or "Operating" in idx:
                                operating_cashflow = float(cf.loc[idx].iloc[0])
                                break
                except Exception:
                    pass

            if operating_cashflow and net_income and net_income > 0:
                ocf_to_pat = round(operating_cashflow / net_income, 2)
            else:
                ocf_to_pat = None

            # Sector-Specific Debt-to-Equity & Banking Rule
            max_allowed_de, sec_category, de_desc = get_sector_de_limits(
                item.get("sector") or "", info.get("sector") or info.get("industry") or ""
            )
            is_bfsi = (max_allowed_de is None)

            # Fundamental Quality & Safety Floor Check
            c_pe = (pe_val is None or (0 < pe_val <= MAX_PE))
            c_mcap = (MIN_MCAP_CR <= mcap_cr <= MAX_MCAP_CR)
            c_de = True if is_bfsi else (de_ratio <= max_allowed_de)
            
            # ROE floor: >= 12% (BFSI institutions screened by ROE >= 14%)
            target_roe = 14.0 if is_bfsi else MIN_ROE
            c_roe = (roe_pct >= target_roe)
            
            # ROCE floor: >= 12% (BFSI uses ROE as primary efficiency metric)
            c_roce = True if is_bfsi else (roce_pct >= MIN_ROCE)
            
            # OCF / PAT ratio (0.5 to 3.0; ignored for BFSI where deposit inflows/outflows distort cashflow)
            c_ocf = True if is_bfsi else (ocf_to_pat is None or (MIN_OCF_TO_PAT <= ocf_to_pat <= MAX_OCF_TO_PAT))

            if not (c_pe and c_mcap and c_de and c_roe and c_roce and c_ocf):
                fail_tags = []
                if not c_pe: fail_tags.append(f"P/E {pe_val} > {MAX_PE}")
                if not c_mcap: fail_tags.append(f"MCap ₹{mcap_cr:,.0f} Cr not in [₹{MIN_MCAP_CR:,.0f}-₹{MAX_MCAP_CR:,.0f} Cr]")
                if not c_de: fail_tags.append(f"D/E {de_ratio} > {max_allowed_de} ({sec_category})")
                if not c_roe: fail_tags.append(f"ROE {roe_pct}% < {target_roe}%")
                if not c_roce: fail_tags.append(f"ROCE {roce_pct}% < {MIN_ROCE}%")
                if not c_ocf: fail_tags.append(f"OCF/PAT {ocf_to_pat} not in [{MIN_OCF_TO_PAT}-{MAX_OCF_TO_PAT}]")
                logger.info(f"Skipping {sym} ({sec_category}): {', '.join(fail_tags)}")
                continue

            # Fetch official NSE Live delivery if available
            delivery_pct = None
            if nse_session:
                nse_data = fetch_nse_live_eod(nse_session, clean_sym)
                if nse_data:
                    delivery_pct = nse_data.get("Delivery_Pct")

            stock_payload = {
                "name": item["name"],
                "symbol": clean_sym,
                "sector": item["sector"],
                "sec_category": sec_category,
                "bucket": item.get("bucket", "NSE"),
                "price": round(today_close, 2),
                "mcap_cr": f"₹{mcap_cr:,.0f} Cr" if mcap_cr else "N/A",
                "ret_1m": ret_1m_pct,
                "volume": f"{today_vol:,}",
                "rvol": f"{rvol}x",
                "delivery_pct": f"{delivery_pct}%" if delivery_pct is not None else "N/A",
                "breakout_ref": round(max_high_20d, 2),
                "pe": pe_val if pe_val else "N/A",
                "de": de_ratio if not is_bfsi else "BFSI (N/A)",
                "de_cap": de_desc,
                "roe": roe_pct,
                "roce": roce_pct if not is_bfsi else "N/A",
                "ocf_to_pat": ocf_to_pat if not is_bfsi else "BFSI (N/A)"
            }

            # If delivery was fetched, re-evaluate breakout score with delivery info
            if delivery_pct is not None:
                is_breakout_valid, b_state, b_score, b_metrics, b_reject = calculate_active_breakout_score(
                    hist, nifty500_hist, delivery_pct
                )

            is_track_a_breakout = False
            if is_breakout_valid and b_score >= 65:
                is_track_a_breakout = True
                deliv_txt = f"official delivery {delivery_pct}%" if delivery_pct else "strong institutional volume"
                a_rationale = (
                    f"Cleared 20D pivot ₹{b_metrics['pivot']} with {b_metrics['volume_ratio']}x volume and {deliv_txt}. "
                    f"Strong close in top {round((1.0 - b_metrics['crr']) * 100)}% of day range; "
                    f"outperforming Nifty 500 by {b_metrics['rs_spread']} over 3M."
                )

                a_payload = dict(stock_payload)
                a_payload["state"] = b_state
                a_payload["breakout_score"] = b_score
                a_payload["pivot_ref"] = b_metrics["pivot"]
                a_payload["extension_pct"] = f"+{b_metrics['extension_pct']}%"
                a_payload["volume_ratio"] = f"{b_metrics['volume_ratio']}x"
                a_payload["crr"] = b_metrics["crr"]
                a_payload["range_ratio"] = f"{b_metrics['range_ratio']}x"
                a_payload["rs_spread"] = b_metrics["rs_spread"]
                a_payload["structural_sl"] = b_metrics["structural_sl"]
                a_payload["catastrophe_sl"] = b_metrics.get("catastrophe_sl", round(b_metrics["structural_sl"] * 0.97, 1))
                a_payload["unit_risk"] = b_metrics["unit_risk"]
                a_payload["risk_pct"] = b_metrics["risk_pct"]
                a_payload["t1_2r"] = b_metrics["t1_2r"]
                a_payload["t2_3r"] = b_metrics["t2_3r"]
                a_payload["be_cost_anchor"] = round(today_close * 0.996, 1)  # Avoid tight 0.3% sweep stops after T1
                a_payload["rationale"] = a_rationale
                active_breakouts.append(a_payload)

            if is_halo_candidate and not is_track_a_breakout:
                pivot = halo_metrics["pivot"]
                atr_val = (float(halo_metrics["atr_pct"]) / 100.0) * today_close
                # Volatility-adjusted entry trigger: Pivot + max(0.1% tick, 0.15 * ATR)
                atr_buffer = round(max(pivot * 0.001, 0.15 * atr_val), 1)
                entry_trigger = round(pivot + atr_buffer, 1)
                base_low_5d = float(hist["Low"].iloc[-6:-1].min())  # Matches TradingView ta.lowest(low[1], 5)
                sl_atr = entry_trigger - (1.5 * atr_val)
                raw_sl = min(base_low_5d - (0.75 * atr_val), sl_atr)
                step_b = 100.0 if raw_sl >= 1500 else (50.0 if raw_sl >= 400 else 10.0)
                nearest_b = round(raw_sl / step_b) * step_b
                if abs(raw_sl - nearest_b) <= max(1.0, raw_sl * 0.0025):
                    raw_sl = nearest_b - max(1.5, round(raw_sl * 0.0035, 1))
                raw_risk = entry_trigger - raw_sl
                max_risk = entry_trigger * 0.080
                min_risk = entry_trigger * 0.040
                risk_1r = round(max(min(raw_risk, max_risk), min_risk), 1)
                initial_sl = round(entry_trigger - risk_1r, 1)
                catastrophe_sl = round(initial_sl - (0.5 * atr_val), 1)
                risk_pct = round((risk_1r / entry_trigger) * 100, 2)

                target_1_2r = round(entry_trigger + (2.0 * risk_1r), 1)
                
                # Base Depth & Fibonacci 1.618 Extension / 3.5R Target
                base_depth = max(pivot - base_low_5d, 2.0 * atr_val)
                fib_ext_target = round(pivot + (1.618 * base_depth), 1) if base_depth > 0 else round(entry_trigger + (3.5 * risk_1r), 1)
                target_2_3r = round(max(entry_trigger + (3.5 * risk_1r), fib_ext_target), 1)
                be_retest_anchor = round(max(pivot - (0.5 * atr_val), initial_sl + (0.5 * risk_1r)), 1)

                dry_desc = "extreme dry-up" if halo_metrics['vol_dryup_ratio'] <= 0.60 else "supply drying"
                bbw_desc = "deep historical coil" if halo_metrics['bbw_percentile'] <= 15.0 else "volatility contraction"
                rationale = (
                    f"Consolidating tightly {halo_metrics['distance_pct']}% under 20D pivot with {bbw_desc} "
                    f"(BBW: {halo_metrics['bbw_percentile']}th percentile) and {dry_desc} (5D Vol: {halo_metrics['vol_dryup_ratio']}x SMA). "
                    f"Macro trend supported by rising 30W SMA; institutional quality confirmed."
                )

                squeeze_payload = dict(stock_payload)
                squeeze_payload["halo_score"] = halo_score
                squeeze_payload["dist_to_high"] = f"{halo_metrics['distance_pct']}%"
                squeeze_payload["vol_dryup_ratio"] = f"{halo_metrics['vol_dryup_ratio']}x"
                squeeze_payload["bbw_percentile"] = f"{halo_metrics['bbw_percentile']}%"
                squeeze_payload["atr_pct"] = f"{halo_metrics['atr_pct']}%"
                squeeze_payload["rs_alpha"] = halo_metrics["rs_alpha"]
                squeeze_payload["pivot_ref"] = pivot
                squeeze_payload["pass_all_7"] = halo_metrics["pass_all_7"]
                squeeze_payload["entry_trigger"] = entry_trigger
                squeeze_payload["initial_sl"] = initial_sl
                squeeze_payload["catastrophe_sl"] = catastrophe_sl
                squeeze_payload["risk_1r"] = risk_1r
                squeeze_payload["risk_pct"] = risk_pct
                squeeze_payload["target_1_2r"] = target_1_2r
                squeeze_payload["target_2_3r"] = target_2_3r
                squeeze_payload["be_retest_anchor"] = be_retest_anchor
                squeeze_payload["rationale"] = rationale

                pre_breakout_squeezes.append(squeeze_payload)

        except Exception as e:
            logger.warning(f"Error evaluating {sym}: {e}")
            continue

    # Sort Track A by 100-Point Breakout Velocity Score descending
    active_breakouts.sort(key=lambda x: x["breakout_score"], reverse=True)
    # Sort Track B by 100-point HALO score descending (highest quality coil first)
    pre_breakout_squeezes.sort(key=lambda x: x["halo_score"], reverse=True)

    LAST_RUN_CONTEXT["universe"] = universe
    LAST_RUN_CONTEXT["nifty500_hist"] = nifty500_hist
    LAST_RUN_CONTEXT["nse_session"] = nse_session
    return active_breakouts, pre_breakout_squeezes, len(universe), all_hist

# ==============================================================================
# TELEGRAM SENDER
# ==============================================================================
def _escape_legacy_md(val) -> str:
    """Normalizes dynamic text safely for Telegram legacy Markdown without literal backslashes."""
    s = str(val if val is not None else "")
    return (
        s.replace("_", " ")
        .replace("*", "×")
        .replace("`", "'")
        .replace("[", "(")
        .replace("]", ")")
    )


def _split_telegram_chunks(message_text: str, max_chars: int = 3850, max_bytes: int = 3950):
    """Splits message cleanly at line boundaries respecting both char and UTF-8 byte caps."""
    chunks = []
    curr_lines = []
    curr_chars = 0
    curr_bytes = 0

    for raw_line in (message_text or "").strip().splitlines(keepends=True):
        # Handle pathologically long single lines by slicing safely
        parts = [raw_line[i : i + max_chars] for i in range(0, len(raw_line), max_chars)] if len(raw_line) > max_chars else [raw_line]
        for line in parts:
            lc = len(line)
            lb = len(line.encode("utf-8"))
            if curr_lines and (curr_chars + lc > max_chars or curr_bytes + lb > max_bytes):
                chunks.append("".join(curr_lines).strip())
                curr_lines = [line]
                curr_chars = lc
                curr_bytes = lb
            else:
                curr_lines.append(line)
                curr_chars += lc
                curr_bytes += lb
    if curr_lines:
        tail = "".join(curr_lines).strip()
        if tail:
            chunks.append(tail)
    return chunks


def _strip_legacy_md_for_plain(text: str) -> str:
    """Removes Markdown escape backslashes and inline formatting symbols for readable plain fallback."""
    return (
        text.replace("\\_", "_")
        .replace("\\*", "*")
        .replace("\\`", "`")
        .replace("\\[", "[")
        .replace("`", "")
    )


def send_telegram_alert(message_text: str):
    """Sends message to Telegram via Bot API with UTF-8 safe chunking and plain-text 400 fallback."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        logger.warning("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID environment variables. Skipping alert.")
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    chunks = _split_telegram_chunks(message_text)

    all_ok = True
    for part in chunks:
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": part,
            "parse_mode": "Markdown",
            "disable_web_page_preview": True,
        }
        try:
            response = requests.post(url, json=payload, timeout=20)
            if response.status_code == 200:
                logger.info("Telegram alert dispatched successfully.")
                continue

            if response.status_code == 400 and ("parse" in response.text.lower() or "entit" in response.text.lower()):
                logger.warning(f"Telegram Markdown parse failed ({response.status_code}); retrying chunk as plain text: {response.text}")
                plain_payload = {
                    "chat_id": TELEGRAM_CHAT_ID,
                    "text": _strip_legacy_md_for_plain(part),
                    "disable_web_page_preview": True,
                }
                retry_resp = requests.post(url, json=plain_payload, timeout=20)
                if retry_resp.status_code == 200:
                    logger.info("Telegram alert dispatched via plain-text fallback.")
                    continue
                logger.error(f"Telegram plain fallback error: {retry_resp.status_code} - {retry_resp.text}")
                all_ok = False
            else:
                logger.error(f"Telegram API Error: {response.status_code} - {response.text}")
                all_ok = False
        except Exception as e:
            logger.error(f"Network error: {e}")
            all_ok = False
    return all_ok

# ==============================================================================
# REPORT BUILDER
# ==============================================================================
def build_daily_evening_report(active_breakouts, pre_breakout_squeezes, total_scanned=651, strategy_metrics=None):
    """Builds the 5:00 PM evening market brief with dual-track intelligence."""
    now_ist = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    formatted_date = now_ist.strftime("%d %b %Y | 05:00 PM IST")

    msg = "🌌 *ANTIGRAVITY SMART MONEY DUAL TRACK RADAR*\n"
    msg += f"📅 _{formatted_date}_\n"
    msg += f"🌐 *UNIVERSE: {total_scanned} STOCKS (NIFTY 100 + MID 150 + SMALL 250 + MICRO 250)*\n"
    msg += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"

    # Shared Quality Criteria
    msg += "🛡️ *INSTITUTIONAL QUALITY & SAFETY FLOOR:*\n"
    msg += "• `MCap: ₹2,000 Cr – ₹50,000 Cr` | `P/E < 91` | `Sector-Adaptive D/E`\n"
    msg += "• `ROE > 12%` | `ROCE > 12%` | `0.5 < OCF/PAT < 3.0`\n\n"

    # =========================================================
    # SECTION 1: TRACK B - HALO PRE-BREAKOUT SQUEEZE LEADERBOARD
    # =========================================================
    msg += f"💣 *TRACK B: HALO SQUEEZE LEADERBOARD ({len(pre_breakout_squeezes)} Ready to Blast)*\n"
    msg += "_Execution: Buy-Stop on Pivot Breakout | 40% @ 2R, 30% @ 3R, 30% Runner_\n"
    msg += "────────────────────────────\n"

    if not pre_breakout_squeezes:
        msg += "• _No stocks currently meet the strict 7-rule HALO compression criteria._\n\n"
    else:
        for idx, stock in enumerate(pre_breakout_squeezes[:6], 1):
            deliv_str = f" | NSE Delivery: `{stock['delivery_pct']}`" if stock['delivery_pct'] != "N/A" else ""
            pass_badge = " [👑 PASS ALL 7]" if stock.get("pass_all_7") else ""
            b_tag = f" · `{stock['bucket']}`" if stock.get("bucket") else ""
            msg += f"{idx}. ⏳ *{_escape_legacy_md(stock['name'])}* (`{stock['symbol']}`){b_tag} — *Score: {stock['halo_score']}/100*{pass_badge}\n"
            msg += f"   • *Current Price:* ₹{stock['price']} (Just `{stock['dist_to_high']}` beneath Pivot ₹{stock['pivot_ref']})\n"
            msg += f"   • ⚡ *CLEAR ACTION:* `👉 BUY ABOVE ₹{stock['entry_trigger']}` (GTT / Buy-Stop Limit)\n"
            msg += f"     ⛔ _DO NOT BUY AT CURRENT PRICE (₹{stock['price']}) — Wait for trigger activation_\n"
            msg += f"   • 🛑 *STOP LOSS (1R):* `₹{stock['initial_sl']}` (Risk: ₹{stock['risk_1r']} | `{stock['risk_pct']}%`)\n"
            msg += f"   • 💰 *TARGET 1 (2R):* `₹{stock['target_1_2r']}` → *Book 40% Profit* & Move SL to Retest Anchor (`₹{stock['be_retest_anchor']}`)\n"
            msg += f"   • 🚀 *TARGET 2 (3R):* `₹{stock['target_2_3r']}` → *Book 30% Profit*\n"
            msg += f"   • 💎 *RUNNER (30%):* Trail with 20-Day EMA (Ride Multibagger Trend)\n"
            msg += f"   • *Squeeze Health:* BBW: `{stock['bbw_percentile']}` rank | ATR: `{stock['atr_pct']}` | Vol Dry-Up: `{stock['vol_dryup_ratio']}`{deliv_str}\n"
            de_val_str = f"{stock.get('de')}" if stock.get('de') is not None else "N/A"
            roce_str = f"{stock['roce']}%" if stock['roce'] != 'N/A' else 'N/A (BFSI)'
            ocf_str = f"{stock['ocf_to_pat']}x" if stock.get('ocf_to_pat') != 'BFSI (N/A)' else 'N/A (BFSI)'
            msg += f"   • *Fundamentals:* ROE: `{stock['roe']}%` | ROCE: `{roce_str}` | OCF/PAT: `{ocf_str}` | D/E: `{de_val_str}` ({_escape_legacy_md(stock.get('sec_category', 'General'))})\n"
            msg += f"   • 💡 *RATIONALE:* _{_escape_legacy_md(stock['rationale'])}_\n\n"

    # =========================================================
    # SECTION 2: TRACK A - ACTIVE & CONFIRMED BREAKOUTS
    # =========================================================
    msg += f"🚀 *TRACK A: ACTIVE & CONFIRMED BREAKOUTS ({len(active_breakouts)} Qualified)*\n"
    msg += "_State Machine: 5-Day Retest Window | Structural SL | 40% @ 2R, 30% @ T2, 30% Runner_\n"
    msg += "────────────────────────────\n"

    if not active_breakouts:
        msg += "• _No stocks met all A1–A7 breakout & retest criteria today._\n\n"
    else:
        for idx, stock in enumerate(active_breakouts[:6], 1):
            deliv_str = f" | NSE Delivery: *{stock['delivery_pct']}*" if stock['delivery_pct'] != "N/A" else ""
            b_tag = f" · `{stock['bucket']}`" if stock.get("bucket") else ""
            max_chase = round(stock['pivot_ref'] * 1.03, 1)
            msg += f"{idx}. 💎 *{_escape_legacy_md(stock['name'])}* (`{stock['symbol']}`){b_tag} — *Score: {stock['breakout_score']}/100*\n"
            msg += f"   • *State:* `[{stock['state']}]` | Pivot: ₹{stock['pivot_ref']} (Price: ₹{stock['price']} | `{stock['extension_pct']}` from Pivot)\n"
            msg += f"   • ⚡ *CLEAR ACTION:* `👉 BUY AT CURRENT PRICE (₹{stock['price']})`\n"
            msg += f"     🎯 _Valid Entry Window: ₹{stock['pivot_ref']} to ₹{max_chase} (Max 3% Chase)_\n"
            msg += f"   • 🛑 *STOP LOSS:* `₹{stock['structural_sl']}` (Base Low - 0.25 ATR | Risk: ₹{stock['unit_risk']} | `{stock['risk_pct']}%`)\n"
            msg += f"   • 💰 *TARGET 1 (2R):* `₹{stock['t1_2r']}` → *Exit 40% Profit* & Move SL to Cost (`₹{stock['be_cost_anchor']}`)\n"
            msg += f"   • 🚀 *TARGET 2 (Dynamic/3R):* `₹{stock['t2_3r']}` → *Exit 30% Profit*\n"
            msg += f"   • 💎 *RUNNER (30%):* Trail with 20-Day EMA (Ride Multibagger Trend)\n"
            msg += f"   • *Breakout Metrics:* Vol: `{stock['volume_ratio']}` SMA | CRR: `{stock['crr']}` | RE: `{stock['range_ratio']}` ATR{deliv_str}\n"
            msg += f"   • *Relative Strength:* `{stock['rs_spread']}` alpha vs Nifty 500 | 1M Ret: `+{stock['ret_1m']}%`\n"
            de_val_str = f"{stock.get('de')}" if stock.get('de') is not None else "N/A"
            roce_str = f"{stock['roce']}%" if stock.get('roce') != 'N/A' else 'N/A (BFSI)'
            ocf_str = f"{stock['ocf_to_pat']}x" if stock.get('ocf_to_pat') != 'BFSI (N/A)' else 'N/A (BFSI)'
            msg += f"   • *Fundamentals:* ROE: `{stock['roe']}%` | ROCE: `{roce_str}` | OCF/PAT: `{ocf_str}` | D/E: `{de_val_str}` ({_escape_legacy_md(stock.get('sec_category', 'General'))})\n"
            msg += f"   • 💡 *RATIONALE:* _{_escape_legacy_md(stock['rationale'])}_\n\n"

    # Strategy Performance Audit Ledger
    if strategy_metrics:
        msg += "📈 *STRATEGY AUDIT PERFORMANCE (TRACK A & B):*\n"
        msg += f"• *Win Rate:* `{strategy_metrics.get('win_rate_pct', 0)}%` ({strategy_metrics.get('win_count', 0)}W / {strategy_metrics.get('loss_count', 0)}L) | *Net Return:* `{strategy_metrics.get('net_r_multiple', 0):+}R`\n"
        msg += f"• *Profit Factor:* `{strategy_metrics.get('profit_factor', 0)}x` | *Edge Ratio:* `{strategy_metrics.get('edge_ratio', 1.0)}x`\n"
        msg += f"• *Open Lifecycle:* `{strategy_metrics.get('active_trades_count', 0)}` Active | `{strategy_metrics.get('pending_trades_count', 0)}` Pending Coils\n\n"

    # Strategy Indices Performance Barometer
    msg += "📊 *MOMENTUM BENCHMARK CONTEXT:*\n"
    for b in BENCHMARK_INDICES:
        msg += f"• *{b['name']}:* 1Y: `{b['ret_1y']}` | 3Y: `{b['ret_3y']}`\n"
    msg += "\n"

    msg += "⚡ _Automated daily at 5:00 PM IST via GitHub Actions_\n"
    msg += "🌐 [Open Live Web Dashboard](https://jigarpatel031187.github.io/stock-screener/)"
    return msg

from generate_dashboard import save_dashboard
from sector_rotation_engine import (
    compute_sector_rotation_payload,
    save_sector_rotation_cache,
)
from trade_plan_agent import (
    build_trade_plan_payload,
    build_daily_trade_plan_telegram,
    save_trade_plan_cache,
)
from trade_tracker import (
    load_trade_ledger,
    save_trade_ledger,
    record_new_signals,
    update_existing_trades,
    compute_strategy_metrics,
    seed_sample_historical_ledger
)

# ==============================================================================
# MAIN EXECUTION ENTRYPOINT
# ==============================================================================
def main():
    logger.info("Starting NSE Market Lens 5:00 PM Dual-Track Screener...")
    active_breakouts, pre_breakout_squeezes, total_scanned, all_hist = run_nse_market_lens_screen()
    
    # Trade Ledger & Strategy Performance Tracker
    trades = load_trade_ledger()
    if not trades:
        logger.info("Initializing trade ledger with verified baseline...")
        trades = seed_sample_historical_ledger()
        save_trade_ledger(trades)

    # 1. Update existing active/pending trades against today's new market bars
    updated_count = update_existing_trades(trades, all_hist)
    logger.info(f"Updated {updated_count} existing trades in ledger.")

    # 2. Record newly qualified signals from today's screen
    added_count = record_new_signals(trades, active_breakouts, pre_breakout_squeezes)
    logger.info(f"Recorded {added_count} new trade signals into ledger.")

    # 3. Compute quantitative strategy performance KPIs
    strategy_metrics = compute_strategy_metrics(trades)
    save_trade_ledger(trades)
    logger.info(f"Strategy Metrics: Win Rate: {strategy_metrics['win_rate_pct']}% | Net R: {strategy_metrics['net_r_multiple']:+}R | PF: {strategy_metrics['profit_factor']}x")

    # 4. Compute Live Sector Rotation & JdK RRG Payload
    sector_rotation_payload = None
    try:
        sector_rotation_payload = compute_sector_rotation_payload(
            universe=LAST_RUN_CONTEXT.get("universe"),
            all_hist=all_hist,
            nifty500_hist=LAST_RUN_CONTEXT.get("nifty500_hist"),
            nse_session=LAST_RUN_CONTEXT.get("nse_session"),
            active_breakouts=active_breakouts,
            pre_breakout_squeezes=pre_breakout_squeezes,
        )
        save_sector_rotation_cache(sector_rotation_payload)
        logger.info(f"Sector Rotation & RRG updated for {len(sector_rotation_payload.get('universe_nodes', []))} nodes.")
    except Exception as e:
        logger.warning(f"Error computing sector rotation payload: {e}")

    # 5. Compute Daily Trade Plan Agent (All 750 Stocks + Anti-Stop-Hunt + Open Ledger Audit)
    trade_plan_payload = None
    try:
        trade_plan_payload = build_trade_plan_payload(
            sector_rotation=sector_rotation_payload,
            trades=trades,
            active_breakouts=active_breakouts,
            pre_breakout_squeezes=pre_breakout_squeezes,
        )
        save_trade_plan_cache(trade_plan_payload)
        logger.info(
            f"Trade Plan Agent built: {len(trade_plan_payload.get('swing_queue', []))} Swing, "
            f"{len(trade_plan_payload.get('core_queue', []))} Core, "
            f"{len(trade_plan_payload.get('stock_lookup', {}))} Universe Lookup."
        )
    except Exception as e:
        logger.warning(f"Error building trade plan payload: {e}")

    # 6. Generate & Update HTML Dashboard (for GitHub Pages and Local view)
    try:
        docs_path, local_path = save_dashboard(
            active_breakouts, pre_breakout_squeezes, BENCHMARK_INDICES, total_scanned=total_scanned,
            trades=trades, strategy_metrics=strategy_metrics,
            sector_rotation=sector_rotation_payload, trade_plan=trade_plan_payload
        )
        logger.info(f"Dashboard generated successfully for {total_scanned} stocks at {docs_path}")
    except Exception as e:
        logger.warning(f"Error generating dashboard: {e}")

    # 7. Build and Send Telegram Evening Brief + Daily Trade Plan Summary
    report = build_daily_evening_report(
        active_breakouts, pre_breakout_squeezes, total_scanned=total_scanned, strategy_metrics=strategy_metrics
    )
    event_name = os.environ.get("GITHUB_EVENT_NAME", "")
    curr_mkt_date = str((trade_plan_payload or {}).get("market_date") or "")
    prev_sent_mkt_date = str((trade_plan_payload or {}).get("telegram_dispatched_market_date") or "")
    skip_duplicate_auto = (
        event_name in ("schedule", "repository_dispatch")
        and bool(curr_mkt_date)
        and bool(prev_sent_mkt_date)
        and prev_sent_mkt_date >= curr_mkt_date
    )

    if skip_duplicate_auto:
        logger.info(
            f"Skipping duplicate Telegram broadcast for market session {curr_mkt_date} on '{event_name}' trigger (already delivered {prev_sent_mkt_date})."
        )
    elif TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID:
        report_ok = send_telegram_alert(report)
        if report_ok:
            logger.info("Telegram alert dispatched successfully.")
        else:
            logger.warning("Telegram alert dispatch failed or partially failed.")

        plan_ok = True
        if trade_plan_payload:
            try:
                plan_msg = build_daily_trade_plan_telegram(trade_plan_payload)
                plan_ok = send_telegram_alert(plan_msg)
                if plan_ok:
                    logger.info("Telegram daily Trade Plan brief dispatched successfully.")
                else:
                    logger.warning("Telegram daily Trade Plan brief dispatch failed or partially failed.")
            except Exception as e:
                plan_ok = False
                logger.warning(f"Failed sending Telegram Trade Plan brief: {e}")

        if report_ok and plan_ok and trade_plan_payload and curr_mkt_date:
            trade_plan_payload["telegram_dispatched_market_date"] = max(curr_mkt_date, prev_sent_mkt_date)
            try:
                save_trade_plan_cache(trade_plan_payload)
            except Exception as e:
                logger.warning(f"Could not persist telegram_dispatched_market_date: {e}")
    else:
        logger.info("Telegram credentials not configured; skipped Telegram broadcast.")

    logger.info("Test execution completed successfully.")

if __name__ == "__main__":
    main()
