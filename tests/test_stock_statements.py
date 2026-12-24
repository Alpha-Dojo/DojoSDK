from __future__ import annotations

import httpx
import pytest

from dojo.client.async_client import AsyncDojo
from dojo.client.sync import Dojo
from dojo.datasource.huggingface import StockDataSource
from dojo.types.models import (
    StockBalanceSheetStatementResponse,
    StockCashflowStatementResponse,
    StockIncomeStatementResponse,
)

STATEMENT_ENDPOINTS = [
    ("get_balance_sheet_statement", "balance_sheet", "/api/qdata/v1/stock/balance_sheet", StockBalanceSheetStatementResponse),
    ("get_income_statement", "income_statement", "/api/qdata/v1/stock/income_statement", StockIncomeStatementResponse),
    ("get_cashflow_statement", "cashflow_statement", "/api/qdata/v1/stock/cashflow_statement", StockCashflowStatementResponse),
]

SAMPLE_SINGLE = {
    "total_num": 1,
    "data": [
        {
            "symbol": "AAPL",
            "report_type": "accumulate",
            "report_date": "2026-06-27 00:00:00",
            "public_date": "2026-07-31 00:00:00",
            "total_assets": 1000.0,
        }
    ],
}

SAMPLE_MULTI = {
    "total_num": 2,
    "data": {
        "AAPL": [
            {
                "report_type": "accumulate",
                "report_date": "2026-06-27 00:00:00",
                "total_assets": 1000.0,
            }
        ],
        "NVDA": [
            {
                "report_type": "accumulate",
                "report_date": "2026-07-28 00:00:00",
                "total_assets": 2000.0,
            }
        ],
    },
}


@pytest.mark.parametrize("method_name,alias,path,model_cls", STATEMENT_ENDPOINTS)
def test_statement_response_model_single_symbol(method_name, alias, path, model_cls) -> None:
    res = model_cls.model_validate(SAMPLE_SINGLE)
    assert res.total_num == 1
    assert isinstance(res.data, list)
    assert res.data[0]["symbol"] == "AAPL"


@pytest.mark.parametrize("method_name,alias,path,model_cls", STATEMENT_ENDPOINTS)
def test_statement_response_model_multi_symbol(method_name, alias, path, model_cls) -> None:
    res = model_cls.model_validate(SAMPLE_MULTI)
    assert res.total_num == 2
    assert isinstance(res.data, dict)
    assert "AAPL" in res.data
    assert "NVDA" in res.data
    assert res.data["NVDA"][0]["total_assets"] == 2000.0


@pytest.mark.parametrize("method_name,alias,path,model_cls", STATEMENT_ENDPOINTS)
def test_sync_statement_request_params(monkeypatch, method_name, alias, path, model_cls) -> None:
    monkeypatch.setenv("DOJO_ONLINE", "true")
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json={"message": "", "code": 0, "data": SAMPLE_MULTI})

    http_client = httpx.Client(transport=httpx.MockTransport(handler))
    client = Dojo(api_key="test", return_raw_data=False, http_client=http_client)
    try:
        res = getattr(client.stocks, method_name)(
            symbol=["AAPL", "NVDA"],
            report_type="annual",
            end_date="2026-09-30",
            limit=4,
        )
        alias_res = getattr(client.stocks, alias)(symbol="AAPL,NVDA", limit=4)
    finally:
        http_client.close()

    assert captured[0].url.path == path
    assert dict(captured[0].url.params) == {
        "symbol": "AAPL,NVDA",
        "report_type": "annual",
        "end_date": "2026-09-30",
        "limit": "4",
    }
    assert dict(captured[1].url.params) == {"symbol": "AAPL,NVDA", "limit": "4"}
    assert isinstance(res, model_cls)
    assert isinstance(res.data, dict)
    assert res.total_num == 2
    assert isinstance(alias_res, model_cls)


@pytest.mark.asyncio
@pytest.mark.parametrize("method_name,alias,path,model_cls", STATEMENT_ENDPOINTS)
async def test_async_statement_request_params(monkeypatch, method_name, alias, path, model_cls) -> None:
    monkeypatch.setenv("DOJO_ONLINE", "true")
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json={"message": "", "code": 0, "data": SAMPLE_SINGLE})

    http_client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    client = AsyncDojo(api_key="test", return_raw_data=False, http_client=http_client)
    try:
        res = await getattr(client.stocks, method_name)(
            symbol=["AAPL"],
            report_type="accumulate",
            end_date="2026-09-30",
            limit=1,
        )
        alias_res = await getattr(client.stocks, alias)(symbol="AAPL")
    finally:
        await http_client.aclose()

    assert captured[0].url.path == path
    assert dict(captured[0].url.params) == {
        "symbol": "AAPL",
        "report_type": "accumulate",
        "end_date": "2026-09-30",
        "limit": "1",
    }
    assert dict(captured[1].url.params) == {"symbol": "AAPL"}
    assert isinstance(res, model_cls)
    assert res.total_num == 1
    assert isinstance(alias_res, model_cls)


@pytest.mark.parametrize("method_name,alias,path,model_cls", STATEMENT_ENDPOINTS)
def test_offline_stock_datasource_statement_multi_symbol(monkeypatch, method_name, alias, path, model_cls) -> None:
    ds = StockDataSource()

    def mock_super_fetch(self, *, method, path, params, json=None):
        return {
            "code": 0,
            "message": "ok",
            "data": {
                "total_num": 4,
                "data": [
                    {"symbol": "AAPL", "report_date": "2026-06-27", "total_assets": 1000.0},
                    {"symbol": "AAPL", "report_date": "2026-03-31", "total_assets": 900.0},
                    {"symbol": "NVDA", "report_date": "2026-07-28", "total_assets": 2000.0},
                    {"symbol": "NVDA", "report_date": "2026-04-30", "total_assets": 1800.0},
                ],
            },
        }

    monkeypatch.setattr(
        "dojo.datasource.huggingface.HuggingFaceAttributionFactorDataSource.fetch",
        mock_super_fetch,
    )

    res = ds.fetch(
        method="GET",
        path=path,
        params={"symbol": ["AAPL", "NVDA"], "limit": 1},
    )

    assert res["code"] == 0
    data = res["data"]
    assert data["total_num"] == 2
    assert isinstance(data["data"], dict)
    assert len(data["data"]["AAPL"]) == 1
    assert len(data["data"]["NVDA"]) == 1
    assert "symbol" not in data["data"]["AAPL"][0]
    assert data["data"]["AAPL"][0]["report_date"] == "2026-06-27"
    assert data["data"]["NVDA"][0]["report_date"] == "2026-07-28"
