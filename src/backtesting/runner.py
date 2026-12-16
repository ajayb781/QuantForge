import pandas as pd

from src.connectors.repositery import get_market_data
from src.engine.event_queue import EventQueue
from src.engine.market_replay import MarketReplay
from src.engine.trading_engine import TradingEngine
from src.engine.events import MarketEvent

from src.stratergy.ema_crossover import EMACrossoverStrategy
from src.stratergy.ml_stratergy import MLStrategy

from src.ml.inference import MLPredictor

from src.portfolio.portfolio_manager import PortfolioManager
from src.risk.risk_manager import RiskManager
from src.execution.execution_engine import ExecutionEngine

from src.backtesting.benchmark import BuyAndHoldBenchmark
from src.analytics.metrics import PerformanceMetrics
from src.analytics.trade_analytics import TradeAnalytics


class BacktestRunner:

    def __init__(self, config):
        self.config = config

    def run(self):

        config = self.config

        data = get_market_data(
            config.symbol,
            config.interval
        )

        data = data.sort_values("Date").copy()

        all_data = data.copy()

        predictions = None
        predictor = None

        # Prepare ML predictions
        if config.strategy == "ml":

            predictor = MLPredictor()

            predictions = predictor.predict_history(
                config.symbol
            )

            first_prediction = predictions["Date"].min()

            data = data[
                data["Date"] >= first_prediction
            ].copy()

        # Apply start date
        if config.start_date is not None:

            start = pd.Timestamp(config.start_date)

            if start.tzinfo is None:
                start = start.tz_localize("Asia/Kolkata")

            data = data[
                data["Date"] >= start
            ].copy()

        # Apply end date
        if config.end_date is not None:

            end = pd.Timestamp(config.end_date)

            if end.tzinfo is None:
                end = end.tz_localize("Asia/Kolkata")

            data = data[
                data["Date"] <= end
            ].copy()

        data = data.reset_index(drop=True)

        minimum_candles = (
            config.slow_period
            if config.strategy == "ema"
            else 2
        )

        if len(data) < minimum_candles:
            raise ValueError("Insufficient historical data")

        events = EventQueue()

        replay = MarketReplay(data, events)

        # EMA strategy
        if config.strategy == "ema":

            warmup_queue = EventQueue()

            strategy = EMACrossoverStrategy(
                warmup_queue,
                config.fast_period,
                config.slow_period
            )

            warmup_data = all_data[
                all_data["Date"] < data["Date"].min()
            ]

            for row in warmup_data.itertuples(index=False):

                event = MarketEvent(
                    symbol=row.Symbol,
                    timestamp=row.Date,
                    open=row.Open,
                    high=row.High,
                    low=row.Low,
                    close=row.Close,
                    volume=row.Volume
                )

                strategy.on_market_event(event)

            strategy.event_queue = events

        # ML strategy
        elif config.strategy == "ml":

            strategy = MLStrategy(
                events,
                predictions,
                threshold=config.probability_threshold
            )

        else:
            raise ValueError("Unsupported strategy")

        # Portfolio
        portfolio = PortfolioManager(
            config.initial_capital
        )

        # Risk management
        risk = RiskManager(
            portfolio,
            max_allocation=config.max_allocation,
            cash_reserve=config.cash_reserve
        )

        # Execution engine
        execution = ExecutionEngine(
            events,
            risk,
            slippage=config.slippage,
            commission_rate=config.commission_rate
        )

        # Trading engine
        engine = TradingEngine(
            replay,
            events,
            strategy,
            portfolio,
            risk,
            execution
        )

        engine.run()

        final_equity = portfolio.get_equity()

        net_profit = (
            final_equity - config.initial_capital
        )

        # Buy and hold benchmark
        benchmark = BuyAndHoldBenchmark(
            config.initial_capital,
            config.slippage,
            config.commission_rate
        ).run(data)

        strategy_return = (
            net_profit / config.initial_capital
        ) * 100

        # Performance analytics
        metrics = PerformanceMetrics(
            engine.equity_history,
            config.initial_capital
        )

        trade_analytics = TradeAnalytics(
            portfolio.trade_history
        )

        performance_summary = {
            "total_return": metrics.total_return(),
            "cagr": metrics.cagr(),
            "max_drawdown": metrics.max_drawdown(),
            "annualized_volatility": (
                metrics.annualized_volatility()
            ),
            "sharpe_ratio": metrics.sharpe_ratio(),
            "sortino_ratio": metrics.sortino_ratio()
        }

        trade_summary = trade_analytics.summary()

        return {
            "symbol": config.symbol,

            "strategy": config.strategy,

            "start_date": str(data["Date"].min()),

            "end_date": str(data["Date"].max()),

            "model_name": (
                predictor.artifact["model_name"]
                if predictor is not None
                else None
            ),

            "model_version": (
                predictor.artifact["version"]
                if predictor is not None
                else None
            ),

            "initial_capital": config.initial_capital,

            "final_equity": final_equity,

            "cash": portfolio.cash,

            "net_profit": net_profit,

            "return_pct": strategy_return,

            "realized_pnl": portfolio.realized_pnl,

            "unrealized_pnl": (
                portfolio.get_unrealized_pnl()
            ),

            "total_executions": engine.fill_count,

            "market_events": engine.market_count,

            "signal_events": engine.signal_count,

            "equity_history": engine.equity_history,

            "trade_history": portfolio.trade_history,

            "benchmark_return": benchmark["return_pct"],

            "excess_return": (
                strategy_return - benchmark["return_pct"]
            ),

            "benchmark_equity_history": (
                benchmark["equity_history"]
            ),

            "performance_metrics": performance_summary,

            "trade_metrics": trade_summary,

            "closed_trades": trade_analytics.closed_trades
        }