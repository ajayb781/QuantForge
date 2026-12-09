from src.engine.events import OrderEvent, OrderSide


class RiskManager:

    def __init__(
        self,
        portfolio,
        max_allocation=0.20,
        cash_reserve=0.05,
        cost_buffer=0.002
    ):

        self.portfolio = portfolio
        self.max_allocation = max_allocation
        self.cash_reserve = cash_reserve
        self.cost_buffer = cost_buffer

    def evaluate_signal(self, event):

        position = self.portfolio.get_position(
            event.symbol
        )

        price = self.portfolio.market_prices.get(
            event.symbol
        )

        if price is None or price <= 0:
            return None

        if event.side == OrderSide.BUY:

            if position.quantity > 0:
                return None

            equity = self.portfolio.get_equity()

            allocation = equity * self.max_allocation

            reserve = equity * self.cash_reserve

            available_cash = max(
                0, self.portfolio.cash - reserve
            )

            budget = min(allocation, available_cash)

            estimated_price = price * (
                1 + self.cost_buffer
            )

            quantity = int(budget / estimated_price)

            if quantity <= 0:
                return None

        elif event.side == OrderSide.SELL:

            if position.quantity <= 0:
                return None

            quantity = position.quantity

        else:
            return None

        return OrderEvent(
            symbol=event.symbol,
            timestamp=event.timestamp,
            side=event.side,
            quantity=quantity
        )