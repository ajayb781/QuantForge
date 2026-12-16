import pandas as pd

from src.engine.events import MarketEvent
from src.stratergy.ml_stratergy import MLStrategy


class TestQueue:

    def push(self, event):
        print(event.timestamp, event.symbol, event.side.value)


dates = pd.date_range(
    "2025-03-03",
    periods=6,
    freq="B",
    tz="Asia/Kolkata"
)

predictions = pd.DataFrame({
    "Date": dates,
    "Symbol": ["SBIN.NS"] * 6,
    "probability_outperformance": [
        0.48,
        0.52,
        0.53,
        0.49,
        0.50,
        0.51
    ]
})

queue = TestQueue()

strategy = MLStrategy(queue, predictions)

for date in dates:

    event = MarketEvent(
        symbol="SBIN.NS",
        timestamp=date,
        open=100,
        high=110,
        low=95,
        close=105,
        volume=500000
    )

    strategy.on_market_event(event)