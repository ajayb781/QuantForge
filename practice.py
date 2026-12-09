from src.connectors.repositery import get_market_data
from src.engine.event_queue import EventQueue
from src.engine.market_replay import MarketReplay
from src.engine.trading_engine import TradingEngine
from src.stratergy.ema_crossover import EMACrossoverStrategy
from src.portfolio.portfolio_manager import PortfolioManager
from src.risk.risk_manager import RiskManager
from src.execution.execution_engine import ExecutionEngine


data = get_market_data("SBIN.NS")

events = EventQueue()

replay = MarketReplay(data, events)

strategy = EMACrossoverStrategy(events)

portfolio = PortfolioManager(100000)

risk = RiskManager(portfolio)

execution = ExecutionEngine(events, risk)

engine = TradingEngine(
    replay,
    events,
    strategy,
    portfolio,
    risk,
    execution
)

engine.run()


initial = portfolio.initial_capital
final = portfolio.get_equity()

net_profit = final - initial

return_pct = (net_profit / initial) * 100

print("\n========== BACKTEST RESULTS ==========")

print(f"Initial capital: {initial:.2f}")
print(f"Final equity: {final:.2f}")
print(f"Available cash: {portfolio.cash:.2f}")
print(f"Net P&L: {net_profit:.2f}")
print(f"Realized P&L: {portfolio.realized_pnl:.2f}")
print(f"Unrealized P&L: {portfolio.get_unrealized_pnl():.2f}")
print(f"Total return: {return_pct:.2f}%")
print(f"Total executions: {len(portfolio.trade_history)}")

print("\nOpen positions:")

for symbol, position in portfolio.positions.items():

    if position.quantity > 0:

        print(
            symbol,
            "Quantity:", position.quantity,
            "Average price:", round(position.average_price, 2)
        )

assert engine.market_count == len(data)

assert engine.processed_events == (
    engine.market_count
    + engine.signal_count
    + engine.order_count
    + engine.fill_count
)

assert abs(
    net_profit
    - portfolio.realized_pnl
    - portfolio.get_unrealized_pnl()
) < 0.000001

assert portfolio.cash >= 0

assert len(engine.equity_history) == len(data)

print("\nAll consistency checks passed!")