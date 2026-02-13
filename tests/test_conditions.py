import pytest
from local.conditions.base import (
    BreakoutHighCondition,
    BreakoutLowCondition,
    NStopLossCondition,
    NotLimitUpCondition,
    MaxUnitsCondition,
    ConditionSet,
)


def test_breakout_high_condition():
    condition = BreakoutHighCondition(period=20, multiplier=1.0)
    
    context = {
        "price": 105,
        "donchian": {"high": 100, "low": 90}
    }
    assert condition.evaluate(context) is True
    
    context = {
        "price": 95,
        "donchian": {"high": 100, "low": 90}
    }
    assert condition.evaluate(context) is False


def test_breakout_low_condition():
    condition = BreakoutLowCondition(period=10)
    
    context = {
        "price": 85,
        "donchian_exit": {"high": 100, "low": 90}
    }
    assert condition.evaluate(context) is True
    
    context = {
        "price": 95,
        "donchian_exit": {"high": 100, "low": 90}
    }
    assert condition.evaluate(context) is False


def test_n_stop_loss_condition():
    condition = NStopLossCondition(multiplier=2.0)
    
    context = {
        "price": 88,
        "position": {"stop_price": 90}
    }
    assert condition.evaluate(context) is True
    
    context = {
        "price": 95,
        "position": {"stop_price": 90}
    }
    assert condition.evaluate(context) is False


def test_not_limit_up_condition():
    condition = NotLimitUpCondition()
    
    context = {
        "quote": {"price": 10.5, "open": 10.0},
        "limit_ratio": 0.1
    }
    assert condition.evaluate(context) is True
    
    context = {
        "quote": {"price": 11.0, "open": 10.0},
        "limit_ratio": 0.1
    }
    assert condition.evaluate(context) is False


def test_max_units_condition():
    condition = MaxUnitsCondition(max_units=4)
    
    context = {"position": {"units": 3}}
    assert condition.evaluate(context) is True
    
    context = {"position": {"units": 4}}
    assert condition.evaluate(context) is False


def test_condition_set():
    condition_set = ConditionSet()
    condition_set.add(BreakoutHighCondition())
    condition_set.add(NotLimitUpCondition())
    
    context = {
        "price": 105,
        "donchian": {"high": 100, "low": 90},
        "quote": {"price": 105, "open": 100},
        "limit_ratio": 0.1
    }
    assert condition_set.evaluate_all(context) is True
