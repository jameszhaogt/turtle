import time
import hashlib
import hmac
from typing import Optional
from fastapi import Request, HTTPException
from fastapi.security import HTTPBasicCredentials
import logging

logger = logging.getLogger(__name__)


class AuthMiddleware:
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.request_cache = set()
        self.cache_timeout = 300
    
    def verify_signature(
        self, 
        api_key: str, 
        timestamp: str, 
        signature: str,
        request_id: str
    ) -> bool:
        if api_key != self.api_key:
            return False
        
        try:
            ts = int(timestamp)
            if abs(time.time() - ts) > 300:
                logger.warning("请求时间戳过期")
                return False
        except ValueError:
            return False
        
        if request_id in self.request_cache:
            logger.warning("重复请求")
            return False
        
        message = f"{api_key}{timestamp}{self.api_secret}"
        expected_signature = hmac.new(
            self.api_secret.encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()
        
        if not hmac.compare_digest(signature, expected_signature):
            logger.warning("签名验证失败")
            return False
        
        self.request_cache.add(request_id)
        self._clean_cache()
        return True
    
    def _clean_cache(self):
        if len(self.request_cache) > 1000:
            self.request_cache.clear()
    
    async def __call__(self, request: Request):
        if request.url.path in ["/health", "/docs", "/openapi.json"]:
            return
        
        api_key = request.headers.get("X-API-Key")
        timestamp = request.headers.get("X-Timestamp")
        signature = request.headers.get("X-Signature")
        request_id = request.headers.get("X-Request-ID")
        
        if not all([api_key, timestamp, signature, request_id]):
            raise HTTPException(status_code=401, detail="缺少认证信息")
        
        if not self.verify_signature(api_key, timestamp, signature, request_id):
            raise HTTPException(status_code=401, detail="认证失败")
