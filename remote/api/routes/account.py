from fastapi import APIRouter, Depends, Request
from typing import Optional
from pydantic import BaseModel
from remote.services.account_service import AccountService


router = APIRouter(prefix="/account", tags=["account"])


class AccountResponse(BaseModel):
    code: int = 0
    data: Optional[dict] = None
    message: str = ""


class PositionsResponse(BaseModel):
    code: int = 0
    data: list = []
    message: str = ""


def get_account_service(request: Request) -> AccountService:
    return request.app.state.account_service


@router.get("/info", response_model=AccountResponse)
async def get_account(
    account_service: AccountService = Depends(get_account_service)
):
    account = account_service.get_account()
    if account:
        return AccountResponse(data=account)
    return AccountResponse(code=1, message="获取账户信息失败")


@router.get("/balance", response_model=AccountResponse)
async def get_balance(
    account_service: AccountService = Depends(get_account_service)
):
    account = account_service.get_account()
    if account:
        return AccountResponse(data={
            "total_asset": account["total_asset"],
            "available": account["available"],
            "market_value": account["market_value"],
        })
    return AccountResponse(code=1, message="获取资金信息失败")


@router.get("/positions", response_model=PositionsResponse)
async def get_positions(
    account_service: AccountService = Depends(get_account_service)
):
    positions = account_service.get_positions()
    return PositionsResponse(data=positions)
