from src.engine.events import EventType


class TradingEngine:

    def __init__(
        self,
        replay,
        event_queue,
        strategy,
        portfolio,
        risk_manager,
        execution
    ):

        self.replay = replay
        self.event_queue = event_queue
        self.strategy = strategy
        self.portfolio = portfolio
        self.risk_manager = risk_manager
        self.execution = execution

        self.processed_events = 0
        self.market_count = 0
        self.signal_count = 0
        self.order_count = 0
        self.fill_count = 0
        self.rejected_count = 0

        self.equity_history = []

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
        print("Fill events:", self.fill_count)
        print("Rejected signals:", self.rejected_count)
        print("Rejected orders:", len(
            self.execution.rejected_orders
        ))
        print("Pending orders:", len(
            self.execution.pending_orders
        ))
        print("Total events:", self.processed_events)

    def process_event(self, event):

        if event.type == EventType.MARKET:
            self.handle_market(event)

        elif event.type == EventType.SIGNAL:
            self.handle_signal(event)

        elif event.type == EventType.ORDER:
            self.handle_order(event)

        elif event.type == EventType.FILL:
            self.handle_fill(event)

    def handle_market(self, event):

        self.market_count += 1

        self.execution.on_market_event(event)

        while not self.event_queue.is_empty():

            pending_event = self.event_queue.pop()

            self.process_event(pending_event)

            self.processed_events += 1

        self.portfolio.update_market_price(event)

        self.strategy.on_market_event(event)

        self.equity_history.append({
            "timestamp": event.timestamp,
            "equity": self.portfolio.get_equity(),
            "cash": self.portfolio.cash
        })

    def handle_signal(self, event):

        self.signal_count += 1

        order = self.risk_manager.evaluate_signal(event)

        if order is not None:
            self.event_queue.push(order)

        else:
            self.rejected_count += 1

    def handle_order(self, event):

        self.order_count += 1

        self.execution.submit_order(event)

    def handle_fill(self, event):

        self.fill_count += 1

        self.portfolio.on_fill(event)

        print(
            event.timestamp,
            event.symbol,
            event.side.value,
            f"Qty: {event.quantity}",
            f"Price: {event.fill_price:.2f}",
            f"Cash: {self.portfolio.cash:.2f}"
        )