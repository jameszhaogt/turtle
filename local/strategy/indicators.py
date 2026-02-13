from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


def calculate_tr(high: float, low: float, prev_close: float) -> float:
    return max(high - low, abs(high - prev_close), abs(low - prev_close))


def calculate_atr(klines: List[Dict[str, Any]], period: int = 20) -> float:
    if len(klines) < period + 1:
        return 0
    
    tr_values = []
    for i in range(1, len(klines)):
        tr = calculate_tr(
            klines[i]["high"],
            klines[i]["low"],
            klines[i-1]["close"]
        )
        tr_values.append(tr)
    
    if len(tr_values) < period:
        return 0
    
    atr = sum(tr_values[-period:]) / period
    return atr


def calculate_donchian_channel(
    klines: List[Dict[str, Any]], 
    period: int = 20
) -> Dict[str, float]:
    if len(klines) < period:
        return {"high": 0, "low": 0}
    
    recent_klines = klines[-period:]
    high = max(k["high"] for k in recent_klines)
    low = min(k["low"] for k in recent_klines)
    
    return {"high": high, "low": low}


def calculate_n_value(klines: List[Dict[str, Any]], period: int = 20) -> float:
    return calculate_atr(klines, period)


def calculate_unit_size(
    total_capital: float,
    n_value: float,
    risk_ratio: float = 0.01
) -> int:
    if n_value <= 0:
        return 0
    
    dollar_volatility = n_value
    position_size = (total_capital * risk_ratio) / dollar_volatility
    
    return int(position_size)


def calculate_stop_price(
    entry_price: float,
    n_value: float,
    multiplier: float = 2.0,
    direction: str = "buy"
) -> float:
    if direction == "buy":
        return entry_price - n_value * multiplier
    else:
        return entry_price + n_value * multiplier


def is_breakout_high(
    current_price: float,
    donchian_high: float,
    multiplier: float = 1.0
) -> bool:
    return current_price >= donchian_high * multiplier


def is_breakout_low(
    current_price: float,
    donchian_low: float
) -> bool:
    return current_price <= donchian_low
