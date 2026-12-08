from src.ingestion.fetcher import fetch_stock_data
from src.ingestion.validator import validate_stock_data

from src.connectors.repositery import (
    register_company,
    save_market_data
)

symbol = "SBIN.NS"
interval = "1d"

data = fetch_stock_data(
    symbol,
    period="1y",
    interval=interval
)
print(data.isnull().sum())

required = ["Open", "High", "Low", "Close", "Volume"]

print(data[data[required].isnull().any(axis=1)])

if validate_stock_data(data):

    register_company(symbol, "State Bank of India")

    count = save_market_data(data, interval)

    print(f"{count} candles processed successfully!")