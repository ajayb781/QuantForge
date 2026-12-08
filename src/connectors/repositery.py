from src.connectors.get_connection import get_connections


def register_company(symbol: str, company_name: str):

    with get_connections() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                INSERT INTO companies (symbol, company_name)
                VALUES (%s, %s)
                ON CONFLICT (symbol)
                DO UPDATE SET
                    company_name = EXCLUDED.company_name
                """,
                (symbol, company_name)
            )


def save_market_data(data, interval="1d"):

    records = []

    for row in data.itertuples(index=False):

        timestamp = row.Date

        if timestamp.tzinfo is None:
            timestamp = timestamp.tz_localize("Asia/Kolkata")

        records.append((
            row.Symbol,
            timestamp.to_pydatetime(),
            interval,
            float(row.Open),
            float(row.High),
            float(row.Low),
            float(row.Close),
            int(row.Volume)
        ))

    with get_connections() as conn:
        with conn.cursor() as cur:

            cur.executemany(
                """
                INSERT INTO market_data
                (symbol, timestamp, interval,
                 open, high, low, close, volume)

                VALUES (%s, %s, %s, %s,
                        %s, %s, %s, %s)

                ON CONFLICT (symbol, timestamp, interval)
                DO UPDATE SET
                    open = EXCLUDED.open,
                    high = EXCLUDED.high,
                    low = EXCLUDED.low,
                    close = EXCLUDED.close,
                    volume = EXCLUDED.volume
                """,
                records
            )

    return len(records)

import pandas as pd


def get_market_data(symbol: str, interval: str = "1d"):

    with get_connections() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT timestamp, symbol, open, high,
                       low, close, volume
                FROM market_data
                WHERE symbol = %s AND interval = %s
                ORDER BY timestamp ASC
                """,
                (symbol, interval)
            )

            records = cur.fetchall()

    data = pd.DataFrame(
        records,
        columns=[
            "Date", "Symbol", "Open",
            "High", "Low", "Close", "Volume"
        ]
    )

    prices = ["Open", "High", "Low", "Close"]

    data[prices] = data[prices].astype(float)

    data["Change_pct"] = data["Close"].pct_change() * 100

    return data