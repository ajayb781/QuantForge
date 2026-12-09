from src.engine.events import EventType


class TradingEngine:

    def __init__(self, replay, event_queue, strategy):
        self.replay = replay
        self.event_queue = event_queue
        self.strategy = strategy

        self.processed_events = 0
        self.market_count = 0
        self.signal_count = 0

    def run(self):

        while self.replay.has_next():

            self.replay.next_candle()

            while not self.event_queue.is_empty():

                event = self.event_queue.pop()

                self.process_event(event)

                self.processed_events += 1

        print("\nSimulation completed!")
        print(f"Market events: {self.market_count}")
        print(f"Signal events: {self.signal_count}")
        print(f"Total events: {self.processed_events}")

    def process_event(self, event):

        if event.type == EventType.MARKET:
            self.handle_market(event)

        elif event.type == EventType.SIGNAL:
            self.handle_signal(event)

    def handle_market(self, event):

        self.market_count += 1

        self.strategy.on_market_event(event)

    def handle_signal(self, event):

        self.signal_count += 1

        print(
            event.timestamp,
            event.symbol,
            event.side.value
        )