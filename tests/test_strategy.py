import pytest
from local.strategy.turtle import TurtleStrategy, TurtleConfig


@pytest.fixture
def strategy():
    config = TurtleConfig(
        entry_period=20,
        exit_period=10,
        stop_multiplier=2.0,
        risk_ratio=0.01,
        max_units=4,
        add_threshold=0.5
    )
    return TurtleStrategy(config)


def test_should_enter(strategy):
    klines = [{"high": 100 + i, "low": 95 + i, "close": 98 + i} for i in range(25)]
    quote = {"price": 125, "open": 100}
    
    result = strategy.should_enter(
        price=125,
        klines=klines,
        quote=quote,
        position=None
    )
    assert result is True


def test_should_exit(strategy):
    klines = [{"high": 110 - i, "low": 100 - i, "close": 105 - i} for i in range(15)]
    position = {"stop_price": 95, "entry_price": 100}
    
    result = strategy.should_exit(
        price=90,
        klines=klines,
        position=position
    )
    assert result is True


def test_calculate_position_size(strategy):
    klines = [
        {"high": 105, "low": 95, "close": 100},
        {"high": 110, "low": 100, "close": 105},
        {"high": 108, "low": 102, "close": 106},
    ] * 10
    
    size = strategy.calculate_position_size(total_capital=100000, klines=klines)
    assert size >= 0


def test_calculate_stop(strategy):
    klines = [
        {"high": 105, "low": 95, "close": 100},
        {"high": 110, "low": 100, "close": 105},
    ] * 10
    
    stop = strategy.calculate_stop(entry_price=100, klines=klines)
    assert stop < 100
