from dataclasses import dataclass
from enum import Enum
from datetime import datetime


class EventType(Enum):
    MARKET = "MARKET"
    SIGNAL = "SIGNAL"
    ORDER = "ORDER"
    FILL = "FILL"


class OrderSide(Enum):
    BUY = "BUY"
    SELL = "SELL"


@dataclass
class MarketEvent:
    symbol: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int

    type = EventType.MARKET


@dataclass
class SignalEvent:
    symbol: str
    timestamp: datetime
    side: OrderSide

    type = EventType.SIGNAL


@dataclass
class OrderEvent:
    symbol: str
    timestamp: datetime
    side: OrderSide
    quantity: int

    type = EventType.ORDER


@dataclass
class FillEvent:
    symbol: str
    timestamp: datetime
    side: OrderSide
    quantity: int
    fill_price: float
    commission: float

    type = EventType.FILL