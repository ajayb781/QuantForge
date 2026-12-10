from src.connectors.backtest_repository import (
    get_backtest_runs,
    get_backtest_trades
)

runs = get_backtest_runs()

print("Total saved backtests:", len(runs))

for run in runs:

    print(
        "ID:", run["backtest_id"],
        "| Symbol:", run["symbol"],
        "| Return:", round(run["return_pct"], 2)
    )

if runs:

    latest_id = runs[0]["backtest_id"]

    trades = get_backtest_trades(latest_id)

    print("\nLatest backtest trades:")

    for trade in trades:

        print(
            trade["timestamp"],
            trade["side"],
            trade["quantity"],
            trade["fill_price"]
        )

    assert len(trades) == runs[0]["total_executions"]

    print("\nDatabase consistency check passed!")