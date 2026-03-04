from typing import List, Optional, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class XtQuantWrapper:
    def __init__(self, account_id: str = "", mini_qmt_path: str = ""):
        from xtquant.xttype import StockAccount
        self.account_id = StockAccount(account_id)
        self.mini_qmt_path = mini_qmt_path
        self.xt = None
        self.xt_trader = None
        self.xt_quote = None
        self._connected = False
    
    def connect(self) -> bool:
        try:
            from xtquant import xtconstant
            from xtquant.xttrader import XtQuantTrader, XtQuantTraderCallback
            from xtquant.xttype import StockAccount
            from xtquant import xtdata
            
            if self.mini_qmt_path:
                self.xt_trader = XtQuantTrader(self.mini_qmt_path, 123456)
                self.xt_trader.connect()
            
            self.xt_quote = xtdata
            self._connected = True
            logger.info("XtQuant连接成功")
            return True
        except Exception as e:
            logger.error(f"XtQuant连接失败: {e}")
            self._connected = False
            return False
    
    def disconnect(self):
        if self.xt_trader:
            self.xt_trader.disconnect()
        self._connected = False
        logger.info("XtQuant已断开")
    
    def is_connected(self) -> bool:
        return self._connected
    
    def get_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        if not self._connected:
            return None
        try:
            symbol_with_market = self._add_market_suffix(symbol)
            quote = self.xt_quote.get_full_tick([symbol_with_market])
            if quote and symbol_with_market in quote:
                tick = quote[symbol_with_market]
                return {
                    "symbol": symbol,
                    "price": tick.get("lastPrice", 0),
                    "open": tick.get("open", 0),
                    "high": tick.get("high", 0),
                    "low": tick.get("low", 0),
                    "volume": tick.get("volume", 0),
                    "amount": tick.get("amount", 0),
                    "bid_prices": tick.get("bidPrice", []),
                    "ask_prices": tick.get("askPrice", []),
                    "timestamp": tick.get("time", 0) // 1000,
                }
        except Exception as e:
            logger.error(f"获取行情失败 {symbol}: {e}")
        return None
    
    def get_quotes(self, symbols: List[str]) -> Dict[str, Dict[str, Any]]:
        if not self._connected:
            return {}
        result = {}
        try:
            symbols_with_market = [self._add_market_suffix(s) for s in symbols]
            quotes = self.xt_quote.get_full_tick(symbols_with_market)
            for symbol_with_market, tick in (quotes or {}).items():
                original_symbol = symbol_with_market.split(".")[0]
                result[original_symbol] = {
                    "symbol": original_symbol,
                    "price": tick.get("lastPrice", 0),
                    "open": tick.get("open", 0),
                    "high": tick.get("high", 0),
                    "low": tick.get("low", 0),
                    "volume": tick.get("volume", 0),
                    "amount": tick.get("amount", 0),
                    "bid_prices": tick.get("bidPrice", []),
                    "ask_prices": tick.get("askPrice", []),
                    "timestamp": tick.get("time", 0) // 1000,
                }
        except Exception as e:
            logger.error(f"批量获取行情失败: {e}")
        return result
    
    def get_kline(
        self, 
        symbol: str, 
        period: str = "1d", 
        count: int = 100
    ) -> List[Dict[str, Any]]:
        if not self._connected:
            return []
        try:
            symbol = self._add_market_suffix(symbol)
            # self.xt_quote.download_history_data(symbol, period=period, start_time="20240101")
            klines = self.xt_quote.get_market_data_ex(
                field_list=[],
                stock_list=[symbol],
                period=period,
                dividend_type="front",
                count=count
            )
            result = []
            if symbol in klines:
                for ts, row in klines[symbol].iterrows():
                    result.append({
                        "symbol": symbol,
                        "open": row.get("open", 0),
                        "high": row.get("high", 0),
                        "low": row.get("low", 0),
                        "close": row.get("close", 0),
                        "volume": row.get("volume", 0),
                        "timestamp": int(ts),
                    })
            return result
        except Exception as e:
            logger.error(f"获取K线失败 {symbol}: {e}")
            return []
    
    def place_order(
        self,
        symbol: str,
        direction: str,
        price: float,
        volume: int,
        order_type: str = "limit"
    ) -> Optional[str]:
        if not self._connected or not self.xt_trader:
            return None
        try:
            from xtquant import xtconstant
            
            order_type_const = (
                xtconstant.STOCK_LIMIT if order_type == "limit" 
                else xtconstant.STOCK_MARKET
            )
            direction_const = (
                xtconstant.STOCK_BUY if direction == "buy" 
                else xtconstant.STOCK_SELL
            )
            
            order_id = self.xt_trader.order_stock(
                self.account_id,
                direction_const,
                symbol,
                order_type_const,
                volume,
                price if order_type == "limit" else 0
            )
            logger.info(f"下单成功: {symbol} {direction} {volume}@{price}, order_id={order_id}")
            return str(order_id)
        except Exception as e:
            logger.error(f"下单失败: {e}")
            return None
    
    def cancel_order(self, order_id: str) -> bool:
        if not self._connected or not self.xt_trader:
            return False
        try:
            self.xt_trader.cancel_order(self.account_id, int(order_id))
            logger.info(f"撤单成功: {order_id}")
            return True
        except Exception as e:
            logger.error(f"撤单失败: {e}")
            return False
    
    def query_orders(self) -> List[Dict[str, Any]]:
        if not self._connected or not self.xt_trader:
            return []
        try:
            orders = self.xt_trader.query_stock_orders(self.account_id)
            result = []
            for order in orders:
                result.append({
                    "order_id": str(order.order_id),
                    "symbol": order.stock_code,
                    "direction": "buy" if order.order_type == 23 else "sell",
                    "price": order.price,
                    "volume": order.order_volume,
                    "filled_volume": order.traded_volume,
                    "status": self._map_order_status(order.order_status),
                    "order_type": "limit" if order.order_type == 21 else "market",
                    "created_at": datetime.fromtimestamp(order.order_time / 1000),
                    "updated_at": datetime.now(),
                })
            return result
        except Exception as e:
            logger.error(f"查询订单失败: {e}")
            return []
    
    def query_positions(self) -> List[Dict[str, Any]]:
        if not self._connected or not self.xt_trader:
            return []
        try:
            positions = self.xt_trader.query_stock_positions(self.account_id)
            result = []
            for pos in positions:
                result.append({
                    "symbol": pos.stock_code,
                    "direction": "buy",
                    "volume": pos.volume,
                    "avg_cost": pos.open_price,
                    "current_price": pos.market_value / pos.volume if pos.volume > 0 else 0,
                    "units": 1,
                    "entry_price": pos.open_price,
                    "stop_price": 0,
                    "n_value": 0,
                    "updated_at": datetime.now(),
                })
            return result
        except Exception as e:
            logger.error(f"查询持仓失败: {e}")
            return []
    
    def query_account(self) -> Optional[Dict[str, Any]]:
        if not self._connected or not self.xt_trader:
            return None
        try:
            account = self.xt_trader.query_stock_asset(self.account_id)
            return {
                "total_asset": account.total_asset,
                "available": account.cash,
                "market_value": account.market_value,
                "profit_today": 0,
            }
        except Exception as e:
            logger.error(f"查询账户失败: {e}")
            return None
    
    def _map_order_status(self, status: int) -> str:
        from xtquant import xtconstant
        status_map = {
            xtconstant.ORDER_SUBMITTED: "submitted",
            xtconstant.ORDER_PARTIAL: "partial",
            xtconstant.ORDER_FILLED: "filled",
            xtconstant.ORDER_CANCELLED: "cancelled",
            xtconstant.ORDER_REJECTED: "rejected",
        }
        return status_map.get(status, "unknown")
    
    def _add_market_suffix(self, symbol: str) -> str:
        if "." in symbol:
            return symbol
        
        if symbol.startswith(("6", "9")):
            return f"{symbol}.SH"
        elif symbol.startswith(("0", "3", "8")):
            return f"{symbol}.SZ"
        else:
            return symbol
