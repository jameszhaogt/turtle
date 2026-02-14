import yaml
from typing import Dict, Any, List, Optional
import asyncio
from datetime import datetime
import logging

from shared.database import Database
from local.api.client import APIClient
from local.strategy.turtle import TurtleStrategy, TurtleConfig
from local.core.risk_manager import RiskManager, RiskConfig
from local.core.state_manager import StateManager
from local.alert.notifier import AlertService
from local.utils.logger import setup_logger

logger = setup_logger("engine")


def load_yaml(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


class Engine:
    def __init__(self, config_path: str = "local/config/config.yaml"):
        self.config = load_yaml(config_path)
        self.running = False
        
        self.db = Database(self.config["database"]["path"])
        
        self.client = APIClient(
            host=self.config["remote"]["host"],
            api_key=self.config["remote"]["api_key"],
            api_secret=self.config["remote"]["api_secret"]
        )
        
        strategy_config = load_yaml("local/config/strategy.yaml")
        self.strategy = TurtleStrategy(TurtleConfig(
            entry_period=strategy_config["entry"]["period"],
            exit_period=strategy_config["exit"]["period"],
            stop_multiplier=strategy_config["stop_loss"]["multiplier"],
            risk_ratio=strategy_config["position"]["risk_ratio"],
            max_units=strategy_config["position"]["max_units"],
            add_threshold=strategy_config["position"]["add_threshold"],
        ))
        
        risk_config = strategy_config.get("risk", {})
        self.risk_manager = RiskManager(
            RiskConfig(
                max_single_position=risk_config.get("max_single_position", 0.2),
                max_total_position=risk_config.get("max_total_position", 0.8),
                max_daily_loss=risk_config.get("max_daily_loss", 0.03),
            ),
            self.db
        )
        
        self.state_manager = StateManager(self.db)
        
        alert_config = load_yaml("local/config/alert.yaml")
        self.alert_service = AlertService(alert_config.get("webhook_url", ""))
        
        symbols_config = load_yaml("local/config/symbols.yaml")
        self.symbols = symbols_config.get("symbols", [])
        self.total_capital = symbols_config.get("total_capital", 1000000)
        
        self.kline_cache: Dict[str, List[Dict[str, Any]]] = {}
    
    async def initialize(self):
        await self.db.init_tables()
        await self.state_manager.load_state()
        
        if not await self.client.health_check():
            logger.error("远程API连接失败")
            self.alert_service.alert_critical("API连接失败", "无法连接到远程QMT服务")
            return False
        
        remote_positions = await self.client.get_positions()
        await self.state_manager.sync_with_remote(remote_positions)
        
        logger.info("引擎初始化完成")
        return True
    
    async def run(self):
        if not await self.initialize():
            return
        
        self.running = True
        logger.info("策略引擎启动")
        
        while self.running:
            try:
                await self._process_cycle()
                await asyncio.sleep(self.config.get("poll_interval", 1))
            except Exception as e:
                logger.error(f"策略循环异常: {e}")
                self.alert_service.alert_warning("策略异常", str(e))
                await asyncio.sleep(20)
    
    async def stop(self):
        self.running = False
        await self.state_manager.checkpoint()
        await self.client.close()
        logger.info("策略引擎已停止")
    
    async def _process_cycle(self):
        for symbol_config in self.symbols:
            if not symbol_config.get("enabled", True):
                continue
            
            symbol = symbol_config["code"]
            await self._process_symbol(symbol, symbol_config)
    
    async def _process_symbol(self, symbol: str, config: Dict[str, Any]):
        quote = await self.client.get_quote(symbol)
        if not quote:
            return
        
        klines = await self.client.get_kline(symbol, "1d", 100)
        if not klines:
            return
        
        self.kline_cache[symbol] = klines
        
        price = quote.get("price", 0)
        position = self.state_manager.get_position(symbol)
        
        if position:
            await self._check_exit(symbol, price, klines, position, quote)
            await self._check_add_position(symbol, price, klines, position, quote, config)
        else:
            await self._check_entry(symbol, price, klines, quote, config)
    
    async def _check_entry(
        self,
        symbol: str,
        price: float,
        klines: List[Dict[str, Any]],
        quote: Dict[str, Any],
        config: Dict[str, Any]
    ):
        if not self.strategy.should_enter(price, klines, quote):
            return
        
        account = await self.client.get_account()
        if not account:
            return
        
        if not await self.risk_manager.check_total_position(account):
            return
        
        allocate_ratio = config.get("allocate_ratio", 0.1)
        capital = self.total_capital * allocate_ratio
        
        volume = self.strategy.calculate_position_size(capital, klines)
        if volume <= 0:
            return
        
        if not await self.risk_manager.check_position_limit(symbol, volume, price, account):
            return
        
        order_id = await self.client.place_order(
            symbol=symbol,
            direction="buy",
            price=price,
            volume=volume,
            order_type="limit"
        )
        
        if order_id:
            n_value = self.strategy.get_n_value(klines)
            stop_price = self.strategy.calculate_stop(price, klines)
            
            await self.state_manager.save_position(symbol, {
                "symbol": symbol,
                "direction": "buy",
                "volume": volume,
                "avg_cost": price,
                "current_price": price,
                "units": 1,
                "entry_price": price,
                "stop_price": stop_price,
                "n_value": n_value,
                "updated_at": datetime.now(),
            })
            
            await self.state_manager.record_trade(
                symbol, "open", price, volume, 0, "突破入场"
            )
            
            logger.info(f"开仓: {symbol} {volume}@{price}, 止损价: {stop_price:.2f}")
            self.risk_manager.reset_order_fail_count()
        else:
            if not self.risk_manager.record_order_fail():
                self.alert_service.alert_critical("下单失败", f"连续下单失败: {symbol}")
    
    async def _check_exit(
        self,
        symbol: str,
        price: float,
        klines: List[Dict[str, Any]],
        position: Dict[str, Any],
        quote: Dict[str, Any]
    ):
        if not self.strategy.should_exit(price, klines, position):
            return
        
        volume = position.get("volume", 0)
        if volume <= 0:
            return
        
        entry_price = position.get("entry_price", 0)
        avg_cost = position.get("avg_cost", 0)
        profit = (price - avg_cost) * volume
        
        order_id = await self.client.place_order(
            symbol=symbol,
            direction="sell",
            price=price,
            volume=volume,
            order_type="limit"
        )
        
        if order_id:
            reason = "止损" if price <= position.get("stop_price", 0) else "止盈"
            await self.state_manager.record_trade(
                symbol, "close", price, volume, profit, reason
            )
            await self.state_manager.remove_position(symbol)
            
            logger.info(f"平仓: {symbol} {volume}@{price}, 盈亏: {profit:.2f}")
    
    async def _check_add_position(
        self,
        symbol: str,
        price: float,
        klines: List[Dict[str, Any]],
        position: Dict[str, Any],
        quote: Dict[str, Any],
        config: Dict[str, Any]
    ):
        if not self.strategy.should_add_position(price, position):
            return
        
        if not self.strategy.can_add_position(position):
            return
        
        account = await self.client.get_account()
        if not account:
            return
        
        allocate_ratio = config.get("allocate_ratio", 0.1)
        capital = self.total_capital * allocate_ratio
        
        volume = self.strategy.calculate_position_size(capital, klines)
        if volume <= 0:
            return
        
        if not await self.risk_manager.check_position_limit(symbol, volume, price, account):
            return
        
        order_id = await self.client.place_order(
            symbol=symbol,
            direction="buy",
            price=price,
            volume=volume,
            order_type="limit"
        )
        
        if order_id:
            old_volume = position.get("volume", 0)
            old_cost = position.get("avg_cost", 0)
            new_volume = old_volume + volume
            new_avg_cost = (old_volume * old_cost + volume * price) / new_volume
            
            new_stop = self.strategy.update_stop_price(position, price)
            
            await self.state_manager.save_position(symbol, {
                "symbol": symbol,
                "direction": "buy",
                "volume": new_volume,
                "avg_cost": new_avg_cost,
                "current_price": price,
                "units": position.get("units", 1) + 1,
                "entry_price": position.get("entry_price"),
                "stop_price": min(position.get("stop_price", 0), new_stop),
                "n_value": position.get("n_value"),
                "updated_at": datetime.now(),
            })
            
            await self.state_manager.record_trade(
                symbol, "add", price, volume, 0, "加仓"
            )
            
            logger.info(f"加仓: {symbol} {volume}@{price}")


if __name__ == "__main__":
    engine = Engine()
    try:
        asyncio.run(engine.run())
    except KeyboardInterrupt:
        asyncio.run(engine.stop())
