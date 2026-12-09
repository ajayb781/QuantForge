from src.engine.events import FillEvent, OrderSide


class ExecutionEngine:

    def __init__(
        self,
        event_queue,
        risk_manager,
        slippage=0.0005,
        commission_rate=0.001
    ):

        self.event_queue = event_queue
        self.risk_manager = risk_manager
        self.portfolio = risk_manager.portfolio

        self.slippage = slippage
        self.commission_rate = commission_rate

        self.pending_orders = []

        self.rejected_orders = []

    def submit_order(self, event):

        self.pending_orders.append(event)

    def on_market_event(self, event):

        remaining_orders = []

        for order in self.pending_orders:

            if (
                order.symbol != event.symbol
                or event.timestamp <= order.timestamp
            ):

                remaining_orders.append(order)
                continue

            self.execute_order(order, event)

        self.pending_orders = remaining_orders

    def execute_order(self, order, market_event):

        if order.side == OrderSide.BUY:

            fill_price = market_event.open * (
                1 + self.slippage
            )

        else:

            fill_price = market_event.open * (
                1 - self.slippage
            )

        trade_value = order.quantity * fill_price

        commission = trade_value * self.commission_rate

        position = self.portfolio.get_position(order.symbol)

        if order.side == OrderSide.BUY:

            equity = (
                self.portfolio.get_equity()
                + position.quantity * (
                    market_event.open
                    - self.portfolio.market_prices.get(
                        order.symbol, position.average_price
                    )
                )
            )

            budget = min(
                equity * self.risk_manager.max_allocation,
                self.portfolio.cash
                - equity * self.risk_manager.cash_reserve
            )

            if (
                trade_value + commission > budget
                or position.quantity > 0
            ):

                self.rejected_orders.append(order)
                return

        elif order.side == OrderSide.SELL:

            if order.quantity > position.quantity:

                self.rejected_orders.append(order)
                return

        fill = FillEvent(
            symbol=order.symbol,
            timestamp=market_event.timestamp,
            side=order.side,
            quantity=order.quantity,
            fill_price=fill_price,
            commission=commission
        )

        self.event_queue.push(fill)