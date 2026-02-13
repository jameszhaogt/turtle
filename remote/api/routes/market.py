from fastapi import APIRouter, Depends, Request
from typing import List, Optional
from pydantic import BaseModel
from remote.services.market_service import MarketService
from remote.qmt.xtquant_wrapper import XtQuantWrapper


router = APIRouter(prefix="/market", tags=["market"])


class QuoteResponse(BaseModel):
    code: int = 0
    data: Optional[dict] = None
    message: str = ""


class QuotesResponse(BaseModel):
    code: int = 0
    data: dict = {}
    message: str = ""


class KlineResponse(BaseModel):
    code: int = 0
    data: List[dict] = []
    message: str = ""


def get_market_service(request: Request) -> MarketService:
    return request.app.state.market_service


@router.get("/quote/{symbol}", response_model=QuoteResponse)
async def get_quote(
    symbol: str,
    market_service: MarketService = Depends(get_market_service)
):
    quote = market_service.get_quote(symbol)
    if quote:
        return QuoteResponse(data=quote)
    return QuoteResponse(code=1, message="获取行情失败")


@router.get("/quotes", response_model=QuotesResponse)
async def get_quotes(
    symbols: str,
    market_service: MarketService = Depends(get_market_service)
):
    symbol_list = symbols.split(",")
    quotes = market_service.get_quotes(symbol_list)
    return QuotesResponse(data=quotes)


@router.get("/kline/{symbol}", response_model=KlineResponse)
async def get_kline(
    symbol: str,
    period: str = "1d",
    count: int = 100,
    market_service: MarketService = Depends(get_market_service)
):
    klines = market_service.get_kline(symbol, period, count)
    return KlineResponse(data=klines)
