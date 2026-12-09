from __future__ import annotations

from typing import Callable

import httpx
import pytest

from dojo.client.async_client import AsyncDojo
from dojo.client.sync import Dojo
from dojo.types.models import MacroMetricMetaItem

METRICS_META_PAYLOAD = {
    "total_num": 2,
    "data": [
        {
            "country": "us",
            "indicator_key": "gdp",
            "indicator_name": "Gross Domestic Product",
            "category": "Growth",
            "update_frequency": "Quarterly",
            "data_source": "FRED",
            "unit": "Billions of Dollars",
            "description": "BEA Account Code: A191RC",
            "seasonal_adjustment": "Seasonally Adjusted Annual Rate",
            "series_id": "GDP",
            "is_active": True,
        },
        {
            "country": "cn",
            "indicator_key": "cpi",
            "indicator_name": "Consumer Price Index",
            "category": "Inflation",
            "update_frequency": "Monthly",
            "data_source": "NBS",
            "unit": "Index",
            "description": None,
            "seasonal_adjustment": None,
            "series_id": "CPI",
            "is_active": False,
        },
    ],
}


def _handler(captured: list[httpx.Request]) -> Callable[[httpx.Request], httpx.Response]:
    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json={"message": "", "code": 0, "data": METRICS_META_PAYLOAD})

    return handler


def test_sync_macro_metrics_meta(monkeypatch) -> None:
    captured: list[httpx.Request] = []
    monkeypatch.setenv("DOJO_ONLINE", "true")
    http_client = httpx.Client(transport=httpx.MockTransport(_handler(captured)))
    client = Dojo(api_key="test", return_raw_data=False, http_client=http_client)
    try:
        response = client.macro.metrics_meta.get(country="all")
    finally:
        http_client.close()

    assert captured[0].url.path == "/api/qdata/v1/macro/metrics-meta"
    assert dict(captured[0].url.params) == {"country": "all"}
    assert response.total_num == 2
    assert len(response.data) == 2
    assert isinstance(response.data[0], MacroMetricMetaItem)
    assert response.data[0].indicator_key == "gdp"
    assert response.data[0].is_active is True
    assert response.data[1].description is None


def test_sync_macro_metrics_meta_omits_country_when_not_set(monkeypatch) -> None:
    captured: list[httpx.Request] = []
    monkeypatch.setenv("DOJO_ONLINE", "true")
    http_client = httpx.Client(transport=httpx.MockTransport(_handler(captured)))
    client = Dojo(api_key="test", return_raw_data=False, http_client=http_client)
    try:
        client.macro.metrics_meta.get()
    finally:
        http_client.close()

    assert dict(captured[0].url.params) == {}


@pytest.mark.asyncio
async def test_async_macro_metrics_meta(monkeypatch) -> None:
    captured: list[httpx.Request] = []
    monkeypatch.setenv("DOJO_ONLINE", "true")
    http_client = httpx.AsyncClient(transport=httpx.MockTransport(_handler(captured)))
    client = AsyncDojo(api_key="test", return_raw_data=False, http_client=http_client)
    try:
        response = await client.macro.metrics_meta.get(country="all")
    finally:
        await http_client.aclose()

    assert captured[0].url.path == "/api/qdata/v1/macro/metrics-meta"
    assert dict(captured[0].url.params) == {"country": "all"}
    assert response.total_num == 2
    assert response.data[0].series_id == "GDP"
