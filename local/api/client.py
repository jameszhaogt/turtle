import time
import hashlib
import hmac
import uuid
from typing import Optional, Dict, Any, List
import httpx
import logging

from shared.constants import API_TIMEOUT

logger = logging.getLogger(__name__)


class APIClient:
    def __init__(self, host: str, api_key: str, api_secret: str):
        self.host = host.rstrip("/")
        self.api_key = api_key
        self.api_secret = api_secret
        self.client = httpx.AsyncClient(timeout=API_TIMEOUT)
    
    def _generate_headers(self) -> Dict[str, str]:
        timestamp = str(int(time.time()))
        request_id = str(uuid.uuid4())
        message = f"{self.api_key}{timestamp}{self.api_secret}"
        signature = hmac.new(
            self.api_secret.encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return {
            "X-API-Key": self.api_key,
            "X-Timestamp": timestamp,
            "X-Signature": signature,
            "X-Request-ID": request_id,
            "Content-Type": "application/json"
        }
    
    async def _request(
        self, 
        method: str, 
        path: str, 
        data: Optional[dict] = None,
        params: Optional[dict] = None
    ) -> Dict[str, Any]:
        url = f"{self.host}{path}"
        headers = self._generate_headers()
        
        try:
            if method == "GET":
                response = await self.client.get(url, headers=headers, params=params)
            elif method == "POST":
                response = await self.client.post(url, headers=headers, json=data)
            else:
                raise ValueError(f"不支持的方法: {method}")
            
            response.raise_for_status()
            logger.info(f"API请求成功: {method} {url} {response.status_code} {response.json()}")
            return response.json()
        except httpx.HTTPError as e:
            logger.error(f"API请求失败: {e}")
            return {"code": -1, "message": str(e)}
    
    async def get_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        result = await self._request("GET", f"/market/quote/{symbol}")
        return result.get("data") if result.get("code") == 0 else None
    
    async def get_quotes(self, symbols: List[str]) -> Dict[str, Dict[str, Any]]:
        result = await self._request(
            "GET", 
            "/market/quotes",
            params={"symbols": ",".join(symbols)}
        )
        return result.get("data", {})
    
    async def get_kline(
        self, 
        symbol: str, 
        period: str = "1d",
        count: int = 100
    ) -> List[Dict[str, Any]]:
        result = await self._request(
            "GET",
            f"/market/kline/{symbol}",
            params={"period": period, "count": count}
        )
        return result.get("data", [])
    
    async def place_order(
        self,
        symbol: str,
        direction: str,
        price: float,
        volume: int,
        order_type: str = "limit"
    ) -> Optional[str]:
        result = await self._request("POST", "/trade/order", data={
            "symbol": symbol,
            "direction": direction,
            "price": price,
            "volume": volume,
            "order_type": order_type
        })
        if result.get("code") == 0 and result.get("data"):
            return result["data"].get("order_id")
        return None
    
    async def cancel_order(self, order_id: str) -> bool:
        result = await self._request("POST", f"/trade/cancel/{order_id}")
        return result.get("code") == 0
    
    async def get_orders(self) -> List[Dict[str, Any]]:
        result = await self._request("GET", "/trade/orders")
        return result.get("data", [])
    
    async def get_account(self) -> Optional[Dict[str, Any]]:
        result = await self._request("GET", "/account/info")
        return result.get("data") if result.get("code") == 0 else None
    
    async def get_positions(self) -> List[Dict[str, Any]]:
        result = await self._request("GET", "/account/positions")
        return result.get("data", [])
    
    async def get_balance(self) -> Optional[Dict[str, Any]]:
        result = await self._request("GET", "/account/balance")
        return result.get("data") if result.get("code") == 0 else None
    
    async def health_check(self) -> bool:
        try:
            response = await self.client.get(f"{self.host}/health")
            return response.status_code == 200
        except:
            return False
    
    async def close(self):
        await self.client.aclose()
