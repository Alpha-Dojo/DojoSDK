from __future__ import annotations

from datetime import datetime
from typing import Any

from dojo.resources.base import (
    AsyncAPIResource,
    SyncAPIResource,
    normalize_naive_iso_datetime,
)
from dojo.types.models import (
    CryptoBasicInfoResponse,
    CryptoDepthResponse,
    CryptoFundingRateResponse,
    CryptoKlineResponse,
    CryptoMarkPriceResponse,
    CryptoTickerResponse,
    CryptoTopLongShortResponse,
)


def _build_basic_info_params(
    *,
    exchange: str,
    bz_type: str,
    symbols: str | list[str] | None,
    limit: int | None,
) -> dict[str, Any]:
    params: dict[str, Any] = {"exchange": exchange, "bz_type": bz_type}
    if symbols is not None:
        if isinstance(symbols, (list, tuple, set)):
            params["symbols"] = ",".join(symbols)
        else:
            params["symbols"] = symbols
    if limit is not None:
        params["limit"] = limit
    return params


class Crypto(SyncAPIResource):
    """Synchronous client for cryptocurrency market data endpoints."""

    def get_basic_info(
        self,
        *,
        exchange: str,
        bz_type: str,
        symbols: str | list[str] | None = None,
        limit: int | None = 50,
    ) -> CryptoBasicInfoResponse:
        """Retrieves tradable cryptocurrency symbol information.

        Parameters
        ----------
        exchange : str
            Exchange name (e.g. ``binance``, ``okx``, ``bitget``).
        bz_type : str
            Business type (e.g. ``spot``, ``um``, ``cm``).
        symbols : str or list of str, optional
            Comma-separated symbols or list of symbols (e.g. ``BTCUSDT,ETHUSDT``).
        limit : int, optional
            Maximum number of records to return. Server default is 50.
        """
        params = _build_basic_info_params(
            exchange=exchange,
            bz_type=bz_type,
            symbols=symbols,
            limit=limit,
        )
        return self._get(
            "/api/qdata/v1/crypto/basic_info",
            cast_to=CryptoBasicInfoResponse,
            options={"params": params},
        )

    basic_info = get_basic_info

    def get_ticker(
        self,
        *,
        exchange: str,
        bz_type: str,
        symbol: str | None = "BTCUSDT",
        end_time: str | datetime | None = None,
        limit: int | None = 10,
    ) -> CryptoTickerResponse:
        """Retrieves real-time cryptocurrency ticker quotes with 24-hour statistics.

        Parameters
        ----------
        exchange : str
            Exchange name (e.g. ``binance``, ``okx``, ``bitget``).
        bz_type : str
            Business type (e.g. ``spot``, ``um``, ``cm``).
        symbol : str, optional
            Trading pair symbol (e.g. ``BTCUSDT``).
        end_time : str or datetime, optional
            End time for the data query window.
        limit : int, optional
            Maximum number of records to return (max 2000).
        """
        params: dict[str, Any] = {"exchange": exchange, "bz_type": bz_type}
        if symbol is not None:
            params["symbol"] = symbol
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if limit is not None:
            params["limit"] = limit
        return self._get(
            "/api/qdata/v1/crypto/ticker",
            cast_to=CryptoTickerResponse,
            options={"params": params},
        )

    ticker = get_ticker

    def get_depth(
        self,
        *,
        exchange: str,
        bz_type: str,
        symbol: str | None = "BTCUSDT",
        end_time: str | datetime | None = None,
        limit: int | None = 10,
    ) -> CryptoDepthResponse:
        """Retrieves real-time cryptocurrency orderbook depth data.

        Parameters
        ----------
        exchange : str
            Exchange name (e.g. ``binance``, ``okx``, ``bitget``).
        bz_type : str
            Business type (e.g. ``spot``, ``um``, ``cm``).
        symbol : str, optional
            Trading pair symbol (e.g. ``BTCUSDT``).
        end_time : str or datetime, optional
            End time for the data query window.
        limit : int, optional
            Maximum number of records to return (max 2000).
        """
        params: dict[str, Any] = {"exchange": exchange, "bz_type": bz_type}
        if symbol is not None:
            params["symbol"] = symbol
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if limit is not None:
            params["limit"] = limit
        return self._get(
            "/api/qdata/v1/crypto/depth",
            cast_to=CryptoDepthResponse,
            options={"params": params},
        )

    depth = get_depth

    def get_kline(
        self,
        *,
        exchange: str,
        bz_type: str,
        symbol: str | None = "BTCUSDT",
        kline_t: str | None = "1m",
        end_time: str | datetime | None = None,
        start_time: str | datetime | None = None,
        limit: int | None = 10,
    ) -> CryptoKlineResponse:
        """Retrieves historical cryptocurrency kline (candlestick) data.

        Parameters
        ----------
        exchange : str
            Exchange name (e.g. ``binance``, ``okx``, ``bitget``).
        bz_type : str
            Business type (e.g. ``spot``, ``um``, ``cm``).
        symbol : str, optional
            Trading pair symbol (e.g. ``BTCUSDT``, ``BTC-USDT-SWAP``).
        kline_t : str, optional
            Time granularity (e.g. ``1m``, ``5m``, ``1H``, ``1D``).
        end_time : str or datetime, optional
            End time for the historical data window.
        start_time : str or datetime, optional
            Start time for the historical data window.
        limit : int, optional
            Maximum number of records to return (max 1440).
        """
        params: dict[str, Any] = {"exchange": exchange, "bz_type": bz_type}
        if symbol is not None:
            params["symbol"] = symbol
        if kline_t is not None:
            params["kline_t"] = kline_t
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if start_time is not None:
            params["start_time"] = normalize_naive_iso_datetime(start_time)
        if limit is not None:
            params["limit"] = limit
        return self._get(
            "/api/qdata/v1/crypto/kline",
            cast_to=CryptoKlineResponse,
            options={"params": params},
        )

    kline = get_kline

    def get_mark_price(
        self,
        *,
        exchange: str,
        bz_type: str | None = "um",
        symbol: str | None = "BTCUSDT",
        end_time: str | datetime | None = None,
        limit: int | None = 10,
    ) -> CryptoMarkPriceResponse:
        """Retrieves real-time mark price and funding rate data for contracts.

        Parameters
        ----------
        exchange : str
            Exchange name (e.g. ``binance``, ``okx``, ``bitget``).
        bz_type : str, optional
            Business type (``um`` or ``cm``). Defaults to ``um``.
        symbol : str, optional
            Contract symbol (e.g. ``BTCUSDT``).
        end_time : str or datetime, optional
            End time for the data window.
        limit : int, optional
            Maximum number of records to return (max 2000).
        """
        params: dict[str, Any] = {"exchange": exchange}
        if bz_type is not None:
            params["bz_type"] = bz_type
        if symbol is not None:
            params["symbol"] = symbol
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if limit is not None:
            params["limit"] = limit
        return self._get(
            "/api/qdata/v1/crypto/mark_price",
            cast_to=CryptoMarkPriceResponse,
            options={"params": params},
        )

    mark_price = get_mark_price

    def get_funding_rate(
        self,
        *,
        exchange: str,
        bz_type: str | None = "um",
        symbol: str | None = "BTCUSDT",
        end_time: str | datetime | None = None,
        start_time: str | datetime | None = None,
        limit: int | None = 10,
    ) -> CryptoFundingRateResponse:
        """Retrieves historical realized funding rates for perpetual contracts.

        Parameters
        ----------
        exchange : str
            Exchange name (e.g. ``binance``, ``okx``, ``bitget``).
        bz_type : str, optional
            Business type (``um`` or ``cm``). Defaults to ``um``.
        symbol : str, optional
            Contract symbol (e.g. ``BTCUSDT``).
        end_time : str or datetime, optional
            End time for the data window.
        start_time : str or datetime, optional
            Start time for the data window.
        limit : int, optional
            Maximum number of records to return (max 1440).
        """
        params: dict[str, Any] = {"exchange": exchange}
        if bz_type is not None:
            params["bz_type"] = bz_type
        if symbol is not None:
            params["symbol"] = symbol
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if start_time is not None:
            params["start_time"] = normalize_naive_iso_datetime(start_time)
        if limit is not None:
            params["limit"] = limit
        return self._get(
            "/api/qdata/v1/crypto/funding_rate",
            cast_to=CryptoFundingRateResponse,
            options={"params": params},
        )

    funding_rate = get_funding_rate

    def get_top_longshort(
        self,
        *,
        exchange: str,
        bz_type: str | None = "um",
        symbol: str | None = "BTCUSDT",
        period: str | None = "5m",
        end_time: str | datetime | None = None,
        limit: int | None = 100,
    ) -> CryptoTopLongShortResponse:
        """Retrieves top traders' long-short position ratio and net positions.

        Parameters
        ----------
        exchange : str
            Exchange name (e.g. ``binance``, ``okx``, ``bitget``).
        bz_type : str, optional
            Business type (``um`` or ``cm``). Defaults to ``um``.
        symbol : str, optional
            Contract symbol (e.g. ``BTCUSDT``).
        period : str, optional
            Aggregation period: ``5m``, ``15m``, ``30m``, ``1h``, ``2h``,
            ``4h``, ``6h``, ``12h``, or ``1d``. Defaults to ``5m``.
        end_time : str or datetime, optional
            End time for the data window.
        limit : int, optional
            Maximum number of records to return (max 500).
        """
        params: dict[str, Any] = {"exchange": exchange}
        if bz_type is not None:
            params["bz_type"] = bz_type
        if symbol is not None:
            params["symbol"] = symbol
        if period is not None:
            params["period"] = period
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if limit is not None:
            params["limit"] = limit
        return self._get(
            "/api/qdata/v1/crypto/top_longshort",
            cast_to=CryptoTopLongShortResponse,
            options={"params": params},
        )

    top_longshort = get_top_longshort


class AsyncCrypto(AsyncAPIResource):
    """Asynchronous client for cryptocurrency market data endpoints."""

    async def get_basic_info(
        self,
        *,
        exchange: str,
        bz_type: str,
        symbols: str | list[str] | None = None,
        limit: int | None = 50,
    ) -> CryptoBasicInfoResponse:
        """Retrieves tradable cryptocurrency symbol information asynchronously.

        See ``Crypto.get_basic_info`` for parameter details.
        """
        params = _build_basic_info_params(
            exchange=exchange,
            bz_type=bz_type,
            symbols=symbols,
            limit=limit,
        )
        return await self._get(
            "/api/qdata/v1/crypto/basic_info",
            cast_to=CryptoBasicInfoResponse,
            options={"params": params},
        )

    basic_info = get_basic_info

    async def get_ticker(
        self,
        *,
        exchange: str,
        bz_type: str,
        symbol: str | None = "BTCUSDT",
        end_time: str | datetime | None = None,
        limit: int | None = 10,
    ) -> CryptoTickerResponse:
        """Retrieves real-time cryptocurrency ticker quotes asynchronously.

        See ``Crypto.get_ticker`` for parameter details.
        """
        params: dict[str, Any] = {"exchange": exchange, "bz_type": bz_type}
        if symbol is not None:
            params["symbol"] = symbol
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if limit is not None:
            params["limit"] = limit
        return await self._get(
            "/api/qdata/v1/crypto/ticker",
            cast_to=CryptoTickerResponse,
            options={"params": params},
        )

    ticker = get_ticker

    async def get_depth(
        self,
        *,
        exchange: str,
        bz_type: str,
        symbol: str | None = "BTCUSDT",
        end_time: str | datetime | None = None,
        limit: int | None = 10,
    ) -> CryptoDepthResponse:
        """Retrieves real-time cryptocurrency orderbook depth data asynchronously.

        See ``Crypto.get_depth`` for parameter details.
        """
        params: dict[str, Any] = {"exchange": exchange, "bz_type": bz_type}
        if symbol is not None:
            params["symbol"] = symbol
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if limit is not None:
            params["limit"] = limit
        return await self._get(
            "/api/qdata/v1/crypto/depth",
            cast_to=CryptoDepthResponse,
            options={"params": params},
        )

    depth = get_depth

    async def get_kline(
        self,
        *,
        exchange: str,
        bz_type: str,
        symbol: str | None = "BTCUSDT",
        kline_t: str | None = "1m",
        end_time: str | datetime | None = None,
        start_time: str | datetime | None = None,
        limit: int | None = 10,
    ) -> CryptoKlineResponse:
        """Retrieves historical cryptocurrency kline data asynchronously.

        See ``Crypto.get_kline`` for parameter details.
        """
        params: dict[str, Any] = {"exchange": exchange, "bz_type": bz_type}
        if symbol is not None:
            params["symbol"] = symbol
        if kline_t is not None:
            params["kline_t"] = kline_t
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if start_time is not None:
            params["start_time"] = normalize_naive_iso_datetime(start_time)
        if limit is not None:
            params["limit"] = limit
        return await self._get(
            "/api/qdata/v1/crypto/kline",
            cast_to=CryptoKlineResponse,
            options={"params": params},
        )

    kline = get_kline

    async def get_mark_price(
        self,
        *,
        exchange: str,
        bz_type: str | None = "um",
        symbol: str | None = "BTCUSDT",
        end_time: str | datetime | None = None,
        limit: int | None = 10,
    ) -> CryptoMarkPriceResponse:
        """Retrieves real-time mark price and funding rate data asynchronously.

        See ``Crypto.get_mark_price`` for parameter details.
        """
        params: dict[str, Any] = {"exchange": exchange}
        if bz_type is not None:
            params["bz_type"] = bz_type
        if symbol is not None:
            params["symbol"] = symbol
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if limit is not None:
            params["limit"] = limit
        return await self._get(
            "/api/qdata/v1/crypto/mark_price",
            cast_to=CryptoMarkPriceResponse,
            options={"params": params},
        )

    mark_price = get_mark_price

    async def get_funding_rate(
        self,
        *,
        exchange: str,
        bz_type: str | None = "um",
        symbol: str | None = "BTCUSDT",
        end_time: str | datetime | None = None,
        start_time: str | datetime | None = None,
        limit: int | None = 10,
    ) -> CryptoFundingRateResponse:
        """Retrieves historical realized funding rates asynchronously.

        See ``Crypto.get_funding_rate`` for parameter details.
        """
        params: dict[str, Any] = {"exchange": exchange}
        if bz_type is not None:
            params["bz_type"] = bz_type
        if symbol is not None:
            params["symbol"] = symbol
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if start_time is not None:
            params["start_time"] = normalize_naive_iso_datetime(start_time)
        if limit is not None:
            params["limit"] = limit
        return await self._get(
            "/api/qdata/v1/crypto/funding_rate",
            cast_to=CryptoFundingRateResponse,
            options={"params": params},
        )

    funding_rate = get_funding_rate

    async def get_top_longshort(
        self,
        *,
        exchange: str,
        bz_type: str | None = "um",
        symbol: str | None = "BTCUSDT",
        period: str | None = "5m",
        end_time: str | datetime | None = None,
        limit: int | None = 100,
    ) -> CryptoTopLongShortResponse:
        """Retrieves top traders' long-short position ratio asynchronously.

        See ``Crypto.get_top_longshort`` for parameter details.
        """
        params: dict[str, Any] = {"exchange": exchange}
        if bz_type is not None:
            params["bz_type"] = bz_type
        if symbol is not None:
            params["symbol"] = symbol
        if period is not None:
            params["period"] = period
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if limit is not None:
            params["limit"] = limit
        return await self._get(
            "/api/qdata/v1/crypto/top_longshort",
            cast_to=CryptoTopLongShortResponse,
            options={"params": params},
        )

    top_longshort = get_top_longshort
