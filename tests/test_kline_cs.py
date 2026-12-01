from __future__ import annotations

import os

import pytest

from dojo.client.async_client import AsyncDojo
from dojo.client.sync import Dojo


def _make_kwargs() -> dict:
    kwargs = {}
    if base_url := os.getenv("DOJO_BASE_URL"):
        kwargs["base_url"] = base_url
    return kwargs


# ---------------------------------------------------------------------------
# get_kline (sync)
# ---------------------------------------------------------------------------
@pytest.mark.skipif(
    not os.getenv("DOJO_API_KEY"),
    reason="DOJO_API_KEY not set; skip real-environment test",
)
def test_sync_get_kline_real() -> None:
    """Real-environment test (no mock): call live API for stock kline."""
    api_key = os.environ["DOJO_API_KEY"]
    client = Dojo(api_key=api_key, **_make_kwargs())
    try:
        response = client.stocks.get_kline(
            symbol="AAPL",
            kline_t="1D",
            limit=10,
        )
    finally:
        pass

    print("type(response):", type(response))
    print("response:", response)

    assert isinstance(response, dict)

    total_num = response["total_num"]
    data = response["data"]
    assert isinstance(total_num, int)
    assert total_num >= 0
    assert isinstance(data, list)
    assert total_num == len(data)

    print(f"total_num = {total_num}")
    for row in data:
        print(row)
        assert row["symbol"] == "AAPL"

    # limit=10 上限
    assert len(data) <= 10


# ---------------------------------------------------------------------------
# get_kline (async)
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
@pytest.mark.skipif(
    not os.getenv("DOJO_API_KEY"),
    reason="DOJO_API_KEY not set; skip real-environment test",
)
async def test_async_get_kline_real() -> None:
    """Real-environment test (no mock): async live API for stock kline."""
    api_key = os.environ["DOJO_API_KEY"]
    client = AsyncDojo(api_key=api_key, **_make_kwargs())
    try:
        response = await client.stocks.get_kline(
            symbol="AAPL,MSFT",
            kline_t="1D",
            limit=5,
        )
    finally:
        pass

    print("type(response):", type(response))
    print("response:", response)

    assert isinstance(response, dict)

    total_num = response["total_num"]
    data = response["data"]
    assert isinstance(total_num, int)
    assert total_num >= 0
    assert isinstance(data, dict)
    assert total_num == len(data)

    print(f"total_num = {total_num}")
    for row in data:
        print(row)
        # assert row["symbol"] in {"AAPL", "MSFT"}

    assert len(data) <= 10  # 2 symbols * limit=5


# ---------------------------------------------------------------------------
# get_kline_cs (sync)
# ---------------------------------------------------------------------------
@pytest.mark.skipif(
    not os.getenv("DOJO_API_KEY"),
    reason="DOJO_API_KEY not set; skip real-environment test",
)
def test_sync_get_kline_cs_real() -> None:
    """Real-environment test (no mock): call live API for cross-sectional kline."""
    api_key = os.environ["DOJO_API_KEY"]
    client = Dojo(api_key=api_key, **_make_kwargs())
    try:
        response = client.stocks.get_kline_cs(
            market="us",
            symbols="AAPL,MSFT",
            kline_t="1D",
            start_time = '2026-11-24',
            end_time = '2026-11-30',
            quote_type = 'EQUITY'
        )
    finally:
        pass

    print("type(response):", type(response))
    print("response:", response)

    assert isinstance(response, dict)

    total_num = response["total_num"]
    data = response["data"]
    assert isinstance(total_num, int)
    assert total_num >= 0
    assert isinstance(data, dict)
    assert total_num == len(data)

    print(f"total_num = {total_num}")
    for row in data:
        print(row)


# ---------------------------------------------------------------------------
# get_kline_cs (async)
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
@pytest.mark.skipif(
    not os.getenv("DOJO_API_KEY"),
    reason="DOJO_API_KEY not set; skip real-environment test",
)
async def test_async_get_kline_cs_real() -> None:
    """Real-environment test (no mock): async live API for cross-sectional kline."""
    api_key = os.environ["DOJO_API_KEY"]
    client = AsyncDojo(api_key=api_key, **_make_kwargs())
    try:
        response = await client.stocks.get_kline_cs(
            market="us",
            symbols="AAPL",
            kline_t="1D",
            start_time = '2026-11-24',
            end_time = '2026-11-30',
        )
    finally:
        pass

    print("type(response):", type(response))
    print("response:", response)

    assert isinstance(response, dict)

    total_num = response["total_num"]
    data = response["data"]
    assert isinstance(total_num, int)
    assert total_num >= 0
    assert isinstance(data, dict)
    assert total_num == len(data)

    print(f"total_num = {total_num}")
    print(f"total_num = {total_num}")
    for key,row in data.items():
        print(row)
        assert key in {"AAPL"}


# ---------------------------------------------------------------------------
# get_kline_cs with quote_type=ETF (async)
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
@pytest.mark.skipif(
    not os.getenv("DOJO_API_KEY"),
    reason="DOJO_API_KEY not set; skip real-environment test",
)
async def test_async_get_kline_cs_etf_real() -> None:
    """Real-environment test: quote_type=ETF path."""
    api_key = os.environ["DOJO_API_KEY"]
    client = AsyncDojo(api_key=api_key, **_make_kwargs())
    try:
        response = await client.stocks.get_kline_cs(
            market='us',
            quote_type="ETF",
            kline_t="1D",
            start_time = '2026-11-24',
            end_time = '2026-11-30',
        )
    finally:
        pass

    print("type(response):", type(response))
    # print("response:", response)

    assert isinstance(response, dict)

    total_num = response["total_num"]
    data = response["data"]
    assert isinstance(total_num, int)
    assert total_num == len(data)

    print(f"total_num = {total_num}")
    for key,row in data.items():
        if key in {"SPY", "QQQ"}:
            print(row)

# pytest test_kline_cs.py -v -s 