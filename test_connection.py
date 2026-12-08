from src.connectors.repositery import get_market_data

data = get_market_data("SBIN.NS")

print(data.head())
print(data.shape)