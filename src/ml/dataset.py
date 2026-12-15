import numpy as np
import pandas as pd
from src.connectors.repositery import get_market_data
from src.ml.features import (
    generate_features,
    FEATURE_COLUMNS,
    generate_market_features,
    add_market_context
)


def generate_dataset(
    data: pd.DataFrame,
    horizon=5,
    market_features=None
):

    if horizon <= 0:
        raise ValueError("Horizon must be positive")

    df = generate_features(data)

    if market_features is None:

        market_data = get_market_data("^NSEI", "1d")

        if market_data.empty:
            raise ValueError("Nifty market data unavailable")

        market_features = generate_market_features(
            market_data
        )

    df = add_market_context(df, market_features)

    df["future_close"] = df["Close"].shift(-horizon)

    df["future_return"] = (
        df["future_close"] / df["Close"] - 1
    )

    df["target_date"] = df["Date"].shift(-horizon)

    df["target"] = np.where(
        df["future_return"].notna(),
        (df["future_return"] > 0).astype(int),
        np.nan
    )

    df["future_nifty_close"] = (
    df["nifty_close"].shift(-horizon)
    )

    df["future_nifty_return"] = (
    df["future_nifty_close"]
    / df["nifty_close"] - 1
    )

    df["excess_return"] = (
    df["future_return"]
    - df["future_nifty_return"]
    )

    df["target"] = np.where(
        df["excess_return"].notna(),
    (df["excess_return"] > 0).astype(int),
    np.nan
    )

    df = df.dropna(
        subset=FEATURE_COLUMNS + ["target", "target_date"]
    ).reset_index(drop=True)

    df["target"] = df["target"].astype(int)

    return df

def split_dataset(dataset: pd.DataFrame):

    dataset = dataset.sort_values("Date").reset_index(drop=True)

    total_samples = len(dataset)

    train_end = int(total_samples * 0.6)
    validation_end = int(total_samples * 0.8)

    train = dataset.iloc[:train_end].copy()

    validation = dataset.iloc[
        train_end:validation_end
    ].copy()

    test = dataset.iloc[validation_end:].copy()

    # Remove overlapping future outcomes
    train = train[
        train["target_date"] < validation["Date"].min()
    ].copy()

    validation = validation[
        validation["target_date"] < test["Date"].min()
    ].copy()

    if train.empty or validation.empty or test.empty:
        raise ValueError("Insufficient data for chronological split")

    return train, validation, test

def generate_multi_stock_dataset(symbols, horizon=5):

    datasets = []
    market_data = get_market_data("^NSEI", "1d")

    if market_data.empty:
        raise ValueError("Nifty market data unavailable")

    market_features = generate_market_features(
        market_data
    )
    for symbol in symbols:

        data = get_market_data(symbol, "1d")

        if data.empty:
            print(f"Skipping {symbol}: No market data")
            continue

        stock_dataset = generate_dataset(
        data,
        horizon=horizon,
        market_features=market_features
)

        if stock_dataset.empty:
            print(f"Skipping {symbol}: Insufficient data")
            continue

        datasets.append(stock_dataset)

        print(f"{symbol}: {len(stock_dataset)} samples")

    if not datasets:
        raise ValueError("No usable stock datasets")

    combined = pd.concat(
        datasets, ignore_index=True
    )

    combined = combined.sort_values(
        ["Date", "Symbol"]
    ).reset_index(drop=True)

    return combined

def split_multi_stock_dataset(dataset):

    dates = dataset["Date"].drop_duplicates().sort_values()

    dates = dates.reset_index(drop=True)

    train_end = dates.iloc[int(len(dates) * 0.6)]

    validation_end = dates.iloc[int(len(dates) * 0.8)]

    train = dataset[
        (dataset["Date"] < train_end) &
        (dataset["target_date"] < train_end)
    ].copy()

    validation = dataset[
        (dataset["Date"] >= train_end) &
        (dataset["Date"] < validation_end) &
        (dataset["target_date"] < validation_end)
    ].copy()

    test = dataset[
        dataset["Date"] >= validation_end
    ].copy()

    if train.empty or validation.empty or test.empty:
        raise ValueError("Insufficient data for splitting")

    return train, validation, test