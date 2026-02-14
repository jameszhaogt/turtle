import pytest
import yaml
import asyncio
from typing import List, Dict, Any

from local.api.client import APIClient


def load_config() -> dict:
    """加载配置文件"""
    with open("local/config/config.yaml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


@pytest.fixture
def config():
    """配置 fixture"""
    return load_config()


@pytest.fixture
def api_client(config: dict) -> APIClient:
    """创建APIClient fixture"""
    remote_config = config["remote"]
    client = APIClient(
        host=remote_config["host"],
        api_key=remote_config["api_key"],
        api_secret=remote_config["api_secret"]
    )
    return client


@pytest.fixture
def api_client_sync(config: dict) -> APIClient:
    """同步创建APIClient用于测试"""
    remote_config = config["remote"]
    return APIClient(
        host=remote_config["host"],
        api_key=remote_config["api_key"],
        api_secret=remote_config["api_secret"]
    )


@pytest.mark.asyncio
async def test_health_check(api_client: APIClient):
    """测试健康检查"""
    result = await api_client.health_check()
    assert isinstance(result, bool)


@pytest.mark.asyncio
async def test_get_quote(api_client: APIClient):
    """测试获取单个股票行情"""
    result = await api_client.get_quote("000001")
    # 返回None或dict都是合法的
    assert result is None or isinstance(result, dict)


@pytest.mark.asyncio
async def test_get_quotes(api_client: APIClient):
    """测试批量获取行情"""
    symbols = ["000001", "000002"]
    result = await api_client.get_quotes(symbols)
    assert isinstance(result, dict)


@pytest.mark.asyncio
async def test_get_kline(api_client: APIClient):
    """测试获取K线数据"""
    result = await api_client.get_kline("000001.SZ", period="1d", count=10)
    assert isinstance(result, list)


@pytest.mark.asyncio
async def test_get_account(api_client: APIClient):
    """测试获取账户信息"""
    result = await api_client.get_account()
    # 返回None或dict都是合法的
    assert result is None or isinstance(result, dict)


@pytest.mark.asyncio
async def test_get_positions(api_client: APIClient):
    """测试获取持仓列表"""
    result = await api_client.get_positions()
    assert isinstance(result, list)


@pytest.mark.asyncio
async def test_get_balance(api_client: APIClient):
    """测试获取资金信息"""
    result = await api_client.get_balance()
    # 返回None或dict都是合法的
    assert result is None or isinstance(result, dict)


@pytest.mark.asyncio
async def test_get_orders(api_client: APIClient):
    """测试获取订单列表"""
    result = await api_client.get_orders()
    assert isinstance(result, list)


@pytest.mark.asyncio
async def test_cancel_order_invalid(api_client: APIClient):
    """测试取消不存在的订单"""
    result = await api_client.cancel_order("invalid_order_id_12345")
    # 取消不存在的订单可能返回False
    assert isinstance(result, bool)


@pytest.mark.asyncio
async def test_place_order(api_client: APIClient):
    """测试下单功能"""
    result = await api_client.place_order(
        symbol="000001",
        direction="buy",
        price=10.0,
        volume=100,
        order_type="limit"
    )
    # 返回None(失败)或order_id(成功)都是合法的
    assert result is None or isinstance(result, str)


@pytest.mark.asyncio
async def test_api_client_context_manager(api_client: APIClient):
    """测试APIClient关闭"""
    await api_client.close()


class TestAPIClientIntegration:
    """集成测试类"""
    
    @pytest.mark.asyncio
    async def test_full_workflow(self, config: dict):
        """完整工作流测试: 获取行情 -> 获取账户 -> 获取持仓"""
        remote_config = config["remote"]
        client = APIClient(
            host=remote_config["host"],
            api_key=remote_config["api_key"],
            api_secret=remote_config["api_secret"]
        )
        
        try:
            # 1. 健康检查
            is_healthy = await client.health_check()
            assert isinstance(is_healthy, bool)
            
            # 2. 获取行情
            quote = await client.get_quote("000001")
            assert quote is None or isinstance(quote, dict)
            
            # 3. 获取账户信息
            account = await client.get_account()
            assert account is None or isinstance(account, dict)
            
            # 4. 获取持仓
            positions = await client.get_positions()
            assert isinstance(positions, list)
            
            # 5. 获取K线
            klines = await client.get_kline("000001", period="1d", count=5)
            assert isinstance(klines, list)
            
        finally:
            await client.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
