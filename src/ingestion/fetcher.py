import yfinance as yf
import pandas as pd

def fetch_stock_data(
        symbol:str,
        period: str="1y",
        interval: str="1d"
) -> pd.DataFrame:

    data = yf.download(
        symbol,
        period = period,
        interval = interval,
        auto_adjust= True,
        progress= False
    )

    if data.empty:
        raise ValueError(f"No data Found for {symbol}")

    if isinstance(data.columns,pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    data.columns.name = None
    data = data.reset_index()
    data = data.rename(columns={"Datetime": "Date"})
    data["Symbol"] = symbol

    required = ["Open", "High", "Low", "Close", "Volume"]

    before = len(data)

    data = data.dropna(subset=required)

    after = len(data)

    print(f"Removed {before - after} incomplete candles")
    data["Change_pct"] = (data["Close"].pct_change() * 100).round(2)


    return data[
        ["Date", "Symbol", "Open", "High",
         "Low", "Close", "Volume", "Change_pct"]
    ]