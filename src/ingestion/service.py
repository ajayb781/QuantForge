from datetime import time

import pandas as pd

from src.ingestion.fetcher import fetch_stock_data
from src.ingestion.validator import validate_stock_data

from src.cache.cache_manager import CacheManager

from src.connectors.repositery import (
    register_company,
    save_market_data,
    get_market_data
)


cache = CacheManager()

REFRESH_COOLDOWN = 1800


def session_date(timestamp):

    date = pd.Timestamp(timestamp)

    if date.tzinfo is None:
        date = date.tz_localize("Asia/Kolkata")
    else:
        date = date.tz_convert("Asia/Kolkata")

    return date.date()


def expected_market_date():

    now = pd.Timestamp.now(
        tz="Asia/Kolkata"
    )

    expected = now.normalize()

    # Allow time for the daily candle to become available
    if now.time() < time(16, 30):

        expected -= pd.Timedelta(days=1)

    # Skip Saturdays and Sundays
    while expected.weekday() >= 5:

        expected -= pd.Timedelta(days=1)

    return expected.date()


def invalidate_market_cache(symbol):

    cache_key = f"market_data:{symbol}:1d"

    cache.delete(cache_key)

    print(f"CACHE INVALIDATED: {symbol}")


def download_and_store(symbol, period):

    data = fetch_stock_data(
        symbol,
        period=period,
        interval="1d"
    )

    if data.empty:

        raise ValueError(
            f"No market data downloaded for {symbol}"
        )

    validate_stock_data(data)

    save_market_data(data, interval="1d")

    invalidate_market_cache(symbol)

    return len(data)


def sync_stock_data(
    symbol,
    company_name,
    force_refresh=False,
    period="2y"
):

    existing_data = get_market_data(symbol, "1d")

    if not existing_data.empty and not force_refresh:

        return {
            "symbol": symbol,
            "source": "database",
            "total_candles": len(existing_data)
        }

    register_company(symbol, company_name)

    downloaded_candles = download_and_store(
        symbol,
        period
    )

    stored_data = get_market_data(symbol, "1d")

    return {
        "symbol": symbol,
        "source": "yahoo_finance",
        "downloaded_candles": downloaded_candles,
        "total_candles": len(stored_data)
    }


def ensure_current_market_data(symbol):

    existing_data = get_market_data(symbol, "1d")

    # Missing stocks are handled by the sync endpoint
    if existing_data.empty:

        return existing_data

    latest_date = session_date(
        existing_data["Date"].max()
    )

    expected_date = expected_market_date()

    if latest_date >= expected_date:

        return existing_data

    refresh_key = (
        f"auto_refresh:{symbol}:{expected_date}"
    )

    # Prevent frequent refresh attempts on holidays
    # or when the data provider is unavailable
    if cache.get(refresh_key) is not None:

        return existing_data

    cache.set(
        refresh_key,
        {"attempted": True},
        ttl=REFRESH_COOLDOWN
    )

    print(f"OUTDATED MARKET DATA: {symbol}")
    print(f"Latest candle: {latest_date}")
    print(f"Expected candle: {expected_date}")

    # Preserve the longer historical window
    period = (
        "10y"
        if len(existing_data) > 500
        else "2y"
    )

    try:

        download_and_store(symbol, period)

        return get_market_data(symbol, "1d")

    except Exception as error:

        print(f"AUTO REFRESH FAILED: {symbol}")
        print(error)

        # Continue serving existing historical data
        return existing_data


def ensure_nifty_for_date(target_timestamp):

    symbol = "^NSEI"

    target_date = session_date(
        target_timestamp
    )

    market_data = get_market_data(symbol, "1d")

    if not market_data.empty:

        available_dates = {
            session_date(date)
            for date in market_data["Date"]
        }

        if target_date in available_dates:

            return market_data

    refresh_key = (
        f"benchmark_refresh:{symbol}:{target_date}"
    )

    if cache.get(refresh_key) is not None:

        return market_data

    cache.set(
        refresh_key,
        {"attempted": True},
        ttl=REFRESH_COOLDOWN
    )

    print("SYNCHRONIZING NIFTY MARKET CONTEXT")

    try:

        sync_stock_data(
            symbol=symbol,
            company_name="Nifty 50 Index",
            force_refresh=True,
            period="10y"
        )

        return get_market_data(symbol, "1d")

    except Exception as error:

        print("NIFTY SYNCHRONIZATION FAILED")
        print(error)

        return market_data