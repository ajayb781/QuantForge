from src.engine.events import MarketEvent


class MarketReplay:

    def __init__(self, data, event_queue):
        self.data = data
        self.event_queue = event_queue
        self.current_index = 0

    def has_next(self):
        return self.current_index < len(self.data)

    def next_candle(self):

        if not self.has_next():
            return False

        row = self.data.iloc[self.current_index]

        event = MarketEvent(
            symbol=row["Symbol"],
            timestamp=row["Date"],
            open=float(row["Open"]),
            high=float(row["High"]),
            low=float(row["Low"]),
            close=float(row["Close"]),
            volume=int(row["Volume"])
        )

        self.event_queue.push(event)

        self.current_index += 1

        return True