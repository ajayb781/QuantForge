from src.portfolio.position import Position
from src.engine.events import OrderSide


class PortfolioManager:

    def __init__(self, initial_capital=100000):

        if initial_capital <= 0:
            raise ValueError("Invalid initial capital")

        self.initial_capital = initial_capital
        self.cash = initial_capital

        self.positions = {}
        self.market_prices = {}
        self.trade_history = []

        self.realized_pnl = 0.0

    def get_position(self, symbol):

        if symbol not in self.positions:
            self.positions[symbol] = Position(symbol)

        return self.positions[symbol]

    def update_market_price(self, event):

        self.market_prices[event.symbol] = event.close

    def get_equity(self):

        equity = self.cash

        for symbol, position in self.positions.items():

            price = self.market_prices.get(
                symbol, position.average_price
            )

            equity += position.market_value(price)

        return equity

    def get_unrealized_pnl(self):

        total = 0.0

        for symbol, position in self.positions.items():

            price = self.market_prices.get(
                symbol, position.average_price
            )

            total += position.unrealized_pnl(price)

        return total


    def on_fill(self, event):

        if event.quantity <= 0 or event.fill_price <= 0:
            raise ValueError("Invalid fill")

        if event.commission < 0:
            raise ValueError("Invalid commission")

        position = self.get_position(event.symbol)

        trade_value = event.quantity * event.fill_price

        if event.side == OrderSide.BUY:

            total_cost = trade_value + event.commission

            if total_cost > self.cash:
                raise ValueError("Insufficient cash")

            old_cost = (
                position.quantity * position.average_price
            )

            position.quantity += event.quantity

            position.average_price = (
                old_cost + total_cost
            ) / position.quantity

            self.cash -= total_cost

        elif event.side == OrderSide.SELL:

            if event.quantity > position.quantity:
                raise ValueError("Insufficient holdings")

            self.realized_pnl += (
                (event.fill_price - position.average_price)
                * event.quantity - event.commission
            )

            position.quantity -= event.quantity

            self.cash += trade_value - event.commission

            if position.quantity == 0:
                position.average_price = 0.0

        else:
            raise ValueError("Invalid order side")

        self.market_prices[event.symbol] = event.fill_price
        self.trade_history.append(event)