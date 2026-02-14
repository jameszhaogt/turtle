import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from local.api.client import APIClient


@pytest.fixture
def client():
    return APIClient(host="https://api.example.com", api_key="test_key", api_secret="test_secret")


@pytest.fixture
def mock_response():
    def _create_response(status_code=200, json_data=None):
        response = MagicMock()
        response.status_code = status_code
        response.json.return_value = json_data or {}
        response.raise_for_status = MagicMock()
        return response
    return _create_response


class TestAPIClientInit:
    def test_init(self, client):
        assert client.host == "https://api.example.com"
        assert client.api_key == "test_key"
        assert client.api_secret == "test_secret"


class TestGenerateHeaders:
    def test_headers_generation(self, client):
        headers = client._generate_headers()
        
        assert "X-API-Key" in headers
        assert "X-Timestamp" in headers
        assert "X-Signature" in headers
        assert "X-Request-ID" in headers
        assert headers["X-API-Key"] == "test_key"
        assert headers["Content-Type"] == "application/json"


class TestRequest:
    @pytest.mark.asyncio
    async def test_get_request_success(self, client, mock_response):
        mock_resp = mock_response(200, {"code": 0, "data": {"price": 100}})
        client.client.get = AsyncMock(return_value=mock_resp)
        
        result = await client._request("GET", "/test")
        
        assert result == {"code": 0, "data": {"price": 100}}
        client.client.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_post_request_success(self, client, mock_response):
        mock_resp = mock_response(200, {"code": 0, "data": {"order_id": "123"}})
        client.client.post = AsyncMock(return_value=mock_resp)
        
        result = await client._request("POST", "/test", data={"key": "value"})
        
        assert result == {"code": 0, "data": {"order_id": "123"}}

    @pytest.mark.asyncio
    async def test_invalid_method(self, client):
        with pytest.raises(ValueError, match="不支持的方法"):
            await client._request("PUT", "/test")

    @pytest.mark.asyncio
    async def test_http_error(self, client, mock_response):
        import httpx
        mock_resp = mock_response(500)
        mock_resp.raise_for_status.side_effect = httpx.HTTPStatusError(
            "Server Error", request=MagicMock(), response=mock_resp
        )
        client.client.get = AsyncMock(return_value=mock_resp)
        
        result = await client._request("GET", "/test")
        
        assert result == {"code": -1, "message": "Server Error"}


class TestGetQuote:
    @pytest.mark.asyncio
    async def test_get_quote_success(self, client, mock_response):
        mock_resp = mock_response(200, {"code": 0, "data": {"price": 100}})
        client.client.get = AsyncMock(return_value=mock_resp)
        
        result = await client.get_quote("BTCUSDT")
        
        assert result == {"price": 100}

    @pytest.mark.asyncio
    async def test_get_quote_failure(self, client, mock_response):
        mock_resp = mock_response(200, {"code": -1, "message": "Error"})
        client.client.get = AsyncMock(return_value=mock_resp)
        
        result = await client.get_quote("BTCUSDT")
        
        assert result is None


class TestGetQuotes:
    @pytest.mark.asyncio
    async def test_get_quotes_success(self, client, mock_response):
        mock_resp = mock_response(200, {
            "code": 0,
            "data": {
                "BTCUSDT": {"price": 100},
                "ETHUSDT": {"price": 50}
            }
        })
        client.client.get = AsyncMock(return_value=mock_resp)
        
        result = await client.get_quotes(["BTCUSDT", "ETHUSDT"])
        
        assert result == {"BTCUSDT": {"price": 100}, "ETHUSDT": {"price": 50}}


class TestGetKline:
    @pytest.mark.asyncio
    async def test_get_kline_success(self, client, mock_response):
        kline_data = [{"time": 1, "open": 100, "high": 110, "low": 90, "close": 105}]
        mock_resp = mock_response(200, {"code": 0, "data": kline_data})
        client.client.get = AsyncMock(return_value=mock_resp)
        
        result = await client.get_kline("BTCUSDT", "1h", 100)
        
        assert result == kline_data


class TestPlaceOrder:
    @pytest.mark.asyncio
    async def test_place_order_success(self, client, mock_response):
        mock_resp = mock_response(200, {"code": 0, "data": {"order_id": "order_123"}})
        client.client.post = AsyncMock(return_value=mock_resp)
        
        result = await client.place_order("BTCUSDT", "buy", 100.0, 1)
        
        assert result == "order_123"

    @pytest.mark.asyncio
    async def test_place_order_failure(self, client, mock_response):
        mock_resp = mock_response(200, {"code": -1, "message": "Insufficient balance"})
        client.client.post = AsyncMock(return_value=mock_resp)
        
        result = await client.place_order("BTCUSDT", "buy", 100.0, 1)
        
        assert result is None


class TestCancelOrder:
    @pytest.mark.asyncio
    async def test_cancel_order_success(self, client, mock_response):
        mock_resp = mock_response(200, {"code": 0})
        client.client.post = AsyncMock(return_value=mock_resp)
        
        result = await client.cancel_order("order_123")
        
        assert result is True

    @pytest.mark.asyncio
    async def test_cancel_order_failure(self, client, mock_response):
        mock_resp = mock_response(200, {"code": -1})
        client.client.post = AsyncMock(return_value=mock_resp)
        
        result = await client.cancel_order("order_123")
        
        assert result is False


class TestGetOrders:
    @pytest.mark.asyncio
    async def test_get_orders(self, client, mock_response):
        orders = [{"order_id": "1"}, {"order_id": "2"}]
        mock_resp = mock_response(200, {"code": 0, "data": orders})
        client.client.get = AsyncMock(return_value=mock_resp)
        
        result = await client.get_orders()
        
        assert result == orders


class TestGetAccount:
    @pytest.mark.asyncio
    async def test_get_account_success(self, client, mock_response):
        account = {"balance": 10000, "margin": 1000}
        mock_resp = mock_response(200, {"code": 0, "data": account})
        client.client.get = AsyncMock(return_value=mock_resp)
        
        result = await client.get_account()
        
        assert result == account

    @pytest.mark.asyncio
    async def test_get_account_failure(self, client, mock_response):
        mock_resp = mock_response(200, {"code": -1})
        client.client.get = AsyncMock(return_value=mock_resp)
        
        result = await client.get_account()
        
        assert result is None


class TestGetPositions:
    @pytest.mark.asyncio
    async def test_get_positions(self, client, mock_response):
        positions = [{"symbol": "BTCUSDT", "volume": 1}]
        mock_resp = mock_response(200, {"code": 0, "data": positions})
        client.client.get = AsyncMock(return_value=mock_resp)
        
        result = await client.get_positions()
        
        assert result == positions


class TestGetBalance:
    @pytest.mark.asyncio
    async def test_get_balance_success(self, client, mock_response):
        balance = {"available": 9000, "frozen": 1000}
        mock_resp = mock_response(200, {"code": 0, "data": balance})
        client.client.get = AsyncMock(return_value=mock_resp)
        
        result = await client.get_balance()
        
        assert result == balance


class TestHealthCheck:
    @pytest.mark.asyncio
    async def test_health_check_success(self, client, mock_response):
        mock_resp = mock_response(200)
        client.client.get = AsyncMock(return_value=mock_resp)
        
        result = await client.health_check()
        
        assert result is True

    @pytest.mark.asyncio
    async def test_health_check_failure(self, client):
        client.client.get = AsyncMock(side_effect=Exception("Connection failed"))
        
        result = await client.health_check()
        
        assert result is False


class TestClose:
    @pytest.mark.asyncio
    async def test_close(self, client):
        client.client.aclose = AsyncMock()
        
        await client.close()
        
        client.client.aclose.assert_called_once()
