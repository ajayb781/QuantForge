from src.ingestion.fetcher import fetch_stock_data
from src.ingestion.validator import validate_stock_data

from src.cache.cache_manager import CacheManager

cache = CacheManager()

from src.connectors.repositery import (
    register_company,
    save_market_data,
    get_market_data
)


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

    data = fetch_stock_data(
        symbol,
        period=period,
        interval="1d"
    )

    validate_stock_data(data)

    register_company(symbol, company_name)

    save_market_data(data, interval="1d")
    
    cache_key = f"market_data:{symbol}:1d"

    cache.delete(cache_key)

    print(f"CACHE INVALIDATED: {symbol}")

    

    stored_data = get_market_data(symbol, "1d")

    return {
        "symbol": symbol,
        "source": "yahoo_finance",
        "downloaded_candles": len(data),
        "total_candles": len(stored_data)
    }