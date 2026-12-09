from src.connectors.repositery import get_market_data
from src.engine.event_queue import EventQueue
from src.engine.market_replay import MarketReplay
from src.engine.trading_engine import TradingEngine
from src.stratergy.ema_crossover import EMACrossoverStrategy

data = get_market_data("SBIN.NS")

events = EventQueue()

replay = MarketReplay(data, events)

strategy = EMACrossoverStrategy(events)

engine = TradingEngine(replay, events, strategy)

engine.run()

assert engine.market_count == len(data)

assert engine.processed_events == (
    engine.market_count + engine.signal_count
)