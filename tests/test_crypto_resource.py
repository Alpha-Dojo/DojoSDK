from __future__ import annotations

import datetime
from typing import Any, Callable

import httpx
import pytest

from dojo.client.async_client import AsyncDojo
from dojo.client.sync import Dojo


def _payload_for(path: str) -> dict[str, Any]:
    base = {"bz_type": "um", "symbol": "BTCUSDT"}
    if path.endswith("/basic_info"):
        data = [
            {
                "exchange": "binance",
                "bz_type": "spot",
                "symbol": "BTCUSDT",
                "status": "TRADING",
                "json_info": {"baseAsset": "BTC"},
            }
        ]
    elif path.endswith("/ticker"):
        data = [
            {
                **base,
                "e_time": "2026-12-28T00:00:00",
                "last_price": 1.0,
                "last_vol": 2.0,
                "change": 0.1,
                "change_percent": 1.0,
                "open": 0.9,
                "high": 1.1,
                "low": 0.8,
                "vol": 100.0,
                "qty": 1000.0,
                "beg_time": "2026-12-27T00:00:00",
                "end_time": "2026-12-28T00:00:00",
            }
        ]
    elif path.endswith("/depth"):
        data = [
            {
                **base,
                "t_time": "2026-12-28T00:00:00",
                "bid_prices": "[1.0]",
                "bid_qtys": "[2.0]",
                "ask_prices": "[1.1]",
                "ask_qtys": "[3.0]",
            }
        ]
    elif path.endswith("/kline"):
        data = [
            {
                **base,
                "kline_t": "1m",
                "bar_beg_time": "2026-12-28T00:00:00",
                "bar_end_time": "2026-12-28T00:01:00",
                "open": 1.0,
                "high": 1.1,
                "low": 0.9,
                "close": 1.05,
                "vol": 10.0,
                "qty": 100.0,
                "cnt": 5,
                "vol_buy": 6.0,
                "qty_buy": 60.0,
                "is_closed": 1,
            }
        ]
    elif path.endswith("/mark_price"):
        data = [
            {
                **base,
                "e_time": "2026-12-28T00:00:00",
                "mark_price": 1.0,
                "index_price": 1.01,
                "funding_rate": 0.0001,
                "next_funding_time": "2026-12-28T08:00:00",
            }
        ]
    elif path.endswith("/funding_rate"):
        data = [
            {
                **base,
                "funding_time": "2026-12-28T00:00:00",
                "funding_rate": 0.0001,
                "mark_price": 1.0,
            }
        ]
    else:
        data = [
            {
                **base,
                "long_short_ratio": 1.5,
                "long_position": 60.0,
                "short_position": 40.0,
                "net_positon": 20.0,
                "ts_datetime": "2026-12-28T00:00:00",
            }
        ]
    return {"total_num": len(data), "data": data}


TARGETS = (
    (
        "get_basic_info",
        "/api/qdata/v1/crypto/basic_info",
        {"exchange": "binance", "bz_type": "spot", "symbols": "BTCUSDT,ETHUSDT", "limit": 25},
        {
            "exchange": "binance",
            "bz_type": "spot",
            "symbols": "BTCUSDT,ETHUSDT",
            "limit": "25",
        },
    ),
    (
        "get_ticker",
        "/api/qdata/v1/crypto/ticker",
        {
            "exchange": "binance",
            "bz_type": "spot",
            "symbol": "BTCUSDT",
            "end_time": datetime.datetime(2026, 12, 28, 0, 0, 0),
            "limit": 5,
        },
        {
            "exchange": "binance",
            "bz_type": "spot",
            "symbol": "BTCUSDT",
            "end_time": "2026-12-28T00:00:00",
            "limit": "5",
        },
    ),
    (
        "get_depth",
        "/api/qdata/v1/crypto/depth",
        {"exchange": "binance", "bz_type": "spot", "symbol": "BTCUSDT", "limit": 5},
        {"exchange": "binance", "bz_type": "spot", "symbol": "BTCUSDT", "limit": "5"},
    ),
    (
        "get_kline",
        "/api/qdata/v1/crypto/kline",
        {
            "exchange": "binance",
            "bz_type": "spot",
            "symbol": "BTCUSDT",
            "kline_t": "1m",
            "start_time": "2026-12-28T00:00:00",
            "end_time": "2026-12-28T01:00:00",
            "limit": 60,
        },
        {
            "exchange": "binance",
            "bz_type": "spot",
            "symbol": "BTCUSDT",
            "kline_t": "1m",
            "start_time": "2026-12-28T00:00:00",
            "end_time": "2026-12-28T01:00:00",
            "limit": "60",
        },
    ),
    (
        "get_mark_price",
        "/api/qdata/v1/crypto/mark_price",
        {"exchange": "binance", "bz_type": "um", "symbol": "BTCUSDT", "limit": 5},
        {"exchange": "binance", "bz_type": "um", "symbol": "BTCUSDT", "limit": "5"},
    ),
    (
        "get_funding_rate",
        "/api/qdata/v1/crypto/funding_rate",
        {
            "exchange": "binance",
            "bz_type": "um",
            "symbol": "BTCUSDT",
            "start_time": "2026-12-28T00:00:00",
            "end_time": "2026-12-29T00:00:00",
            "limit": 20,
        },
        {
            "exchange": "binance",
            "bz_type": "um",
            "symbol": "BTCUSDT",
            "start_time": "2026-12-28T00:00:00",
            "end_time": "2026-12-29T00:00:00",
            "limit": "20",
        },
    ),
    (
        "get_top_longshort",
        "/api/qdata/v1/crypto/top_longshort",
        {
            "exchange": "binance",
            "bz_type": "um",
            "symbol": "BTCUSDT",
            "period": "1h",
            "end_time": "2026-12-28T00:00:00",
            "limit": 50,
        },
        {
            "exchange": "binance",
            "bz_type": "um",
            "symbol": "BTCUSDT",
            "period": "1h",
            "end_time": "2026-12-28T00:00:00",
            "limit": "50",
        },
    ),
)


def _handler(path: str, captured: list[httpx.Request]) -> Callable[[httpx.Request], httpx.Response]:
    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json={"message": "", "code": 0, "data": _payload_for(path)})

    return handler


@pytest.mark.parametrize(("method", "path", "kwargs", "expected_params"), TARGETS)
def test_sync_crypto_methods(monkeypatch, method: str, path: str, kwargs: dict, expected_params: dict) -> None:
    monkeypatch.setenv("DOJO_ONLINE", "true")
    captured: list[httpx.Request] = []
    http_client = httpx.Client(transport=httpx.MockTransport(_handler(path, captured)))
    client = Dojo(api_key="test", return_raw_data=False, http_client=http_client)
    try:
        response = getattr(client.crypto, method)(**kwargs)
    finally:
        http_client.close()

    assert captured[0].url.path == path
    assert dict(captured[0].url.params) == expected_params
    assert response.total_num == 1
    assert response.data[0].symbol == "BTCUSDT"


@pytest.mark.asyncio
@pytest.mark.parametrize(("method", "path", "kwargs", "expected_params"), TARGETS)
async def test_async_crypto_methods(monkeypatch, method: str, path: str, kwargs: dict, expected_params: dict) -> None:
    monkeypatch.setenv("DOJO_ONLINE", "true")
    captured: list[httpx.Request] = []
    http_client = httpx.AsyncClient(transport=httpx.MockTransport(_handler(path, captured)))
    client = AsyncDojo(api_key="test", return_raw_data=False, http_client=http_client)
    try:
        response = await getattr(client.crypto, method)(**kwargs)
    finally:
        await http_client.aclose()

    assert captured[0].url.path == path
    assert dict(captured[0].url.params) == expected_params
    assert response.total_num == 1
    assert response.data[0].symbol == "BTCUSDT"


def test_crypto_defaults_and_typed_fields(monkeypatch) -> None:
    monkeypatch.setenv("DOJO_ONLINE", "true")
    captured: list[httpx.Request] = []
    http_client = httpx.Client(
        transport=httpx.MockTransport(_handler("/api/qdata/v1/crypto/top_longshort", captured))
    )
    client = Dojo(api_key="test", return_raw_data=False, http_client=http_client)
    try:
        response = client.crypto.get_top_longshort(exchange="binance")
    finally:
        http_client.close()

    assert dict(captured[0].url.params) == {
        "exchange": "binance",
        "bz_type": "um",
        "symbol": "BTCUSDT",
        "period": "5m",
        "limit": "100",
    }
    item = response.data[0]
    assert item.net_positon == 20.0
    assert isinstance(item.ts_datetime, datetime.datetime)
