import yaml
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from remote.qmt.xtquant_wrapper import XtQuantWrapper
from remote.services.market_service import MarketService
from remote.services.trade_service import TradeService
from remote.services.account_service import AccountService
from remote.api.middleware.auth import AuthMiddleware
from remote.api.routes import market, trade, account
from shared.database import Database

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger(__name__)


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


@asynccontextmanager
async def lifespan(app: FastAPI):
    config = load_config("remote/config/server.yaml")
    
    db = Database(config["database"]["path"])
    await db.init_tables()
    
    qmt = XtQuantWrapper(
        account_id=config["qmt"]["account_id"],
        mini_qmt_path=config["qmt"]["mini_qmt_path"]
    )
    qmt.connect()
    
    app.state.db = db
    app.state.qmt = qmt
    app.state.market_service = MarketService(qmt)
    app.state.trade_service = TradeService(qmt, db)
    app.state.account_service = AccountService(qmt, db)
    app.state.auth = AuthMiddleware(
        config["api"]["key"],
        config["api"]["secret"]
    )
    
    logger.info("QMT服务启动成功")
    
    yield
    
    qmt.disconnect()
    logger.info("QMT服务已关闭")


app = FastAPI(
    title="QMT Trading API",
    description="量化交易API服务",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(market.router)
app.include_router(trade.router)
app.include_router(account.router)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/system/status")
async def system_status(request: Request):
    qmt = request.app.state.qmt
    return {
        "qmt_connected": qmt.is_connected(),
        "api_version": "1.0.0"
    }


@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    if request.url.path in ["/health", "/docs", "/openapi.json", "/system/status"]:
        return await call_next(request)
    
    auth = request.app.state.auth
    try:
        await auth(request)
    except Exception as e:
        from fastapi.responses import JSONResponse
        return JSONResponse(
            status_code=401,
            content={"code": 401, "message": str(e)}
        )
    
    return await call_next(request)


if __name__ == "__main__":
    import uvicorn
    config = load_config("remote/config/server.yaml")
    uvicorn.run(
        "remote.api.server:app",
        host=config["server"]["host"],
        port=config["server"]["port"],
        reload=True
    )
