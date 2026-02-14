from typing import Dict, Any, List, Optional
from dataclasses import dataclass
import logging

from local.conditions.base import (
    ConditionSet,
    BreakoutHighCondition,
    BreakoutLowCondition,
    NStopLossCondition,
    NotLimitUpCondition,
    MaxUnitsCondition,
)
from local.strategy.indicators import (
    calculate_donchian_channel,
    calculate_n_value,
    calculate_unit_size,
    calculate_stop_price,
)

logger = logging.getLogger(__name__)


@dataclass
class TurtleConfig:
    entry_period: int = 20
    exit_period: int = 10
    stop_multiplier: float = 2.0
    risk_ratio: float = 0.01
    max_units: int = 4
    add_threshold: float = 0.5


class TurtleStrategy:
    def __init__(self, config: TurtleConfig):
        self.config = config
        self.entry_conditions = ConditionSet()
        self.exit_conditions = ConditionSet()
        self.stop_conditions = ConditionSet()
        self.position_conditions = ConditionSet()
        
        self._setup_conditions()
    
    def _setup_conditions(self):
        self.entry_conditions.add(BreakoutHighCondition(self.config.entry_period))
        self.entry_conditions.add(NotLimitUpCondition())
        
        self.exit_conditions.add(BreakoutLowCondition(self.config.exit_period))  //止盈
        
        self.stop_conditions.add(NStopLossCondition(self.config.stop_multiplier)) //止损
        
        self.position_conditions.add(MaxUnitsCondition(self.config.max_units))
    
    def should_enter(
        self,
        price: float,
        klines: List[Dict[str, Any]],
        quote: Dict[str, Any],
        position: Optional[Dict[str, Any]] = None
    ) -> bool:
        donchian = calculate_donchian_channel(klines, self.config.entry_period)
        
        context = {
            "price": price,
            "donchian": donchian,
            "quote": quote,
            "position": position,
        }
        
        return self.entry_conditions.evaluate_all(context)
    
    def should_exit(
        self,
        price: float,
        klines: List[Dict[str, Any]],
        position: Dict[str, Any]
    ) -> bool:
        donchian_exit = calculate_donchian_channel(klines, self.config.exit_period)
        
        context = {
            "price": price,
            "donchian_exit": donchian_exit,
            "position": position,
        }
        
        return self.exit_conditions.evaluate_any(context) or self.stop_conditions.evaluate_any(context)
    
    def should_add_position(
        self,
        price: float,
        position: Dict[str, Any]
    ) -> bool:
        if not position:
            return False
        
        entry_price = position.get("entry_price", 0)
        n_value = position.get("n_value", 0)
        
        if entry_price <= 0 or n_value <= 0:
            return False
        
        add_price = entry_price + n_value * self.config.add_threshold
        return price >= add_price
    
    def can_add_position(self, position: Optional[Dict[str, Any]]) -> bool:
        context = {"position": position}
        return self.position_conditions.evaluate_all(context)
    
    def calculate_position_size(
        self,
        total_capital: float,
        klines: List[Dict[str, Any]]
    ) -> int:
        n_value = calculate_n_value(klines, self.config.entry_period)
        return calculate_unit_size(total_capital, n_value, self.config.risk_ratio)
    
    def calculate_stop(
        self,
        entry_price: float,
        klines: List[Dict[str, Any]]
    ) -> float:
        n_value = calculate_n_value(klines, self.config.entry_period)
        return calculate_stop_price(entry_price, n_value, self.config.stop_multiplier)
    
    def get_n_value(self, klines: List[Dict[str, Any]]) -> float:
        return calculate_n_value(klines, self.config.entry_period)
    
    def update_stop_price(
        self,
        position: Dict[str, Any],
        new_entry_price: float
    ) -> float:
        n_value = position.get("n_value", 0)
        return calculate_stop_price(new_entry_price, n_value, self.config.stop_multiplier)
