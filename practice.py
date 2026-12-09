from src.connectors.repositery import get_market_data
from src.engine.event_queue import EventQueue
from src.engine.market_replay import MarketReplay
from src.engine.trading_engine import TradingEngine
from src.stratergy.ema_crossover import EMACrossoverStrategy
from src.portfolio.portfolio_manager import PortfolioManager
from src.risk.risk_manager import RiskManager

data = get_market_data("SBIN.NS")

events = EventQueue()

replay = MarketReplay(data, events)

strategy = EMACrossoverStrategy(events)

portfolio = PortfolioManager(100000)

risk = RiskManager(portfolio)

engine = TradingEngine(
    replay,
    events,
    strategy,
    portfolio,
    risk
)

engine.run()

print("\nFinal equity:", portfolio.get_equity())

assert engine.market_count == len(data)

assert engine.signal_count == (
    engine.order_count + engine.rejected_count
)

assert engine.processed_events == (
    engine.market_count
    + engine.signal_count
    + engine.order_count
)