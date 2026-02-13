from typing import List, Dict, Any, Optional
from remote.qmt.xtquant_wrapper import XtQuantWrapper


class MarketService:
    def __init__(self, qmt: XtQuantWrapper):
        self.qmt = qmt
    
    def get_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        return self.qmt.get_quote(symbol)
    
    def get_quotes(self, symbols: List[str]) -> Dict[str, Dict[str, Any]]:
        return self.qmt.get_quotes(symbols)
    
    def get_kline(
        self, 
        symbol: str, 
        period: str = "1d", 
        count: int = 100
    ) -> List[Dict[str, Any]]:
        return self.qmt.get_kline(symbol, period, count)
    
    def is_limit_up(self, quote: Dict[str, Any]) -> bool:
        if not quote:
            return False
        symbol = quote.get("symbol", "")
        price = quote.get("price", 0)
        prev_close = quote.get("open", 0)
        
        if prev_close <= 0:
            return False
        
        limit_ratio = 0.2 if symbol.startswith(("30", "68")) else 0.1
        limit_price = prev_close * (1 + limit_ratio)
        return price >= limit_price * 0.998
    
    def is_limit_down(self, quote: Dict[str, Any]) -> bool:
        if not quote:
            return False
        symbol = quote.get("symbol", "")
        price = quote.get("price", 0)
        prev_close = quote.get("open", 0)
        
        if prev_close <= 0:
            return False
        
        limit_ratio = 0.2 if symbol.startswith(("30", "68")) else 0.1
        limit_price = prev_close * (1 - limit_ratio)
        return price <= limit_price * 1.002
