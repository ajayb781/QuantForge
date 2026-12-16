from pprint import pprint

from src.backtesting.config import BacktestConfig
from src.backtesting.runner import BacktestRunner


config = BacktestConfig(
    symbol="SBIN.NS",
    initial_capital=100000,
    strategy="ml",
    probability_threshold=0.5
)

runner = BacktestRunner(config)

result = runner.run()

print("\n========== ML BACKTEST ==========")

for key in [
    "strategy",
    "symbol",
    "start_date",
    "end_date",
    "initial_capital",
    "final_equity",
    "net_profit",
    "return_pct",
    "benchmark_return",
    "excess_return",
    "total_executions"
]:
    print(f"{key}: {result[key]}")

print("\n========== PERFORMANCE ==========")

pprint(result["performance_metrics"])

print("\n========== TRADE METRICS ==========")

pprint(result["trade_metrics"])