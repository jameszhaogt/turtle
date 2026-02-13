from typing import Dict, Any, List, Optional
from dataclasses import dataclass
import yaml
import logging

from shared.database import Database
from shared.constants import DEFAULT_RISK_PARAMS
from local.api.client import APIClient
from local.strategy.turtle import TurtleStrategy, TurtleConfig
from local.alert.notifier import AlertService

logger = logging.getLogger(__name__)


@dataclass
class RiskConfig:
    max_single_position: float = 0.2
    max_total_position: float = 0.8
    max_daily_loss: float = 0.03
    max_order_fail_count: int = 3


class RiskManager:
    def __init__(self, config: RiskConfig, db: Database):
        self.config = config
        self.db = db
        self.order_fail_count = 0
        self.daily_start_asset = 0
    
    async def check_position_limit(
        self,
        symbol: str,
        volume: int,
        price: float,
        account: Dict[str, Any]
    ) -> bool:
        total_asset = account.get("total_asset", 0)
        if total_asset <= 0:
            return False
        
        position_value = volume * price
        position_ratio = position_value / total_asset
        
        if position_ratio > self.config.max_single_position:
            logger.warning(f"单标的仓位超限: {symbol} {position_ratio:.2%}")
            return False
        
        return True
    
    async def check_total_position(
        self,
        account: Dict[str, Any]
    ) -> bool:
        market_value = account.get("market_value", 0)
        total_asset = account.get("total_asset", 0)
        
        if total_asset <= 0:
            return False
        
        position_ratio = market_value / total_asset
        return position_ratio < self.config.max_total_position
    
    async def check_daily_loss(
        self,
        account: Dict[str, Any]
    ) -> bool:
        if self.daily_start_asset <= 0:
            self.daily_start_asset = account.get("total_asset", 0)
            return True
        
        current_asset = account.get("total_asset", 0)
        loss_ratio = (self.daily_start_asset - current_asset) / self.daily_start_asset
        
        if loss_ratio >= self.config.max_daily_loss:
            logger.warning(f"当日亏损超限: {loss_ratio:.2%}")
            return False
        
        return True
    
    def record_order_fail(self):
        self.order_fail_count += 1
        if self.order_fail_count >= self.config.max_order_fail_count:
            logger.error("连续下单失败次数超限")
            return False
        return True
    
    def reset_order_fail_count(self):
        self.order_fail_count = 0
    
    def reset_daily(self):
        self.daily_start_asset = 0
        self.order_fail_count = 0
