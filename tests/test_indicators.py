import pytest
from local.strategy.indicators import (
    calculate_tr,
    calculate_atr,
    calculate_donchian_channel,
    calculate_unit_size,
    calculate_stop_price,
)


def test_calculate_tr():
    tr = calculate_tr(high=105, low=95, prev_close=100)
    assert tr == 10
    
    tr = calculate_tr(high=110, low=100, prev_close=95)
    assert tr == 15
    
    tr = calculate_tr(high=100, low=90, prev_close=105)
    assert tr == 15


def test_calculate_atr():
    klines = [
        {"high": 105, "low": 95, "close": 100},
        {"high": 110, "low": 100, "close": 105},
        {"high": 108, "low": 102, "close": 106},
        {"high": 112, "low": 105, "close": 110},
        {"high": 115, "low": 108, "close": 112},
    ]
    
    atr = calculate_atr(klines, period=4)
    assert atr > 0


def test_calculate_donchian_channel():
    klines = [
        {"high": 100, "low": 90},
        {"high": 105, "low": 95},
        {"high": 110, "low": 100},
        {"high": 108, "low": 98},
        {"high": 112, "low": 102},
    ]
    
    channel = calculate_donchian_channel(klines, period=5)
    assert channel["high"] == 112
    assert channel["low"] == 90


def test_calculate_unit_size():
    size = calculate_unit_size(total_capital=100000, n_value=2.0, risk_ratio=0.01)
    assert size == 500
    
    size = calculate_unit_size(total_capital=100000, n_value=0, risk_ratio=0.01)
    assert size == 0


def test_calculate_stop_price():
    stop = calculate_stop_price(entry_price=100, n_value=5, multiplier=2.0, direction="buy")
    assert stop == 90
    
    stop = calculate_stop_price(entry_price=100, n_value=5, multiplier=2.0, direction="sell")
    assert stop == 110
