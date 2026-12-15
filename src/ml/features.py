import numpy as np
import pandas as pd


FEATURE_COLUMNS = [
    "return_1d",
    "return_5d",
    "return_20d",
    "rsi_14",
    "price_ema20_ratio",
    "price_ema50_ratio",
    "ema_ratio",
    "relative_volume",
    "volatility_20d",
    "intraday_range"
]
FEATURE_COLUMNS += [
    "macd_ratio",
    "macd_signal_ratio",
    "macd_histogram_ratio",
    "bollinger_position",
    "bollinger_width",
    "atr_ratio",
    "adx_14",
    "distance_52w_high",
    "volume_momentum",
    "overnight_gap"
]

FEATURE_COLUMNS += [
    "nifty_return_1d",
    "nifty_return_5d",
    "nifty_return_20d",
    "nifty_ema_ratio",
    "nifty_volatility",
    "relative_return_5d",
    "relative_return_20d"
]

def generate_features(data: pd.DataFrame):

    df = data.copy()

    df = df.sort_values("Date").reset_index(drop=True)

    close = df["Close"]
    volume = df["Volume"]

    # Historical returns
    df["return_1d"] = close.pct_change(1)
    df["return_5d"] = close.pct_change(5)
    df["return_20d"] = close.pct_change(20)

    # Exponential moving averages
    ema20 = close.ewm(
        span=20, adjust=False, min_periods=20
    ).mean()

    ema50 = close.ewm(
        span=50, adjust=False, min_periods=50
    ).mean()

    df["price_ema20_ratio"] = close / ema20 - 1
    df["price_ema50_ratio"] = close / ema50 - 1
    df["ema_ratio"] = ema20 / ema50 - 1

    # RSI
    delta = close.diff()

    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    avg_gain = gains.ewm(
        alpha=1/14, adjust=False, min_periods=14
    ).mean()

    avg_loss = losses.ewm(
        alpha=1/14, adjust=False, min_periods=14
    ).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    rsi = 100 - (100 / (1 + rs))

    rsi = rsi.mask(
        (avg_loss == 0) & (avg_gain > 0), 100
    )

    rsi = rsi.mask(
        (avg_loss == 0) & (avg_gain == 0), 50
    )

    df["rsi_14"] = rsi

    # Relative volume
    average_volume = volume.rolling(20).mean()

    df["relative_volume"] = (
        volume / average_volume.replace(0, np.nan)
    )

    # Historical volatility
    df["volatility_20d"] = (
        df["return_1d"].rolling(20).std()
    )

    # Intraday price range
    df["intraday_range"] = (
        (df["High"] - df["Low"]) / close
    )

        # MACD
    ema12 = close.ewm(
        span=12, adjust=False, min_periods=12
    ).mean()

    ema26 = close.ewm(
        span=26, adjust=False, min_periods=26
    ).mean()

    macd = ema12 - ema26

    macd_signal = macd.ewm(
        span=9, adjust=False, min_periods=9
    ).mean()

    df["macd_ratio"] = macd / close

    df["macd_signal_ratio"] = macd_signal / close

    df["macd_histogram_ratio"] = (
        macd - macd_signal
    ) / close

    # Bollinger Bands
    middle = close.rolling(20).mean()
    std = close.rolling(20).std(ddof=0)

    upper = middle + 2 * std
    lower = middle - 2 * std

    df["bollinger_position"] = (
        (close - lower) /
        (upper - lower).replace(0, np.nan)
    )

    df["bollinger_width"] = (
        (upper - lower) / middle
    )

    # Average True Range
    previous_close = close.shift(1)

    true_range = pd.concat([
        df["High"] - df["Low"],
        (df["High"] - previous_close).abs(),
        (df["Low"] - previous_close).abs()
    ], axis=1).max(axis=1)

    atr = true_range.ewm(
        alpha=1/14,
        adjust=False,
        min_periods=14
    ).mean()

    df["atr_ratio"] = atr / close

    # Average Directional Index
    up_move = df["High"].diff()
    down_move = -df["Low"].diff()

    plus_dm = up_move.where(
        (up_move > down_move) & (up_move > 0),
        0.0
    )

    minus_dm = down_move.where(
        (down_move > up_move) & (down_move > 0),
        0.0
    )

    plus_di = 100 * plus_dm.ewm(
        alpha=1/14,
        adjust=False,
        min_periods=14
    ).mean() / atr.replace(0, np.nan)

    minus_di = 100 * minus_dm.ewm(
        alpha=1/14,
        adjust=False,
        min_periods=14
    ).mean() / atr.replace(0, np.nan)

    dx = 100 * (
        (plus_di - minus_di).abs() /
        (plus_di + minus_di).replace(0, np.nan)
    )

    df["adx_14"] = dx.ewm(
        alpha=1/14,
        adjust=False,
        min_periods=14
    ).mean()

    # Distance from 52-week high
    high_52w = df["High"].rolling(252).max()

    df["distance_52w_high"] = (
        close / high_52w - 1
    )

    # Volume momentum
    df["volume_momentum"] = (
        volume.rolling(5).mean() /
        volume.rolling(20).mean().replace(0, np.nan)
        - 1
    )

    # Overnight gap
    df["overnight_gap"] = (
        df["Open"] / previous_close - 1
    )

    df = df.replace([np.inf, -np.inf], np.nan)

    return df

def generate_market_features(market_data):

    df = market_data.copy()

    df = df.sort_values("Date").reset_index(drop=True)

    close = df["Close"]

    df["nifty_return_1d"] = close.pct_change(1)
    df["nifty_return_5d"] = close.pct_change(5)
    df["nifty_return_20d"] = close.pct_change(20)

    ema20 = close.ewm(
        span=20, adjust=False, min_periods=20
    ).mean()

    ema50 = close.ewm(
        span=50, adjust=False, min_periods=50
    ).mean()

    df["nifty_ema_ratio"] = ema20 / ema50 - 1

    df["nifty_volatility"] = (
        df["nifty_return_1d"].rolling(20).std()
    )
    df["nifty_close"] = df["Close"]
    return df[[
    "Date",
    "nifty_close",
    "nifty_return_1d",
    "nifty_return_5d",
    "nifty_return_20d",
    "nifty_ema_ratio",
    "nifty_volatility"
    ]]

def add_market_context(stock_features, market_features):

    df = stock_features.merge(
        market_features,
        on="Date",
        how="left",
        validate="one_to_one"
    )

    df["relative_return_5d"] = (
        df["return_5d"] - df["nifty_return_5d"]
    )

    df["relative_return_20d"] = (
        df["return_20d"] - df["nifty_return_20d"]
    )

    return df

