import pandas as pd

from src.stratergy.base import BaseStrategy
from src.engine.events import SignalEvent, OrderSide


class MLStrategy(BaseStrategy):

    def __init__(self, event_queue, predictions,
                 threshold=0.5):

        super().__init__(event_queue)

        if not 0 < threshold < 1:
            raise ValueError("Invalid probability threshold")

        self.threshold = threshold

        self.predictions = {}
        self.bullish_state = {}

        for row in predictions.itertuples(index=False):

            key = (
                row.Symbol,
                self.normalize_timestamp(row.Date)
            )

            self.predictions[key] = float(
                row.probability_outperformance
            )


    @staticmethod
    def normalize_timestamp(timestamp):

        timestamp = pd.Timestamp(timestamp)

        if timestamp.tzinfo is None:
            timestamp = timestamp.tz_localize(
                "Asia/Kolkata"
            )

        return timestamp.tz_convert("UTC")


    def on_market_event(self, event):

        key = (
            event.symbol,
            self.normalize_timestamp(event.timestamp)
        )

        probability = self.predictions.get(key)

        if probability is None:
            return

        was_bullish = self.bullish_state.get(
            event.symbol, False
        )

        if probability > self.threshold:

            if not was_bullish:

                self.event_queue.push(
                    SignalEvent(
                        symbol=event.symbol,
                        timestamp=event.timestamp,
                        side=OrderSide.BUY
                    )
                )

            self.bullish_state[event.symbol] = True

        elif probability < self.threshold:

            if was_bullish:

                self.event_queue.push(
                    SignalEvent(
                        symbol=event.symbol,
                        timestamp=event.timestamp,
                        side=OrderSide.SELL
                    )
                )

            self.bullish_state[event.symbol] = False