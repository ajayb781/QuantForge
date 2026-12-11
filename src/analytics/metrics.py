import numpy as np
import pandas as pd


class PerformanceMetrics:

    def __init__(self, equity_history, initial_capital):

        self.data = pd.DataFrame(equity_history)

        if self.data.empty:
            raise ValueError("Equity history is empty")

        if initial_capital <= 0:
            raise ValueError("Invalid initial capital")

        self.initial_capital = initial_capital

        self.data = self.data.sort_values(
            "timestamp"
        ).reset_index(drop=True)

        self.equity = pd.concat(
            [
                pd.Series([float(initial_capital)]),
                self.data["equity"].astype(float)
            ],
            ignore_index=True
        )

        self.returns = self.equity.pct_change().dropna()

    def total_return(self):

        final_equity = self.equity.iloc[-1]

        return float(
            (final_equity / self.initial_capital - 1)
            * 100
        )

    def max_drawdown(self):

        running_peak = self.equity.cummax()

        drawdown = (
            self.equity - running_peak
        ) / running_peak

        return float(-drawdown.min() * 100)

    def annualized_volatility(self):

        if len(self.returns) < 2:
            return 0.0

        volatility = self.returns.std()

        return float(
            volatility * np.sqrt(252) * 100
        )



    def cagr(self):

        periods = len(self.returns)

        years = periods / 252

        if years <= 0:
            return None

        final_equity = self.equity.iloc[-1]

        if final_equity <= 0:
            return None

        growth = (
            final_equity / self.initial_capital
        )

        return float(
            (growth ** (1 / years) - 1) * 100
        )


    def sortino_ratio(self, risk_free_rate=0.06):

        if len(self.returns) < 2:
            return None

        daily_rf = risk_free_rate / 252

        excess_returns = self.returns - daily_rf

        downside = np.minimum(
            excess_returns, 0
        )

        downside_deviation = np.sqrt(
            np.mean(downside ** 2)
        )

        if downside_deviation <= 0:
            return None

        sortino = (
            excess_returns.mean()
            / downside_deviation
        ) * np.sqrt(252)

        return float(sortino)


    def sharpe_ratio(self, risk_free_rate=0.06):

        if len(self.returns) < 2:
            return None

        daily_rf = risk_free_rate / 252

        excess_returns = self.returns - daily_rf

        volatility = excess_returns.std()

        if volatility <= 0:
            return None

        sharpe = (
            excess_returns.mean()
            / volatility
        ) * np.sqrt(252)

        return float(sharpe)