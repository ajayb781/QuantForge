from dataclasses import dataclass


@dataclass
class BacktestConfig:

    symbol: str = "SBIN.NS"
    interval: str = "1d"

    initial_capital: float = 100000

    fast_period: int = 20
    slow_period: int = 50

    max_allocation: float = 0.20
    cash_reserve: float = 0.05

    slippage: float = 0.0005
    commission_rate: float = 0.001

    # New configuration parameters
    strategy: str = "ema"
    probability_threshold: float = 0.5

    start_date: str | None = None
    end_date: str | None = None

    def __post_init__(self):

        if self.initial_capital <= 0:
            raise ValueError("Capital must be positive")

        if self.strategy not in ("ema", "ml"):
            raise ValueError("Invalid strategy")

        if self.strategy == "ema":
            if not 0 < self.fast_period < self.slow_period:
                raise ValueError("Invalid EMA periods")

        if not 0 < self.probability_threshold < 1:
            raise ValueError("Invalid probability threshold")

        if self.strategy == "ml" and self.interval != "1d":
            raise ValueError("ML currently supports daily candles only")

        if not 0 < self.max_allocation <= 1:
            raise ValueError("Invalid allocation")

        if not 0 <= self.cash_reserve < 1:
            raise ValueError("Invalid cash reserve")

        if not 0 <= self.slippage < 1:
            raise ValueError("Invalid slippage")

        if not 0 <= self.commission_rate < 1:
            raise ValueError("Invalid commission")