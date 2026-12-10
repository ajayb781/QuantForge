class BuyAndHoldBenchmark:

    def __init__(self, initial_capital,
                 slippage=0.0005,
                 commission_rate=0.001):

        self.initial_capital = initial_capital
        self.slippage = slippage
        self.commission_rate = commission_rate

    def run(self, data):

        if data.empty:
            raise ValueError("No historical data")

        entry_price = float(data.iloc[0]["Open"])
        final_price = float(data.iloc[-1]["Close"])

        fill_price = entry_price * (1 + self.slippage)

        cost_per_share = fill_price * (
            1 + self.commission_rate
        )

        quantity = int(
            self.initial_capital / cost_per_share
        )

        cash = (
            self.initial_capital
            - quantity * cost_per_share
        )

        final_equity = cash + quantity * final_price

        net_profit = final_equity - self.initial_capital

        return_pct = (
            net_profit / self.initial_capital
        ) * 100

        equity_history = []

        for row in data.itertuples(index=False):

            equity_history.append({
                "timestamp": row.Date,
                "equity": cash + quantity * float(row.Close)
            })

        return {
            "quantity": quantity,
            "entry_price": fill_price,
            "final_price": final_price,
            "final_equity": final_equity,
            "net_profit": net_profit,
            "return_pct": return_pct,
            "equity_history": equity_history
        }