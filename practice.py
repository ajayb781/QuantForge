from pprint import pprint

from src.backtesting.config import BacktestConfig
from src.backtesting.runner import BacktestRunner


config = BacktestConfig(
    symbol="SBIN.NS",
    initial_capital=100000,
    fast_period=10,
    slow_period=30
)

result = BacktestRunner(config).run()

print("\n========== PERFORMANCE METRICS ==========")

pprint(result["performance_metrics"])

print("\n========== TRADE METRICS ==========")

pprint(result["trade_metrics"])

print("\n========== VALIDATION ==========")

assert abs(
    result["performance_metrics"]["total_return"]
    - result["return_pct"]
) < 1e-6

assert abs(
    result["trade_metrics"]["net_realized_pnl"]
    - result["realized_pnl"]
) < 1e-6

assert abs(
    result["realized_pnl"]
    + result["unrealized_pnl"]
    - result["net_profit"]
) < 1e-6

assert (
    result["trade_metrics"]["closed_trades"]
    ==
    result["trade_metrics"]["winning_trades"]
    + result["trade_metrics"]["losing_trades"]
    + result["trade_metrics"]["breakeven_trades"]
)

print("All analytics validation checks passed!")