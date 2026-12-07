import pandas as pd
from pathlib import Path

def save_stock_data(data: pd.DataFrame,symbol:str)->Path:

    directory = Path("data/processed")

    directory.mkdir(parents=True, exist_ok=True)

    filepath = directory / f"{symbol}.csv"

    data.to_csv(filepath, index=False)

    return filepath