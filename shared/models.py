from enum import Enum
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List


class OrderDirection(str, Enum):
    BUY = "buy"
    SELL = "sell"


class OrderStatus(str, Enum):
    SUBMITTED = "submitted"
    PARTIAL = "partial"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


class OrderType(str, Enum):
    MARKET = "market"
    LIMIT = "limit"


class SymbolType(str, Enum):
    STOCK = "stock"
    ETF = "etf"


@dataclass
class Position:
    symbol: str
    direction: OrderDirection
    volume: int
    avg_cost: float
    current_price: float
    units: int
    entry_price: float
    stop_price: float
    n_value: float
    updated_at: datetime


@dataclass
class Order:
    order_id: str
    symbol: str
    direction: OrderDirection
    price: float
    volume: int
    filled_volume: int
    status: OrderStatus
    order_type: OrderType
    created_at: datetime
    updated_at: datetime


@dataclass
class TradeLog:
    symbol: str
    action: str
    price: float
    volume: int
    profit: float
    reason: str
    created_at: datetime


@dataclass
class Account:
    total_asset: float
    available: float
    market_value: float
    profit_today: float


@dataclass
class Quote:
    symbol: str
    price: float
    open: float
    high: float
    low: float
    volume: float
    amount: float
    bid_prices: List[float]
    ask_prices: List[float]
    timestamp: int


@dataclass
class Kline:
    symbol: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    timestamp: int


@dataclass
class SymbolConfig:
    code: str
    name: str
    type: SymbolType
    allocate_ratio: float
    max_position: float
    enabled: bool
