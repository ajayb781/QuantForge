from src.stratergy.base import BaseStrategy
from src.stratergy.indicators import EMA
from src.engine.events import SignalEvent, OrderSide


class EMACrossoverStrategy(BaseStrategy):

    def __init__(self, event_queue,
                 fast_period=20, slow_period=50):

        super().__init__(event_queue)

        if not 0 < fast_period < slow_period:
            raise ValueError("Invalid EMA periods")

        self.fast_ema = EMA(fast_period)
        self.slow_ema = EMA(slow_period)

        self.previous_fast = None
        self.previous_slow = None

        self.count = 0
        self.warmup = slow_period

    def on_market_event(self, event):

        fast = self.fast_ema.update(event.close)
        slow = self.slow_ema.update(event.close)

        self.count += 1

        if self.count >= self.warmup:

            if self.previous_fast is not None:

                if self.previous_fast <= self.previous_slow and fast > slow:

                    self.event_queue.push(
                        SignalEvent(
                            symbol=event.symbol,
                            timestamp=event.timestamp,
                            side=OrderSide.BUY
                        )
                    )

                elif self.previous_fast >= self.previous_slow and fast < slow:

                    self.event_queue.push(
                        SignalEvent(
                            symbol=event.symbol,
                            timestamp=event.timestamp,
                            side=OrderSide.SELL
                        )
                    )

        self.previous_fast = fast
        self.previous_slow = slow