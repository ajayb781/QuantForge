from dataclasses import replace

import pandas as pd

from src.backtesting.runner import BacktestRunner


class StrategyOptimizer:

    def __init__(self, base_config):
        self.base_config = base_config

    def run(self, fast_periods, slow_periods):

        results = []

        for fast in fast_periods:

            for slow in slow_periods:

                if fast >= slow:
                    continue

                config = replace(
                    self.base_config,
                    fast_period=fast,
                    slow_period=slow
                )

                runner = BacktestRunner(config)

                result = runner.run()

                results.append({
                    "fast_ema": fast,
                    "slow_ema": slow,
                    "final_equity": result["final_equity"],
                    "net_profit": result["net_profit"],
                    "return_pct": result["return_pct"],
                    "executions": result["total_executions"]
                })

        if not results:
            raise ValueError("No valid EMA combinations")

        df = pd.DataFrame(results)

        return df.sort_values(
            by="return_pct",
            ascending=False
        ).reset_index(drop=True)