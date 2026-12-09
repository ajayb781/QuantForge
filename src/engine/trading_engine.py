from src.engine.events import EventType


class TradingEngine:

    def __init__(
        self,
        replay,
        event_queue,
        strategy,
        portfolio,
        risk_manager
    ):

        self.replay = replay
        self.event_queue = event_queue
        self.strategy = strategy
        self.portfolio = portfolio
        self.risk_manager = risk_manager

        self.processed_events = 0
        self.market_count = 0
        self.signal_count = 0
        self.order_count = 0
        self.rejected_count = 0

    def run(self):

        while self.replay.has_next():

            self.replay.next_candle()

            while not self.event_queue.is_empty():

                event = self.event_queue.pop()

                self.process_event(event)
                self.processed_events += 1

        print("\nSimulation completed!")
        print("Market events:", self.market_count)
        print("Signal events:", self.signal_count)
        print("Order events:", self.order_count)
        print("Rejected signals:", self.rejected_count)
        print("Total events:", self.processed_events)

    def process_event(self, event):

        if event.type == EventType.MARKET:
            self.handle_market(event)

        elif event.type == EventType.SIGNAL:
            self.handle_signal(event)

        elif event.type == EventType.ORDER:
            self.handle_order(event)

    def handle_market(self, event):

        self.market_count += 1

        self.portfolio.update_market_price(event)

        self.strategy.on_market_event(event)

    def handle_signal(self, event):

        self.signal_count += 1

        order = self.risk_manager.evaluate_signal(event)

        if order is not None:
            self.event_queue.push(order)

        else:
            self.rejected_count += 1

            print(
                event.timestamp,
                event.side.value,
                "REJECTED"
            )

    def handle_order(self, event):

        self.order_count += 1

        print(
            event.timestamp,
            event.symbol,
            event.side.value,
            "Quantity:", event.quantity,
            "| APPROVED"
        )