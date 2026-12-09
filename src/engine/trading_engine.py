from src.engine.events import EventType


class TradingEngine:

    def __init__(self, replay, event_queue):
        self.replay = replay
        self.event_queue = event_queue
        self.processed_events = 0

    def run(self):

        while self.replay.has_next():

            self.replay.next_candle()

            while not self.event_queue.is_empty():

                event = self.event_queue.pop()

                self.process_event(event)

                self.processed_events += 1

        print(f"Total events processed: {self.processed_events}")

    def process_event(self, event):

        if event.type == EventType.MARKET:
            self.handle_market(event)

    def handle_market(self, event):

        print(
            event.timestamp,
            event.symbol,
            round(event.close, 2)
        )