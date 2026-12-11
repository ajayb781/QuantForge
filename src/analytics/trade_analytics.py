from src.engine.events import OrderSide


class TradeAnalytics:

    def __init__(self, trade_history):

        self.trade_history = trade_history

        self.closed_trades = []

        self.reconstruct_trades()

    def reconstruct_trades(self):

        positions = {}

        for trade in self.trade_history:

            symbol = trade.symbol

            if trade.side == OrderSide.BUY:

                positions[symbol] = trade

            elif trade.side == OrderSide.SELL:

                if symbol not in positions:
                    raise ValueError("Unmatched sell")

                buy = positions.pop(symbol)

                if buy.quantity != trade.quantity:
                    raise ValueError("Partial fills not supported")

                buy_cost = (
                    buy.quantity * buy.fill_price
                    + buy.commission
                )

                sell_value = (
                    trade.quantity * trade.fill_price
                    - trade.commission
                )

                pnl = sell_value - buy_cost

                self.closed_trades.append({
                    "symbol": symbol,
                    "entry_time": buy.timestamp,
                    "exit_time": trade.timestamp,
                    "quantity": trade.quantity,
                    "entry_price": buy.fill_price,
                    "exit_price": trade.fill_price,
                    "pnl": pnl,
                    "return_pct": pnl / buy_cost * 100
                })



    def summary(self):

        profits = [
            trade["pnl"]
            for trade in self.closed_trades
        ]

        winners = [
            pnl for pnl in profits if pnl > 0
        ]

        losers = [
            pnl for pnl in profits if pnl < 0
        ]

        total = len(profits)

        gross_profit = sum(winners)
        gross_loss = abs(sum(losers))

        return {
            "closed_trades": total,

            "winning_trades": len(winners),

            "losing_trades": len(losers),

            "breakeven_trades": (
                total - len(winners) - len(losers)
            ),

            "win_rate": (
                len(winners) / total * 100
                if total else None
            ),

            "gross_profit": gross_profit,

            "gross_loss": gross_loss,

            "profit_factor": (
                gross_profit / gross_loss
                if gross_loss > 0 else None
            ),

            "average_win": (
                gross_profit / len(winners)
                if winners else None
            ),

            "average_loss": (
                gross_loss / len(losers)
                if losers else None
            ),

            "expectancy": (
                sum(profits) / total
                if total else None
            ),

            "net_realized_pnl": sum(profits)
        }