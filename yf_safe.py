"""Thread-safe SQLite cache guard and retry wrapper for yfinance downloads."""

import logging
import os
import shutil
import tempfile
import threading
import time
from typing import Dict, Iterable, List, Optional

import pandas as pd
import yfinance as yf

logger = logging.getLogger(__name__)

_CACHE_LOCK = threading.RLock()
_INIT_LOCK = threading.Lock()
_INITIALIZED = False
_CACHE_DIR: Optional[str] = None


def _patch_cache_class(cache_cls: object) -> None:
    """Serializes cache initialise/lookup/store calls and degrades lock errors cleanly."""
    if cache_cls is None or getattr(cache_cls, "_ag_safe_patched", False):
        return

    orig_init = getattr(cache_cls, "initialise", None)
    orig_lookup = getattr(cache_cls, "lookup", None)
    orig_store = getattr(cache_cls, "store", None)

    if callable(orig_init):
        def _safe_init(self, *args, **kwargs):
            with _CACHE_LOCK:
                try:
                    return orig_init(self, *args, **kwargs)
                except Exception as exc:
                    logger.debug("yfinance cache initialise bypassed (%s): %s", type(self).__name__, exc)
                    self.dummy = True
                    self.initialised = 0
                    return None
        cache_cls.initialise = _safe_init  # type: ignore[attr-defined]

    if callable(orig_lookup):
        def _safe_lookup(self, *args, **kwargs):
            with _CACHE_LOCK:
                try:
                    return orig_lookup(self, *args, **kwargs)
                except Exception as exc:
                    logger.debug("yfinance cache lookup miss (%s): %s", type(self).__name__, exc)
                    return None
        cache_cls.lookup = _safe_lookup  # type: ignore[attr-defined]

    if callable(orig_store):
        def _safe_store(self, *args, **kwargs):
            with _CACHE_LOCK:
                try:
                    return orig_store(self, *args, **kwargs)
                except Exception as exc:
                    logger.debug("yfinance cache store skipped (%s): %s", type(self).__name__, exc)
                    return None
        cache_cls.store = _safe_store  # type: ignore[attr-defined]

    cache_cls._ag_safe_patched = True  # type: ignore[attr-defined]


def init_yfinance_safe() -> None:
    """
    Isolates yfinance SQLite cache per process and synchronizes multi-threaded access.
    Eliminates OperationalError('database is locked') inside parallel yf.download calls.
    """
    global _INITIALIZED, _CACHE_DIR
    if _INITIALIZED:
        return
    with _INIT_LOCK:
        if _INITIALIZED:
            return
        try:
            cache_dir = tempfile.mkdtemp(prefix="ag_yf_cache_")
            _CACHE_DIR = cache_dir
            if hasattr(yf, "set_tz_cache_location"):
                yf.set_tz_cache_location(cache_dir)
        except Exception as exc:
            logger.debug("Could not relocate yfinance cache dir: %s", exc)

        try:
            import yfinance.cache as yc

            for cls_name in ("_TzCache", "_CookieCache", "_ISINCache"):
                _patch_cache_class(getattr(yc, cls_name, None))

            # Pre-initialize SQLite schemas sequentially before spawning download worker threads
            with _CACHE_LOCK:
                for fn_name in ("get_tz_cache", "get_cookie_cache", "get_isin_cache"):
                    getter = getattr(yc, fn_name, None)
                    if callable(getter):
                        inst = getter()
                        if inst is not None and hasattr(inst, "initialise"):
                            inst.initialise()
        except Exception as exc:
            logger.debug("yfinance cache thread-safety hook warning: %s", exc)

        _INITIALIZED = True


def cleanup_yfinance_temp_cache() -> None:
    """Removes the temporary process-scoped yfinance cache directory if present."""
    if _CACHE_DIR and os.path.isdir(_CACHE_DIR):
        shutil.rmtree(_CACHE_DIR, ignore_errors=True)


def extract_yf_frame(downloaded: object, symbol: str, min_rows: int = 1) -> Optional[pd.DataFrame]:
    """Extracts a non-empty OHLCV DataFrame for `symbol` from `yf.download` output."""
    if downloaded is None or getattr(downloaded, "empty", True):
        return None
    try:
        cols = getattr(downloaded, "columns", None)
        if isinstance(cols, pd.MultiIndex):
            if symbol not in cols.levels[0]:
                return None
            df = downloaded[symbol]
        else:
            df = downloaded
        if "Close" not in df.columns:
            return None
        clean = df.dropna(subset=["Close"])
        return clean if len(clean) >= min_rows else None
    except Exception:
        return None


def safe_yf_download(
    tickers: Iterable[str],
    *,
    period: str = "6mo",
    interval: str = "1d",
    threads: bool = True,
    chunk_size: int = 80,
    min_rows: int = 1,
    retries: int = 3,
    retry_sleep: float = 2.0,
    timeout: int = 15,
) -> Dict[str, pd.DataFrame]:
    """
    Thread-safe batch downloader with sequential retry fallback for missing tickers.
    Small batches (<= 10 tickers) run with `threads=False` to avoid SQLite/session races.
    """
    init_yfinance_safe()
    unique: List[str] = sorted({str(t).strip() for t in tickers if t and str(t).strip()})
    if not unique:
        return {}

    out: Dict[str, pd.DataFrame] = {}

    for attempt in range(max(1, retries)):
        remaining = [s for s in unique if s not in out]
        if not remaining:
            break

        # First attempt may parallelize large batches; small batches or retries force sequential mode
        use_threads = bool(threads and attempt == 0 and len(remaining) > 10)
        batch_size = max(1, chunk_size if attempt == 0 else min(25, chunk_size))

        for i in range(0, len(remaining), batch_size):
            chunk = remaining[i : i + batch_size]
            try:
                dl = yf.download(
                    chunk,
                    period=period,
                    interval=interval,
                    group_by="ticker",
                    threads=use_threads,
                    progress=False,
                    timeout=timeout,
                )
                for sym in chunk:
                    df = extract_yf_frame(dl, sym, min_rows=min_rows)
                    if df is not None:
                        out[sym] = df
            except Exception as exc:
                logger.warning(
                    "yfinance batch error (attempt %d/%d, threads=%s, %s/%s): %s",
                    attempt + 1, retries, use_threads, period, interval, exc,
                )

        # Single-ticker history fallback when only a few critical symbols remain
        still_missing = [s for s in unique if s not in out]
        if still_missing and (attempt >= retries - 2 or len(still_missing) <= 5):
            for sym in still_missing:
                try:
                    hist = yf.Ticker(sym).history(period=period, interval=interval)
                    if hist is not None and not hist.empty and "Close" in hist.columns:
                        clean = hist.dropna(subset=["Close"])
                        if len(clean) >= min_rows:
                            out[sym] = clean
                except Exception:
                    pass

        if len(out) < len(unique) and attempt + 1 < retries:
            time.sleep(retry_sleep * (attempt + 1))

    return out
