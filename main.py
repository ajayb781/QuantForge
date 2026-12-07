from src.ingestion.fetcher import fetch_stock_data
from src.ingestion.validator import validate_stock_data
from src.ingestion.storage import save_stock_data

symbol = "CUPID.NS"

data = fetch_stock_data(symbol, period="1y")

if validate_stock_data(data):
    print("Data validation successful!")

    filepath = save_stock_data(data, symbol)

    print(f"Data saved to {filepath}")

print(data.head())