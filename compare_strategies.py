import pandas as pd

from src.backtesting.config import BacktestConfig
from src.backtesting.runner import BacktestRunner


results = []

for strategy in ["ema", "ml"]:

    config = BacktestConfig(
        symbol="SBIN.NS",
        initial_capital=100000,
        strategy=strategy,
        start_date="2025-02-18",
        end_date="2026-12-11"
    )

    result = BacktestRunner(config).run()

    performance = result["performance_metrics"]
    trades = result["trade_metrics"]

    results.append({
        "Strategy": strategy.upper(),
        "Final Equity": result["final_equity"],
        "Return (%)": result["return_pct"],
        "Drawdown (%)": performance["max_drawdown"],
        "CAGR (%)": performance["cagr"],
        "Sharpe": performance["sharpe_ratio"],
        "Win Rate (%)": trades["win_rate"],
        "Profit Factor": trades["profit_factor"],
        "Executions": result["total_executions"]
    })

comparison = pd.DataFrame(results)

print("\n========== STRATEGY COMPARISON ==========")

print(comparison.round(4).to_string(index=False))

print(
    "\nBuy and Hold Return:",
    round(result["benchmark_return"], 4),
    "%"
)