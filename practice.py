from src.connectors.repositery import get_market_data
from src.engine.event_queue import EventQueue
from src.engine.market_replay import MarketReplay
from src.engine.trading_engine import TradingEngine

data = get_market_data("SBIN.NS")

events = EventQueue()

replay = MarketReplay(data, events)

engine = TradingEngine(replay, events)

engine.run()

assert engine.processed_events == len(data)

print("All candles processed successfully!")