from typing import Optional, Dict, Any, List
from datetime import datetime
import uuid
from remote.qmt.xtquant_wrapper import XtQuantWrapper
from shared.database import Database


class TradeService:
    def __init__(self, qmt: XtQuantWrapper, db: Database):
        self.qmt = qmt
        self.db = db
    
    async def place_order(
        self,
        symbol: str,
        direction: str,
        price: float,
        volume: int,
        order_type: str = "limit"
    ) -> Optional[str]:
        order_id = self.qmt.place_order(symbol, direction, price, volume, order_type)
        if order_id:
            await self.db.save_order({
                "order_id": order_id,
                "symbol": symbol,
                "direction": direction,
                "price": price,
                "volume": volume,
                "filled_volume": 0,
                "status": "submitted",
                "order_type": order_type,
            })
        return order_id
    
    async def cancel_order(self, order_id: str) -> bool:
        success = self.qmt.cancel_order(order_id)
        if success:
            await self.db.save_order({
                "order_id": order_id,
                "status": "cancelled",
            })
        return success
    
    async def query_orders(self) -> List[Dict[str, Any]]:
        return self.qmt.query_orders()
    
    async def sync_orders(self):
        orders = self.qmt.query_orders()
        for order in orders:
            await self.db.save_order(order)
