from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from shared.database import Database
from shared.models import Position, Order, TradeLog

logger = logging.getLogger(__name__)


class StateManager:
    def __init__(self, db: Database):
        self.db = db
        self.positions: Dict[str, Dict[str, Any]] = {}
        self.pending_orders: Dict[str, Dict[str, Any]] = {}
    
    async def load_state(self):
        positions = await self.db.load_positions()
        for pos in positions:
            self.positions[pos["symbol"]] = pos
        logger.info(f"加载持仓状态: {len(self.positions)}个")
    
    async def save_position(self, symbol: str, position: Dict[str, Any]):
        self.positions[symbol] = position
        await self.db.save_position(position)
    
    async def remove_position(self, symbol: str):
        if symbol in self.positions:
            del self.positions[symbol]
        await self.db.delete_position(symbol)
    
    def get_position(self, symbol: str) -> Optional[Dict[str, Any]]:
        return self.positions.get(symbol)
    
    def get_all_positions(self) -> Dict[str, Dict[str, Any]]:
        return self.positions
    
    async def save_order(self, order: Dict[str, Any]):
        await self.db.save_order(order)
    
    async def record_trade(
        self,
        symbol: str,
        action: str,
        price: float,
        volume: int,
        profit: float = 0,
        reason: str = ""
    ):
        await self.db.save_trade_log({
            "symbol": symbol,
            "action": action,
            "price": price,
            "volume": volume,
            "profit": profit,
            "reason": reason,
        })
        logger.info(f"交易记录: {symbol} {action} {volume}@{price}")
    
    async def checkpoint(self):
        for symbol, position in self.positions.items():
            await self.db.save_position(position)
        logger.info("状态检查点已保存")
    
    async def sync_with_remote(self, remote_positions: List[Dict[str, Any]]):
        remote_symbols = {p["symbol"] for p in remote_positions}
        local_symbols = set(self.positions.keys())
        
        for symbol in local_symbols - remote_symbols:
            logger.warning(f"本地持仓{symbol}在远程不存在，已清除")
            await self.remove_position(symbol)
        
        for pos in remote_positions:
            symbol = pos["symbol"]
            if symbol not in self.positions:
                logger.info(f"发现远程持仓{symbol}，同步到本地")
                await self.save_position(symbol, pos)
