from __future__ import annotations

from typing import Callable

import httpx
import pytest

from dojo.client.async_client import AsyncDojo
from dojo.client.sync import Dojo

METRICS_PAYLOAD = {
    "metrics": [
        {
            "indicator_key": "gdp",
            "country": "us",
            "value": 29016.6,
            "date": "2026-06-30",
        }
    ]
}


def _handler(captured: list[httpx.Request]) -> Callable[[httpx.Request], httpx.Response]:
    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json={"message": "", "code": 0, "data": METRICS_PAYLOAD})

    return handler


def test_sync_macro_metrics_sends_default_country(monkeypatch) -> None:
    captured: list[httpx.Request] = []
    monkeypatch.setenv("DOJO_ONLINE", "true")
    http_client = httpx.Client(transport=httpx.MockTransport(_handler(captured)))
    client = Dojo(api_key="test", return_raw_data=False, http_client=http_client)
    try:
        response = client.macro.metrics.get(indicator_key="GDP")
    finally:
        http_client.close()

    assert captured[0].url.path == "/api/qdata/v1/macro/metrics"
    assert dict(captured[0].url.params) == {"indicator_key": "GDP", "country": "all"}
    assert response.metrics[0]["indicator_key"] == "gdp"


def test_sync_macro_metrics_sends_country_and_is_active(monkeypatch) -> None:
    captured: list[httpx.Request] = []
    monkeypatch.setenv("DOJO_ONLINE", "true")
    http_client = httpx.Client(transport=httpx.MockTransport(_handler(captured)))
    client = Dojo(api_key="test", return_raw_data=False, http_client=http_client)
    try:
        client.macro.metrics.get(indicator_key="GDP", country="us", is_active=True)
        client.macro.metrics.get(indicator_key="GDP", country=None, is_active=False)
    finally:
        http_client.close()

    assert dict(captured[0].url.params) == {
        "indicator_key": "GDP",
        "country": "us",
        "is_active": "true",
    }
    # country=None omits the parameter; is_active=False is still sent explicitly.
    assert dict(captured[1].url.params) == {
        "indicator_key": "GDP",
        "is_active": "false",
    }


@pytest.mark.asyncio
async def test_async_macro_metrics_sends_default_country(monkeypatch) -> None:
    captured: list[httpx.Request] = []
    monkeypatch.setenv("DOJO_ONLINE", "true")
    http_client = httpx.AsyncClient(transport=httpx.MockTransport(_handler(captured)))
    client = AsyncDojo(api_key="test", return_raw_data=False, http_client=http_client)
    try:
        await client.macro.metrics.get(indicator_key="GDP")
    finally:
        await http_client.aclose()

    assert captured[0].url.path == "/api/qdata/v1/macro/metrics"
    assert dict(captured[0].url.params) == {"indicator_key": "GDP", "country": "all"}
