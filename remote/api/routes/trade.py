from fastapi import APIRouter, Depends, Request
from typing import Optional
from pydantic import BaseModel
from remote.services.trade_service import TradeService


router = APIRouter(prefix="/trade", tags=["trade"])


class OrderRequest(BaseModel):
    symbol: str
    direction: str
    price: float
    volume: int
    order_type: str = "limit"


class OrderResponse(BaseModel):
    code: int = 0
    data: Optional[dict] = None
    message: str = ""


class OrdersResponse(BaseModel):
    code: int = 0
    data: list = []
    message: str = ""


def get_trade_service(request: Request) -> TradeService:
    return request.app.state.trade_service


@router.post("/order", response_model=OrderResponse)
async def place_order(
    order: OrderRequest,
    trade_service: TradeService = Depends(get_trade_service)
):
    order_id = await trade_service.place_order(
        order.symbol,
        order.direction,
        order.price,
        order.volume,
        order.order_type
    )
    if order_id:
        return OrderResponse(data={"order_id": order_id, "status": "submitted"})
    return OrderResponse(code=1, message="下单失败")


@router.post("/cancel/{order_id}", response_model=OrderResponse)
async def cancel_order(
    order_id: str,
    trade_service: TradeService = Depends(get_trade_service)
):
    success = await trade_service.cancel_order(order_id)
    if success:
        return OrderResponse(data={"order_id": order_id, "status": "cancelled"})
    return OrderResponse(code=1, message="撤单失败")


@router.get("/orders", response_model=OrdersResponse)
async def query_orders(
    trade_service: TradeService = Depends(get_trade_service)
):
    orders = await trade_service.query_orders()
    return OrdersResponse(data=orders)
