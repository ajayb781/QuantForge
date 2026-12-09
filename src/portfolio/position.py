from dataclasses import dataclass


@dataclass
class Position:

    symbol: str
    quantity: int = 0
    average_price: float = 0.0

    def market_value(self, current_price):

        return self.quantity * current_price

    def unrealized_pnl(self, current_price):

        return (
            current_price - self.average_price
        ) * self.quantity