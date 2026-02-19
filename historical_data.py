"""
Historical candle data fetcher for Fyers broker API.
Fetches 1-minute completed candles for option symbols.
"""

import time
from typing import Optional


def fetch_last_completed_candle(
    symbol: str,
    access_token: str,
    client_id: str,
) -> Optional[list]:
    """
    Fetch the last completed 1-minute candle for a symbol.

    To get completed candles only, range_to is set to current time - 1 minute
    (per broker docs: avoid partial candle for current minute).
    Fetches last 2 candles to ensure we get at least 1 completed, then returns the most recent.

    Args:
        symbol: Fyers symbol e.g. NSE:NIFTY26FEB25450CE
        access_token: Fyers access token
        client_id: Fyers client ID

    Returns:
        Last completed candle [timestamp, open, high, low, close, volume] or None on error.
    """
    try:
        from fyers_apiv3 import fyersModel
    except ImportError:
        return None

    # Current time in epoch; subtract 60 sec so range_to is before current minute
    # Fetch last 2 candles to ensure we get at least 1 completed
    now_epoch = int(time.time())
    range_to = now_epoch - 60
    range_from = range_to - (2 * 60)  # Last 2 candles only

    data = {
        "symbol": symbol,
        "resolution": "1",       # 1 minute
        "date_format": 0,         # epoch
        "range_from": str(range_from),
        "range_to": str(range_to),
        "cont_flag": 1,           # continuous / future options
    }

    try:
        fyers = fyersModel.FyersModel(
            client_id=client_id,
            is_async=False,
            token=access_token,
            log_path="",
        )
        response = fyers.history(data=data)
    except Exception:
        return []

    if not response or response.get("s") != "ok":
        return None

    candles = response.get("candles", [])
    if not isinstance(candles, list) or not candles:
        return None

    # Return the last (most recent) completed candle
    return candles[-1]
