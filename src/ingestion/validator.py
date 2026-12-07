import pandas as pd


def validate_stock_data(data: pd.DataFrame) -> bool:

    if data.empty:
        raise ValueError("Dataset is empty")

    required = ["Date", "Symbol", "Open", "High",
            "Low", "Close", "Volume"]

    for column in required:
        if column not in data.columns:
            raise ValueError(f"Missing required column: {column}")

    if data[required].isnull().any().any():
        raise ValueError("Missing OHLCV values detected")

    if data.duplicated(subset=["Date", "Symbol"]).any():
        raise ValueError("Duplicate candles detected")

    if (data["Close"] > data["High"]).any():
        raise ValueError("Close is greater than High")

    if (data["Open"] > data["High"]).any():
        raise ValueError("Open is greater than High")

    if (data["Close"] < data["Low"]).any():
        raise ValueError("Close is lower than Low")

    if (data["Open"] < data["Low"]).any():
        raise ValueError("Open is lower than Low")

    if (data[["Open", "High", "Low", "Close"]] <= 0).any().any():
        raise ValueError("Invalid stock price detected")

    if (data["Volume"] < 0).any():
        raise ValueError("Negative volume detected")

    if not data["Date"].is_monotonic_increasing:
        raise ValueError("Data is not chronologically sorted")

    return True