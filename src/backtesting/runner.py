from src.connectors.repositery import get_market_data
from src.engine.event_queue import EventQueue
from src.engine.market_replay import MarketReplay
from src.engine.trading_engine import TradingEngine
from src.stratergy.ema_crossover import EMACrossoverStrategy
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

        if len(data) < config.slow_period:
            raise ValueError("Insufficient historical data")

        events = EventQueue()

        replay = MarketReplay(data, events)

        strategy = EMACrossoverStrategy(
            events,
            config.fast_period,
            config.slow_period
        )

        portfolio = PortfolioManager(
            config.initial_capital
        )

        risk = RiskManager(
            portfolio,
            max_allocation=config.max_allocation,
            cash_reserve=config.cash_reserve
        )

        execution = ExecutionEngine(
            events,
            risk,
            slippage=config.slippage,
            commission_rate=config.commission_rate
        )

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

        benchmark = BuyAndHoldBenchmark(
            config.initial_capital,
            config.slippage,
            config.commission_rate
        ).run(data)

        strategy_return = (
            net_profit / config.initial_capital
        ) * 100

        metrics = PerformanceMetrics(
            engine.equity_history,
            self.config.initial_capital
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
            "initial_capital": config.initial_capital,
            "final_equity": final_equity,
            "cash": portfolio.cash,
            "net_profit": net_profit,

            "return_pct": (
                net_profit / config.initial_capital
            ) * 100,

            "realized_pnl": portfolio.realized_pnl,
            "unrealized_pnl": portfolio.get_unrealized_pnl(),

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