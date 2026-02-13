from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseCondition(ABC):
    @abstractmethod
    def evaluate(self, context: Dict[str, Any]) -> bool:
        pass
    
    def get_name(self) -> str:
        return self.__class__.__name__


class BreakoutHighCondition(BaseCondition):
    def __init__(self, period: int = 20, multiplier: float = 1.0):
        self.period = period
        self.multiplier = multiplier
    
    def evaluate(self, context: Dict[str, Any]) -> bool:
        price = context.get("price", 0)
        donchian = context.get("donchian", {})
        high = donchian.get("high", 0)
        
        if high <= 0:
            return False
        return price >= high * self.multiplier


class BreakoutLowCondition(BaseCondition):
    def __init__(self, period: int = 10):
        self.period = period
    
    def evaluate(self, context: Dict[str, Any]) -> bool:
        price = context.get("price", 0)
        donchian = context.get("donchian_exit", {})
        low = donchian.get("low", 0)
        
        if low <= 0:
            return False
        return price <= low


class NStopLossCondition(BaseCondition):
    def __init__(self, multiplier: float = 2.0):
        self.multiplier = multiplier
    
    def evaluate(self, context: Dict[str, Any]) -> bool:
        price = context.get("price", 0)
        position = context.get("position")
        
        if not position:
            return False
        
        stop_price = position.get("stop_price", 0)
        if stop_price <= 0:
            return False
        
        return price <= stop_price


class NotLimitUpCondition(BaseCondition):
    def evaluate(self, context: Dict[str, Any]) -> bool:
        quote = context.get("quote", {})
        limit_ratio = context.get("limit_ratio", 0.1)
        
        price = quote.get("price", 0)
        prev_close = quote.get("open", 0)
        
        if prev_close <= 0:
            return True
        
        limit_price = prev_close * (1 + limit_ratio)
        return price < limit_price * 0.998


class NotLimitDownCondition(BaseCondition):
    def evaluate(self, context: Dict[str, Any]) -> bool:
        quote = context.get("quote", {})
        limit_ratio = context.get("limit_ratio", 0.1)
        
        price = quote.get("price", 0)
        prev_close = quote.get("open", 0)
        
        if prev_close <= 0:
            return True
        
        limit_price = prev_close * (1 - limit_ratio)
        return price > limit_price * 1.002


class MaxUnitsCondition(BaseCondition):
    def __init__(self, max_units: int = 4):
        self.max_units = max_units
    
    def evaluate(self, context: Dict[str, Any]) -> bool:
        position = context.get("position")
        if not position:
            return True
        return position.get("units", 0) < self.max_units


class ConditionSet:
    def __init__(self):
        self.conditions: list = []
    
    def add(self, condition: BaseCondition):
        self.conditions.append(condition)
        return self
    
    def evaluate_all(self, context: Dict[str, Any]) -> bool:
        if not self.conditions:
            return True
        return all(c.evaluate(context) for c in self.conditions)
    
    def evaluate_any(self, context: Dict[str, Any]) -> bool:
        if not self.conditions:
            return False
        return any(c.evaluate(context) for c in self.conditions)
