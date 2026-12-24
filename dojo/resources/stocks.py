from __future__ import annotations
from datetime import datetime,date
from typing import Any, List, Literal
from typing_extensions import deprecated
import warnings
import anyio
import pandas as pd
from dojo._compat import model_dump
from dojo._exceptions import OfflineDataNotAvailableError
from dojo.resources.base import AsyncAPIResource, SyncAPIResource, normalize_naive_iso_datetime
from dojo.types.models import (
    CompetitorsResponse,
    RiskMetricsResponse,
    MarketHistoryResponse,
    CurrentQuoteResponse,
    FinancialsResponse,
    StockInfoResponse,
    StockNewsResponse,
    StockSentimentResponse,
    YStockInfoResponse,
    StockKlineResponse,
    StockKlineResponseItem,
    KlineBatchResult,
    StockKlineCSResponse,
    StockMarketSummaryResponse,
    StockSectorIndustrySummaryResponse,
    StockKlineIntervalStatResponse,
    StocksMarketSummaryResponse,
    StockEventRemindResponse,
    StockFinIndicatorsResponse,
    StockFinCalendarResponse,
    StockMainIncomeResponse,
    StockBalanceSheetStatementResponse,
    StockIncomeStatementResponse,
    StockCashflowStatementResponse,
    FeaturesResponse,
)


ReportType = Literal["accumulate", "year", "annual"]


def _build_statement_params(
    *,
    symbol: str | list[str],
    report_type: ReportType | None = None,
    end_date: str | None = None,
    limit: int | None = None,
) -> dict[str, Any]:
    symbol_val = ",".join(symbol) if isinstance(symbol, (list, tuple, set)) else symbol
    params: dict[str, Any] = {"symbol": symbol_val}
    if report_type is not None:
        params["report_type"] = report_type
    if end_date is not None:
        params["end_date"] = end_date
    if limit is not None:
        params["limit"] = limit
    return params


class Stocks(SyncAPIResource):

    @deprecated("get_competitors is deprecated; It will be removed soon.")
    def get_competitors(self, *, symbol: str, limit: int | None = None) -> CompetitorsResponse:
        """Retrieves a list of competitor symbols for a stock.

        Parameters
        ----------
        symbol : str
            The ticker symbol of the target stock (e.g. AAPL).
        limit : int, optional
            Maximum number of competitors to return.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if limit is not None:
            params["limit"] = limit
        return self._get(
            "/api/qdata/v1/stocks/competitors",
            cast_to=CompetitorsResponse,
            options={"params": params},
        )
    @deprecated("get_risk_metrics is deprecated; It will be removed soon.")
    def get_risk_metrics(
        self,
        *,
        symbol: str,
        page: int | None = None,
        size: int | None = None,
        limit: int | None = None,
        order_by: str | None = None,
        order_type: str | None = None,
        include_fields: List[str] | None = None,
        lookback: int | None = None,
        benchmark_ticker: str | None = None,
    ) -> RiskMetricsResponse:
        """Retrieves risk metrics (such as beta, value-at-risk) for a stock.

        Parameters
        ----------
        symbol : str
            Target stock ticker symbol.
        page : int, optional
            Page number.
        size : int, optional
            Elements per page.
        limit : int, optional
            Max records.
        order_by : str, optional
            Field name to sort by.
        order_type : str, optional
            Sort direction (asc or desc).
        include_fields : list of str, optional
            Specific fields to return.
        lookback : int, optional
            Lookback period length.
        benchmark_ticker : str, optional
            Ticker to calculate beta against.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if page is not None:
            params["page"] = page
        if size is not None:
            params["size"] = size
        if limit is not None:
            params["limit"] = limit
        if order_by is not None:
            params["order_by"] = order_by
        if order_type is not None:
            params["order_type"] = order_type
        if include_fields is not None:
            params["include_fields"] = include_fields
        if lookback is not None:
            params["lookback"] = lookback
        if benchmark_ticker is not None:
            params["benchmark_ticker"] = benchmark_ticker
        return self._get(
            "/api/qdata/v1/stocks/risk-metrics",
            cast_to=RiskMetricsResponse,
            options={"params": params},
        )
    @deprecated("get_market_history is deprecated; It will be removed soon.")
    def get_market_history(
        self,
        *,
        symbol: str,
        page: int | None = None,
        size: int | None = None,
        limit: int | None = None,
        order_by: str | None = None,
        order_type: str | None = None,
        include_fields: List[str] | None = None,
        interval: str | None = None,
        adj_price: bool | None = None,
        start: str | None = None,
        end: str | None = None,
    ) -> MarketHistoryResponse:
        """Retrieves historical market data quotes for a stock.

        Parameters
        ----------
        symbol : str
            Target stock ticker.
        page : int, optional
            Page number.
        size : int, optional
            Elements per page.
        limit : int, optional
            Max records.
        order_by : str, optional
            Field name to sort by.
        order_type : str, optional
            Sort direction.
        include_fields : list of str, optional
            Specific fields to return.
        interval : str, optional
            Interval size (e.g. 1d).
        adj_price : bool, optional
            Whether to use adjusted price.
        start : str, optional
            ISO-8601 start date.
        end : str, optional
            ISO-8601 end date.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if page is not None:
            params["page"] = page
        if size is not None:
            params["size"] = size
        if limit is not None:
            params["limit"] = limit
        if order_by is not None:
            params["order_by"] = order_by
        if order_type is not None:
            params["order_type"] = order_type
        if include_fields is not None:
            params["include_fields"] = include_fields
        if interval is not None:
            params["interval"] = interval
        if adj_price is not None:
            params["adj_price"] = adj_price
        if start is not None:
            params["start"] = start
        if end is not None:
            params["end"] = end
        return self._get(
            "/api/qdata/v1/stocks/market",
            cast_to=MarketHistoryResponse,
            options={"params": params},
        )

    def get_quote(self, *, symbols: List[str] | None = None) -> CurrentQuoteResponse:
        """Retrieves the current quote pricing for a list of stocks.

        Parameters
        ----------
        symbols : list of str, optional
            Specific stock tickers to query.
        """
        params: dict[str, Any] = {}
        if symbols is not None:
            params["symbols"] = ",".join(symbols)
        return self._get(
            "/api/qdata/v1/stocks/current_quote",
            cast_to=CurrentQuoteResponse,
            options={"params": params},
        )

    quote = get_quote

    def post_quote(self, *, body: dict[str, Any]) -> CurrentQuoteResponse:
        """Submits a payload to retrieve stock quotes.

        Parameters
        ----------
        body : dict
            Request body payload (e.g. containing stock lists).
        """
        return self._post(
            "/api/qdata/v1/stocks/current_quote",
            cast_to=CurrentQuoteResponse,
            options={"json": body},
        )

    @deprecated("get_financials is deprecated; It will be removed soon.")
    def get_financials(
        self,
        *,
        symbol: str | None = None,
        lookback: int | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> FinancialsResponse:
        """Retrieves fundamentals financial records for a stock.

        Parameters
        ----------
        symbol : str, optional
            Target stock ticker.
        lookback : int, optional
            Lookback period size.
        start_date : str, optional
            ISO-8601 start date.
        end_date : str, optional
            ISO-8601 end date.
        """
        params: dict[str, Any] = {}
        if symbol is not None:
            params["symbol"] = symbol
        if lookback is not None:
            params["lookback"] = lookback
        if start_date is not None:
            params["start_date"] = start_date
        if end_date is not None:
            params["end_date"] = end_date
        return self._get(
            "/api/qdata/v1/stocks/financials",
            cast_to=FinancialsResponse,
            options={"params": params},
        )

    def get_history_quote(
        self,
        *,
        symbol: str | None = None,
        end_time: str | None = None,
        limit: int | None = None,
    ) -> MarketHistoryResponse:
        """Retrieves history quotes for a stock.

        Parameters
        ----------
        symbol : str, optional
            Target stock ticker.
        end_time : str, optional
            ISO-8601 end time.
        limit : int, optional
            Max records.
        """
        params: dict[str, Any] = {}
        if symbol is not None:
            params["symbol"] = symbol
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if limit is not None:
            params["limit"] = limit
        return self._get(
            "/api/qdata/v1/stocks/history_quote",
            cast_to=MarketHistoryResponse,
            options={"params": params},
        )

    @deprecated("get_info is deprecated; use get_ystock_info instead. It will be removed soon.")
    def get_info(self, *, symbol: str | None = None) -> StockInfoResponse:
        """Retrieves general stock basic info.

        Parameters
        ----------
        symbol : str, optional
            Target stock ticker symbol.
        """
        params: dict[str, Any] = {}
        if symbol is not None:
            params["symbol"] = symbol
        return self._get(
            "/api/qdata/v1/stocks",
            cast_to=StockInfoResponse,
            options={"params": params},
        )

    def get_news(
        self,
        *,
        symbol: str,
        page: int | None = None,
        page_size: int | None = None,
    ) -> StockNewsResponse:
        """Retrieves news articles related to a stock.

        Parameters
        ----------
        symbol : str
            Target stock ticker symbol.
        page : int, optional
            Page number.
        page_size : int, optional
            Number of elements per page.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if page is not None:
            params["page"] = page
        if page_size is not None:
            params["page_size"] = page_size
        return self._get(
            "/api/qdata/v1/stocks/news",
            cast_to=StockNewsResponse,
            options={"params": params},
        )

    news = get_news

    @deprecated("get_sentiments is deprecated; It will be removed soon.")
    def get_sentiments(
        self,
        *,
        symbol: str,
        page: int | None = None,
        size: int | None = None,
        limit: int | None = None,
        order_by: str | None = None,
        order_type: str | None = None,
        include_fields: List[str] | None = None,
    ) -> StockSentimentResponse:
        """Retrieves sentiment score evaluations for a stock.

        Parameters
        ----------
        symbol : str
            Target stock ticker symbol.
        page : int, optional
            Page number.
        size : int, optional
            Elements per page.
        limit : int, optional
            Max records.
        order_by : str, optional
            Sorting field.
        order_type : str, optional
            Sort direction.
        include_fields : list of str, optional
            Specific fields to return.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if page is not None:
            params["page"] = page
        if size is not None:
            params["size"] = size
        if limit is not None:
            params["limit"] = limit
        if order_by is not None:
            params["order_by"] = order_by
        if order_type is not None:
            params["order_type"] = order_type
        if include_fields is not None:
            params["include_fields"] = include_fields
        return self._get(
            "/api/qdata/v1/stocks/sentiments",
            cast_to=StockSentimentResponse,
            options={"params": params},
        )

    def get_ystock_info(
        self,
        *,
        symbols: str | None = None,
        market: str | None = None,
        full_exchange_name: str | None = None,
        sector: str | None = None,
        industry: str | None = None,
        only_simple_fields: bool | None = None,
        return_field_list: str | None = None,
    ) -> YStockInfoResponse:
        """Query multi stock trading stock info by market/industry/sector filters or symbols list.

        Parameters
        ----------
        symbols : str, optional
            Multi symbol separated by comma.
        market : str, optional
            Stock market, e.g., cn/us/hk.
        full_exchange_name : str, optional
            Full exchange name.
        sector : str, optional
            Sector name.
        industry : str, optional
            Industry name.
        only_simple_fields : bool, optional
            Return only standard basic fields if True.
        return_field_list : str, optional
            Specify return fields separated by comma.
        """
        params: dict[str, Any] = {}
        if symbols is not None:
            params["symbols"] = symbols
        if market is not None:
            if market == "sh":
                market = "cn"
            params["market"] = market
        if full_exchange_name is not None:
            params["full_exchange_name"] = full_exchange_name
        if sector is not None:
            params["sector"] = sector
        if industry is not None:
            params["industry"] = industry
        if only_simple_fields is not None:
            params["only_simple_fields"] = only_simple_fields
        if return_field_list is not None:
            params["return_field_list"] = return_field_list
        return self._get(
            "/api/qdata/v1/stock/ystock_info",
            cast_to=YStockInfoResponse,
            options={"params": params},
        )

    list = get_ystock_info

    def get_klines(
        self,
        symbols: list[str],
        *,
        start: datetime | None = None,
        end: datetime | None = None,
        fields: list[str] | None = None,
        limit_per_symbol: int | None = None,
        adjust: str | None = None,
        kline_t: str | None = None,
        adjustment_reference_date: datetime | None = None,
    ) -> KlineBatchResult:
        """Query a batch from one immutable local K-line snapshot.

        The returned metadata identifies the exact snapshot used by this
        query. This API is therefore available only in offline snapshot mode.
        """
        data_source = getattr(self._client, "_data_source", None)
        if self._client.online or data_source is None or not hasattr(data_source, "get_klines"):
            raise OfflineDataNotAvailableError("get_klines() requires the offline snapshot data source")
        return data_source.get_klines(
            symbols,
            start=start,
            end=end,
            fields=fields,
            limit_per_symbol=limit_per_symbol,
            adjust=adjust,
            kline_t=kline_t,
            adjustment_reference_date=adjustment_reference_date,
        )

    def get_kline(
        self,
        *,
        symbol: str | List[str],
        kline_t: str | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        price_adj_type: str | None = None,
        price_adj_date: str | None = None,
        limit: int | None = None,
    ) -> StockKlineResponse:
        """Query one or more stock daily K-line time series with price adjustments.

        Parameters
        ----------
        symbol : str or list of str
            Target stock ticker, list of tickers, or comma-separated tickers (up to 100 symbols; for example, ``AAPL,MSFT`` or ``["AAPL", "MSFT"]``).
        kline_t : str, optional
            Bar interval duration.
        start_time : str, optional
            Start time window.
        end_time : str, optional
            End time window.
        price_adj_type : str, optional
            Adjustment type: pre, post, or none.
        price_adj_date : str, optional
            Adjustment reference date.
        limit : int, optional
            Maximum records per symbol.
        """
        symbol_val = ",".join(symbol) if isinstance(symbol, (list, tuple, set)) else symbol
        data_source = getattr(self._client, "_data_source", None)
        if not self._is_raw and not self._client.online and data_source is not None and hasattr(data_source, "get_klines"):
            warnings.warn(
                "Offline Stocks.get_kline() is deprecated; use get_klines() for snapshot-aware batch queries.",
                DeprecationWarning,
                stacklevel=2,
            )
            symbols = [part.strip() for part in symbol_val.split(",") if part.strip()]
            batch = self.get_klines(
                symbols,
                start=start_time,
                end=end_time,
                limit_per_symbol=limit,
                adjust=price_adj_type,
                kline_t=kline_t,
                adjustment_reference_date=price_adj_date,
            )
            response = StockKlineResponse(total_num=len(batch.rows), data=batch.rows)
            if getattr(self._client, "return_raw_data", False):
                return model_dump(response, exclude_unset=True)  # type: ignore[return-value]
            return response

        params: dict[str, Any] = {"symbol": symbol_val}
        if kline_t is not None:
            params["kline_t"] = kline_t
        if start_time is not None:
            params["start_time"] = normalize_naive_iso_datetime(start_time)
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if price_adj_type is not None:
            params["price_adj_type"] = price_adj_type
        if price_adj_date is not None:
            params["price_adj_date"] = normalize_naive_iso_datetime(price_adj_date)
        if limit is not None:
            params["limit"] = limit
        return self._get(
            "/api/qdata/v1/stock/kline",
            cast_to=StockKlineResponse,
            options={"params": params},
        )

    kline = get_kline

    def get_all_klines(
        self,
        *,
        symbols: List[str] | None = None,
        limit_per_symbol: int | None = None,
    ) -> List[StockKlineResponseItem]:
        """Deprecated compatibility wrapper for an explicitly bounded symbol set."""
        warnings.warn(
            "get_all_klines() no longer supports full-market loading; use get_klines().",
            DeprecationWarning,
            stacklevel=2,
        )
        if not symbols:
            raise ValueError("symbols must be provided; unbounded full-market K-line loading is disabled")
        return list(
            self.get_klines(
                symbols,
                limit_per_symbol=limit_per_symbol,
            ).rows
        )

    def get_all_klines_with_df(
        self,
        *,
        symbols: List[str] | None = None,
        limit_per_symbol: int | None = None,
    ) -> "pd.DataFrame":  # type: ignore
        """Deprecated DataFrame wrapper for an explicitly bounded symbol set."""
        warnings.warn(
            "get_all_klines_with_df() no longer supports full-market loading; use get_klines().",
            DeprecationWarning,
            stacklevel=2,
        )
        if not symbols:
            raise ValueError("symbols must be provided; unbounded full-market K-line loading is disabled")
        rows = self.get_klines(symbols, limit_per_symbol=limit_per_symbol).rows
        return pd.DataFrame.from_records([model_dump(row, exclude_unset=True) for row in rows])

    def get_kline_cs(
        self,
        *,
        market: str | None = None,
        symbol_suffix: str | None = None,
        symbols: str | None = None,
        kline_t: str | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        window_limit: int | None = None,
        quote_type:str = 'EQUITY',
    ) -> StockKlineCSResponse:
        """Query stock daily K-line cross sectional data.

        Parameters
        ----------
        market : str, optional
            Target market code.
        quote_type: EQUTIY/STOCK ETF
        symbol_suffix : str, optional
            Suffix filter for symbols.
        symbols : str, optional
            Multi symbol separated by comma.
        kline_t : str, optional
            Bar interval duration.
        start_time : str, optional
            Start time window.
        end_time : str, optional
            End time window.
        window_limit : int, optional
            Number of recent bars per stock.
        """
        params: dict[str, Any] = {"quote_type":quote_type}
        if market is not None:
            params["market"] = market
        if symbol_suffix is not None:
            params["symbol_suffix"] = symbol_suffix
        if symbols is not None:
            params["symbols"] = symbols
        if kline_t is not None:
            params["kline_t"] = kline_t
        if start_time is not None:
            params["start_time"] = normalize_naive_iso_datetime(start_time)
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if window_limit is not None:
            params["window_limit"] = window_limit
        return self._get(
            "/api/qdata/v1/stock/kline_cs",
            cast_to=StockKlineCSResponse,
            options={"params": params},
        )

    def get_market_summary(self) -> StockMarketSummaryResponse:
        """Retrieves valuation market summaries across different stock markets."""
        return self._get("/api/qdata/v1/stock/market_summary", cast_to=StockMarketSummaryResponse)

    def get_sector_industry_summary(self) -> StockSectorIndustrySummaryResponse:
        """Retrieves industry/sector valuation comparison summaries."""
        return self._get(
            "/api/qdata/v1/stock/sector_industry_summary",
            cast_to=StockSectorIndustrySummaryResponse,
        )

    def get_kline_interval_stat(
        self,
        *,
        market: str | None = None,
        symbol_suffix: str | None = None,
        symbols: str | None = None,
        kline_t: str | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        window_limit: int | None = None,
    ) -> StockKlineIntervalStatResponse:
        """Query stock daily K-line cross sectional interval statistics.

        Parameters
        ----------
        market : str, optional
            Target market code.
        symbol_suffix : str, optional
            Suffix filter for symbols.
        symbols : str, optional
            Multi symbol separated by comma.
        kline_t : str, optional
            Bar interval duration.
        start_time : str, optional
            Start time window.
        end_time : str, optional
            End time window.
        window_limit : int, optional
            Number of recent bars per stock.
        """
        params: dict[str, Any] = {}
        if market is not None:
            params["market"] = market
        if symbol_suffix is not None:
            params["symbol_suffix"] = symbol_suffix
        if symbols is not None:
            params["symbols"] = symbols
        if kline_t is not None:
            params["kline_t"] = kline_t
        if start_time is not None:
            params["start_time"] = normalize_naive_iso_datetime(start_time)
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if window_limit is not None:
            params["window_limit"] = window_limit
        return self._get(
            "/api/qdata/v1/stock/kline_interval_stat",
            cast_to=StockKlineIntervalStatResponse,
            options={"params": params},
        )

    @deprecated("get_stocks_market_summary is deprecated; It will be removed soon.")
    def get_stocks_market_summary(
        self,
        *,
        symbol: str,
        page: int | None = None,
        size: int | None = None,
        limit: int | None = None,
        order_by: str | None = None,
        order_type: str | None = None,
        include_fields: List[str] | None = None,
        interval: str | None = None,
        adj_price: bool | None = None,
        start: str | None = None,
        end: str | None = None,
    ) -> StocksMarketSummaryResponse:
        """Retrieve stock historical price, volume and other market data summary.

        Parameters
        ----------
        symbol : str
            Stock ticker symbol (e.g., 'AAPL').
        page : int, optional
            Page number for pagination.
        size : int, optional
            Number of items per page.
        limit : int, optional
            Maximum number of records to return.
        order_by : str, optional
            Field name to sort by.
        order_type : str, optional
            Sort order: 'ASC' or 'DESC'.
        include_fields : list of str, optional
            List of specific fields to include.
        interval : str, optional
            Time interval for market data bars.
        adj_price : bool, optional
            Whether to return price-adjusted data.
        start : str, optional
            Start date for historical data.
        end : str, optional
            End date for historical data.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if page is not None:
            params["page"] = page
        if size is not None:
            params["size"] = size
        if limit is not None:
            params["limit"] = limit
        if order_by is not None:
            params["order_by"] = order_by
        if order_type is not None:
            params["order_type"] = order_type
        if include_fields is not None:
            params["include_fields"] = include_fields
        if interval is not None:
            params["interval"] = interval
        if adj_price is not None:
            params["adj_price"] = adj_price
        if start is not None:
            params["start"] = start
        if end is not None:
            params["end"] = end
        return self._get(
            "/api/qdata/v1/stocks/market-summary",
            cast_to=StocksMarketSummaryResponse,
            options={"params": params},
        )

    def get_event_remind(
        self,
        *,
        symbol: str,
        page: int | None = None,
        page_size: int | None = None,
    ) -> StockEventRemindResponse:
        """Retrieves important upcoming events to remind for a stock.

        Parameters
        ----------
        symbol : str
            Target stock ticker symbol.
        page : int, optional
            Page number.
        page_size : int, optional
            Number of elements per page.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if page is not None:
            params["page"] = page
        if page_size is not None:
            params["page_size"] = page_size
        return self._get(
            "/api/qdata/v1/stock/event_remind",
            cast_to=StockEventRemindResponse,
            options={"params": params},
        )

    events = get_event_remind

    def get_fin_indicators(
        self,
        *,
        symbol: str | List[str] | None = None,
        report_type: str | None = None,
        end_date: str | None = None,
        public_date: str | None = None,
        limit: int | None = None,
    ) -> StockFinIndicatorsResponse:
        """Retrieves main financial indicators for a stock.

        Parameters
        ----------
        symbol : str or list of str, optional
            Target stock ticker symbol, list of tickers, or comma-separated tickers.
        report_type : str, optional
            Financial report type filter.
        end_date : str, optional
            ISO-8601 end date.
        public_date : str, optional
            Announcement release date filter.
        limit : int, optional
            Max records.
        """
        params: dict[str, Any] = {}
        if symbol is not None:
            symbol_val = ",".join(symbol) if isinstance(symbol, (list, tuple, set)) else symbol
            params["symbol"] = symbol_val
        if report_type is not None:
            params["report_type"] = report_type
        if end_date is not None:
            params["end_date"] = end_date
        if public_date is not None:
            params["public_date"] = public_date
        if limit is not None:
            params["limit"] = limit
        return self._get(
            "/api/qdata/v1/stock/fin_indicators",
            cast_to=StockFinIndicatorsResponse,
            options={"params": params},
        )

    fin_indicators = get_fin_indicators

    def get_balance_sheet_statement(
        self,
        *,
        symbol: str | list[str],
        report_type: ReportType | None = None,
        end_date: str | None = None,
        limit: int | None = None,
    ) -> StockBalanceSheetStatementResponse:
        """Retrieves balance sheet statements for one or more stocks.

        Parameters
        ----------
        symbol : str or list of str
            Target stock ticker, list of tickers, or comma-separated tickers
            (up to 100 symbols).
        report_type : str, optional
            Report type: ``accumulate`` for cumulative reports, or ``year`` /
            ``annual`` for annual reports.
        end_date : str, optional
            Return records whose financial report end date is on or before this date.
        limit : int, optional
            Maximum number of most recent records per symbol (server default: 1).
        """
        return self._get(
            "/api/qdata/v1/stock/balance_sheet",
            cast_to=StockBalanceSheetStatementResponse,
            options={
                "params": _build_statement_params(
                    symbol=symbol,
                    report_type=report_type,
                    end_date=end_date,
                    limit=limit,
                )
            },
        )

    balance_sheet = get_balance_sheet_statement

    def get_income_statement(
        self,
        *,
        symbol: str | list[str],
        report_type: ReportType | None = None,
        end_date: str | None = None,
        limit: int | None = None,
    ) -> StockIncomeStatementResponse:
        """Retrieves income statements for one or more stocks.

        Parameters
        ----------
        symbol : str or list of str
            Target stock ticker, list of tickers, or comma-separated tickers
            (up to 100 symbols).
        report_type : str, optional
            Report type: ``accumulate`` for cumulative reports, or ``year`` /
            ``annual`` for annual reports.
        end_date : str, optional
            Return records whose financial report end date is on or before this date.
        limit : int, optional
            Maximum number of most recent records per symbol (server default: 1).
        """
        return self._get(
            "/api/qdata/v1/stock/income_statement",
            cast_to=StockIncomeStatementResponse,
            options={
                "params": _build_statement_params(
                    symbol=symbol,
                    report_type=report_type,
                    end_date=end_date,
                    limit=limit,
                )
            },
        )

    income_statement = get_income_statement

    def get_cashflow_statement(
        self,
        *,
        symbol: str | list[str],
        report_type: ReportType | None = None,
        end_date: str | None = None,
        limit: int | None = None,
    ) -> StockCashflowStatementResponse:
        """Retrieves cash flow statements for one or more stocks.

        Parameters
        ----------
        symbol : str or list of str
            Target stock ticker, list of tickers, or comma-separated tickers
            (up to 100 symbols).
        report_type : str, optional
            Report type: ``accumulate`` for cumulative reports, or ``year`` /
            ``annual`` for annual reports.
        end_date : str, optional
            Return records whose financial report end date is on or before this date.
        limit : int, optional
            Maximum number of most recent records per symbol (server default: 1).
        """
        return self._get(
            "/api/qdata/v1/stock/cashflow_statement",
            cast_to=StockCashflowStatementResponse,
            options={
                "params": _build_statement_params(
                    symbol=symbol,
                    report_type=report_type,
                    end_date=end_date,
                    limit=limit,
                )
            },
        )

    cashflow_statement = get_cashflow_statement

    def get_fin_calendar(
        self,
        *,
        page: int | None = None,
        size: int | None = None,
        order_by: str | None = None,
        order_type: str | None = None,
        fuzzy: str | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        item_type: Literal[999, 1002, 1003, 1004] | None = None,
        market: str | None = None,
        symbol: str | None = None,
    ) -> StockFinCalendarResponse:
        """Query the stock financial calendar."""
        params: dict[str, Any] = {}
        for name, value in (
            ("page", page),
            ("size", size),
            ("order_by", order_by),
            ("order_type", order_type),
            ("fuzzy", fuzzy),
            ("item_type", item_type),
            ("market", market),
            ("symbol", symbol),
        ):
            if value is not None:
                params[name] = value
        if start_time is not None:
            params["start_time"] = normalize_naive_iso_datetime(start_time)
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        return self._get(
            "/api/qdata/v1/stock/fin_calendar",
            cast_to=StockFinCalendarResponse,
            options={"params": params},
        )

    fin_calendar = get_fin_calendar

    def get_main_income(
        self,
        *,
        symbol: str,
        page: int | None = None,
        page_size: int | None = None,
    ) -> StockMainIncomeResponse:
        """Retrieves main business income structure for a stock.

        Parameters
        ----------
        symbol : str
            Target stock ticker symbol.
        page : int, optional
            Page number.
        page_size : int, optional
            Number of elements per page.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if page is not None:
            params["page"] = page
        if page_size is not None:
            params["page_size"] = page_size
        return self._get(
            "/api/qdata/v1/stock/main_income",
            cast_to=StockMainIncomeResponse,
            options={"params": params},
        )

    main_income = get_main_income

    def get_stock_features(
        self,
        *,
        symbol: str | list[str],
        start_trading_date: date | None = None,
        end_trading_date: date | None = None ,
        stat_type: str = 'ttm',
        feature_type: str = 'all'
    ) -> FeaturesResponse:
        """
        query stock features with multi symbols, start_date, end_date, stat_type, feature_type
        return a dict with key as symbol, value as list of features

        Parameters
        ----------
        
        - stat_type : str
            ttm | annual | accumulate.  default ttm.
        - feature_type : str
            all | price | financial.  default all. price return only price features, financial only financial features

        """
        symbol_val = ",".join(symbol) if isinstance(symbol, (list, tuple, set)) else symbol

        params: dict[str, Any] = {"symbol" : symbol_val, "stat_type" : stat_type, "feature_type" : feature_type}
        
        if start_trading_date is not None:
            params["start_trading_date"] = start_trading_date
        if end_trading_date is not None:
            params["end_trading_date"] = end_trading_date
        return self._get(
            "/api/qdata/v1/stock/features",
            cast_to=FeaturesResponse,
            options={"params": params},
        )

    stock_features = get_stock_features

class AsyncStocks(AsyncAPIResource):

    @deprecated("get_competitors is deprecated; It will be removed soon.")
    async def get_competitors(self, *, symbol: str, limit: int | None = None) -> CompetitorsResponse:
        """Retrieves competitor symbols list for a stock asynchronously.

        Parameters
        ----------
        symbol : str
            Target stock ticker symbol (e.g. AAPL).
        limit : int, optional
            Max competitors count.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if limit is not None:
            params["limit"] = limit
        return await self._get(
            "/api/qdata/v1/stocks/competitors",
            cast_to=CompetitorsResponse,
            options={"params": params},
        )

    @deprecated("get_risk_metrics is deprecated; It will be removed soon.")
    async def get_risk_metrics(
        self,
        *,
        symbol: str,
        page: int | None = None,
        size: int | None = None,
        limit: int | None = None,
        order_by: str | None = None,
        order_type: str | None = None,
        include_fields: List[str] | None = None,
        lookback: int | None = None,
        benchmark_ticker: str | None = None,
    ) -> RiskMetricsResponse:
        """Retrieves risk metrics for a stock asynchronously.

        Parameters
        ----------
        symbol : str
            Target stock ticker.
        page : int, optional
            Page number.
        size : int, optional
            Elements per page.
        limit : int, optional
            Max records.
        order_by : str, optional
            Sorting field.
        order_type : str, optional
            Sort direction.
        include_fields : list of str, optional
            Specific fields to return.
        lookback : int, optional
            Lookback period length.
        benchmark_ticker : str, optional
            Ticker to calculate beta against.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if page is not None:
            params["page"] = page
        if size is not None:
            params["size"] = size
        if limit is not None:
            params["limit"] = limit
        if order_by is not None:
            params["order_by"] = order_by
        if order_type is not None:
            params["order_type"] = order_type
        if include_fields is not None:
            params["include_fields"] = include_fields
        if lookback is not None:
            params["lookback"] = lookback
        if benchmark_ticker is not None:
            params["benchmark_ticker"] = benchmark_ticker
        return await self._get(
            "/api/qdata/v1/stocks/risk-metrics",
            cast_to=RiskMetricsResponse,
            options={"params": params},
        )

    @deprecated("get_market_history is deprecated; It will be removed soon.")
    async def get_market_history(
        self,
        *,
        symbol: str,
        page: int | None = None,
        size: int | None = None,
        limit: int | None = None,
        order_by: str | None = None,
        order_type: str | None = None,
        include_fields: List[str] | None = None,
        interval: str | None = None,
        adj_price: bool | None = None,
        start: str | None = None,
        end: str | None = None,
    ) -> MarketHistoryResponse:
        """Retrieves historical market data quotes asynchronously.

        Parameters
        ----------
        symbol : str
            Target stock ticker.
        page : int, optional
            Page number.
        size : int, optional
            Elements per page.
        limit : int, optional
            Max records.
        order_by : str, optional
            Sorting field.
        order_type : str, optional
            Sort direction.
        include_fields : list of str, optional
            Specific fields to return.
        interval : str, optional
            Interval size.
        adj_price : bool, optional
            Whether to use adjusted price.
        start : str, optional
            ISO-8601 start date.
        end : str, optional
            ISO-8601 end date.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if page is not None:
            params["page"] = page
        if size is not None:
            params["size"] = size
        if limit is not None:
            params["limit"] = limit
        if order_by is not None:
            params["order_by"] = order_by
        if order_type is not None:
            params["order_type"] = order_type
        if include_fields is not None:
            params["include_fields"] = include_fields
        if interval is not None:
            params["interval"] = interval
        if adj_price is not None:
            params["adj_price"] = adj_price
        if start is not None:
            params["start"] = start
        if end is not None:
            params["end"] = end
        return await self._get(
            "/api/qdata/v1/stocks/market",
            cast_to=MarketHistoryResponse,
            options={"params": params},
        )

    async def get_quote(self, *, symbols: List[str] | None = None) -> CurrentQuoteResponse:
        """Retrieves the current quote pricing asynchronously.

        Parameters
        ----------
        symbols : list of str, optional
            Specific stock tickers to query.
        """
        params: dict[str, Any] = {}
        if symbols is not None:
            params["symbols"] = ",".join(symbols)
        return await self._get(
            "/api/qdata/v1/stocks/current_quote",
            cast_to=CurrentQuoteResponse,
            options={"params": params},
        )

    quote = get_quote

    async def post_quote(self, *, body: dict[str, Any]) -> CurrentQuoteResponse:
        """Submits a payload to retrieve stock quotes asynchronously.

        Parameters
        ----------
        body : dict
            Request body payload.
        """
        return await self._post(
            "/api/qdata/v1/stocks/current_quote",
            cast_to=CurrentQuoteResponse,
            options={"json": body},
        )

    @deprecated("get_financials is deprecated; It will be removed soon.")
    async def get_financials(
        self,
        *,
        symbol: str | None = None,
        lookback: int | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> FinancialsResponse:
        """Retrieves fundamentals financial records asynchronously.

        Parameters
        ----------
        symbol : str, optional
            Target stock ticker.
        lookback : int, optional
            Lookback period size.
        start_date : str, optional
            ISO-8601 start date.
        end_date : str, optional
            ISO-8601 end date.
        """
        params: dict[str, Any] = {}
        if symbol is not None:
            params["symbol"] = symbol
        if lookback is not None:
            params["lookback"] = lookback
        if start_date is not None:
            params["start_date"] = start_date
        if end_date is not None:
            params["end_date"] = end_date
        return await self._get(
            "/api/qdata/v1/stocks/financials",
            cast_to=FinancialsResponse,
            options={"params": params},
        )

    async def get_history_quote(
        self,
        *,
        symbol: str | None = None,
        end_time: str | None = None,
        limit: int | None = None,
    ) -> MarketHistoryResponse:
        """Retrieves history quotes for a stock asynchronously.

        Parameters
        ----------
        symbol : str, optional
            Target stock ticker.
        end_time : str, optional
            ISO-8601 end time.
        limit : int, optional
            Max records.
        """
        params: dict[str, Any] = {}
        if symbol is not None:
            params["symbol"] = symbol
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if limit is not None:
            params["limit"] = limit
        return await self._get(
            "/api/qdata/v1/stocks/history_quote",
            cast_to=MarketHistoryResponse,
            options={"params": params},
        )

    @deprecated("get_info is deprecated; use get_ystock_info instead, It will be removed soon.")
    async def get_info(self, *, symbol: str | None = None) -> StockInfoResponse:
        """Retrieves general stock basic info asynchronously.

        Parameters
        ----------
        symbol : str, optional
            Target stock ticker symbol.
        """
        params: dict[str, Any] = {}
        if symbol is not None:
            params["symbol"] = symbol
        return await self._get(
            "/api/qdata/v1/stocks",
            cast_to=StockInfoResponse,
            options={"params": params},
        )

    async def get_news(
        self,
        *,
        symbol: str,
        page: int | None = None,
        page_size: int | None = None,
    ) -> StockNewsResponse:
        """Retrieves news articles related to a stock asynchronously.

        Parameters
        ----------
        symbol : str
            Target stock ticker symbol.
        page : int, optional
            Page number.
        page_size : int, optional
            Number of elements per page.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if page is not None:
            params["page"] = page
        if page_size is not None:
            params["page_size"] = page_size
        return await self._get(
            "/api/qdata/v1/stocks/news",
            cast_to=StockNewsResponse,
            options={"params": params},
        )

    news = get_news

    @deprecated("get_sentiments is deprecated; It will be removed soon.")
    async def get_sentiments(
        self,
        *,
        symbol: str,
        page: int | None = None,
        size: int | None = None,
        limit: int | None = None,
        order_by: str | None = None,
        order_type: str | None = None,
        include_fields: List[str] | None = None,
    ) -> StockSentimentResponse:
        """Retrieves sentiment score evaluations asynchronously.

        Parameters
        ----------
        symbol : str
            Target stock ticker symbol.
        page : int, optional
            Page number.
        size : int, optional
            Elements per page.
        limit : int, optional
            Max records.
        order_by : str, optional
            Sorting field.
        order_type : str, optional
            Sort direction.
        include_fields : list of str, optional
            Specific fields to return.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if page is not None:
            params["page"] = page
        if size is not None:
            params["size"] = size
        if limit is not None:
            params["limit"] = limit
        if order_by is not None:
            params["order_by"] = order_by
        if order_type is not None:
            params["order_type"] = order_type
        if include_fields is not None:
            params["include_fields"] = include_fields
        return await self._get(
            "/api/qdata/v1/stocks/sentiments",
            cast_to=StockSentimentResponse,
            options={"params": params},
        )

    async def get_ystock_info(
        self,
        *,
        symbols: str | None = None,
        market: str | None = None,
        full_exchange_name: str | None = None,
        sector: str | None = None,
        industry: str | None = None,
        only_simple_fields: bool | None = None,
        return_field_list: str | None = None,
    ) -> YStockInfoResponse:
        """Query multi stock trading stock info by market/industry/sector filters or symbols list asynchronously.

        Parameters
        ----------
        symbols : str, optional
            Multi symbol separated by comma.
        market : str, optional
            Stock market, e.g., cn/us/hk.
        full_exchange_name : str, optional
            Full exchange name.
        sector : str, optional
            Sector name.
        industry : str, optional
            Industry name.
        only_simple_fields : bool, optional
            Return only standard basic fields if True.
        return_field_list : str, optional
            Specify return fields separated by comma.
        """
        params: dict[str, Any] = {}
        if symbols is not None:
            params["symbols"] = symbols
        if market is not None:
            if market == "sh":
                market = "cn"
            params["market"] = market
        if full_exchange_name is not None:
            params["full_exchange_name"] = full_exchange_name
        if sector is not None:
            params["sector"] = sector
        if industry is not None:
            params["industry"] = industry
        if only_simple_fields is not None:
            params["only_simple_fields"] = only_simple_fields
        if return_field_list is not None:
            params["return_field_list"] = return_field_list
        return await self._get(
            "/api/qdata/v1/stock/ystock_info",
            cast_to=YStockInfoResponse,
            options={"params": params},
        )

    list = get_ystock_info

    async def get_klines(
        self,
        symbols: list[str],
        *,
        start: datetime | None = None,
        end: datetime | None = None,
        fields: list[str] | None = None,
        limit_per_symbol: int | None = None,
        adjust: str | None = None,
        kline_t: str | None = None,
        adjustment_reference_date: datetime | None = None,
    ) -> KlineBatchResult:
        """Asynchronously query one immutable local K-line snapshot."""
        data_source = getattr(self._client, "_data_source", None)
        if self._client.online or data_source is None or not hasattr(data_source, "get_klines"):
            raise OfflineDataNotAvailableError("get_klines() requires the offline snapshot data source")
        return await anyio.to_thread.run_sync(
            lambda: data_source.get_klines(
                symbols,
                start=start,
                end=end,
                fields=fields,
                limit_per_symbol=limit_per_symbol,
                adjust=adjust,
                kline_t=kline_t,
                adjustment_reference_date=adjustment_reference_date,
            )
        )

    async def get_kline(
        self,
        *,
        symbol: str | List[str],
        kline_t: str | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        price_adj_type: str | None = None,
        price_adj_date: str | None = None,
        limit: int | None = None,
    ) -> StockKlineResponse:
        """Query one or more stock daily K-line time series with price adjustments asynchronously.

        Parameters
        ----------
        symbol : str or list of str
            Target stock ticker, list of tickers, or comma-separated tickers (up to 100 symbols; for example, ``AAPL,MSFT`` or ``["AAPL", "MSFT"]``).
        kline_t : str, optional
            Bar interval duration.
        start_time : str, optional
            Start time window.
        end_time : str, optional
            End time window.
        price_adj_type : str, optional
            Adjustment type: pre, post, or none.
        price_adj_date : str, optional
            Adjustment reference date.
        limit : int, optional
            Maximum records per symbol.
        """
        symbol_val = ",".join(symbol) if isinstance(symbol, (list, tuple, set)) else symbol
        data_source = getattr(self._client, "_data_source", None)
        if not self._is_raw and not self._client.online and data_source is not None and hasattr(data_source, "get_klines"):
            warnings.warn(
                "Offline AsyncStocks.get_kline() is deprecated; use get_klines() for snapshot-aware batch queries.",
                DeprecationWarning,
                stacklevel=2,
            )
            symbols = [part.strip() for part in symbol_val.split(",") if part.strip()]
            batch = await self.get_klines(
                symbols,
                start=start_time,
                end=end_time,
                limit_per_symbol=limit,
                adjust=price_adj_type,
                kline_t=kline_t,
                adjustment_reference_date=price_adj_date,
            )
            response = StockKlineResponse(total_num=len(batch.rows), data=batch.rows)
            if getattr(self._client, "return_raw_data", False):
                return model_dump(response, exclude_unset=True)  # type: ignore[return-value]
            return response

        params: dict[str, Any] = {"symbol": symbol_val}
        if kline_t is not None:
            params["kline_t"] = kline_t
        if start_time is not None:
            params["start_time"] = normalize_naive_iso_datetime(start_time)
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if price_adj_type is not None:
            params["price_adj_type"] = price_adj_type
        if price_adj_date is not None:
            params["price_adj_date"] = normalize_naive_iso_datetime(price_adj_date)
        if limit is not None:
            params["limit"] = limit
        return await self._get(
            "/api/qdata/v1/stock/kline",
            cast_to=StockKlineResponse,
            options={"params": params},
        )

    kline = get_kline

    async def get_all_klines(
        self,
        *,
        symbols: List[str] | None = None,
        limit_per_symbol: int | None = None,
    ) -> List[StockKlineResponseItem]:
        """Deprecated compatibility wrapper for an explicitly bounded symbol set."""
        warnings.warn(
            "get_all_klines() no longer supports full-market loading; use get_klines().",
            DeprecationWarning,
            stacklevel=2,
        )
        if not symbols:
            raise ValueError("symbols must be provided; unbounded full-market K-line loading is disabled")
        return list(
            (
                await self.get_klines(
                    symbols,
                    limit_per_symbol=limit_per_symbol,
                )
            ).rows
        )

    async def get_all_klines_with_df(
        self,
        *,
        symbols: List[str] | None = None,
        limit_per_symbol: int | None = None,
    ) -> "pd.DataFrame":  # type: ignore
        """Deprecated DataFrame wrapper for an explicitly bounded symbol set."""
        warnings.warn(
            "get_all_klines_with_df() no longer supports full-market loading; use get_klines().",
            DeprecationWarning,
            stacklevel=2,
        )
        if not symbols:
            raise ValueError("symbols must be provided; unbounded full-market K-line loading is disabled")
        rows = (await self.get_klines(symbols, limit_per_symbol=limit_per_symbol)).rows
        return pd.DataFrame.from_records([model_dump(row, exclude_unset=True) for row in rows])

    async def get_kline_cs(
        self,
        *,
        market: str | None = None,
        symbol_suffix: str | None = None,
        symbols: str | None = None,
        kline_t: str | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        window_limit: int | None = None,
        quote_type:str = 'EQUITY',
    ) -> StockKlineCSResponse:
        """Query stock daily K-line cross sectional data asynchronously.

        Parameters
        ----------
        market : str, optional
            Target market code.
        quote_type: EQUTIY/STOCK ETF
        symbol_suffix : str, optional
            Suffix filter for symbols.
        symbols : str, optional
            Multi symbol separated by comma.
        kline_t : str, optional
            Bar interval duration.
        start_time : str, optional
            Start time window.
        end_time : str, optional
            End time window.
        window_limit : int, optional
            Number of recent bars per stock.
        """
        params: dict[str, Any] = {"quote_type":quote_type}
        if market is not None:
            params["market"] = market
        if symbol_suffix is not None:
            params["symbol_suffix"] = symbol_suffix
        if symbols is not None:
            params["symbols"] = symbols
        if kline_t is not None:
            params["kline_t"] = kline_t
        if start_time is not None:
            params["start_time"] = normalize_naive_iso_datetime(start_time)
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if window_limit is not None:
            params["window_limit"] = window_limit
        return await self._get(
            "/api/qdata/v1/stock/kline_cs",
            cast_to=StockKlineCSResponse,
            options={"params": params},
        )

    async def get_market_summary(self) -> StockMarketSummaryResponse:
        """Retrieves valuation market summaries across different stock markets asynchronously."""
        return await self._get("/api/qdata/v1/stock/market_summary", cast_to=StockMarketSummaryResponse)

    async def get_sector_industry_summary(self) -> StockSectorIndustrySummaryResponse:
        """Retrieves industry/sector valuation comparison summaries asynchronously."""
        return await self._get(
            "/api/qdata/v1/stock/sector_industry_summary",
            cast_to=StockSectorIndustrySummaryResponse,
        )

    async def get_kline_interval_stat(
        self,
        *,
        market: str | None = None,
        symbol_suffix: str | None = None,
        symbols: str | None = None,
        kline_t: str | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        window_limit: int | None = None,
    ) -> StockKlineIntervalStatResponse:
        """Query stock daily K-line cross sectional interval statistics asynchronously.

        Parameters
        ----------
        market : str, optional
            Target market code.
        symbol_suffix : str, optional
            Suffix filter for symbols.
        symbols : str, optional
            Multi symbol separated by comma.
        kline_t : str, optional
            Bar interval duration.
        start_time : str, optional
            Start time window.
        end_time : str, optional
            End time window.
        window_limit : int, optional
            Number of recent bars per stock.
        """
        params: dict[str, Any] = {}
        if market is not None:
            params["market"] = market
        if symbol_suffix is not None:
            params["symbol_suffix"] = symbol_suffix
        if symbols is not None:
            params["symbols"] = symbols
        if kline_t is not None:
            params["kline_t"] = kline_t
        if start_time is not None:
            params["start_time"] = normalize_naive_iso_datetime(start_time)
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        if window_limit is not None:
            params["window_limit"] = window_limit
        return await self._get(
            "/api/qdata/v1/stock/kline_interval_stat",
            cast_to=StockKlineIntervalStatResponse,
            options={"params": params},
        )

    @deprecated("get_stocks_market_summary is deprecated; It will be removed soon.")
    async def get_stocks_market_summary(
        self,
        *,
        symbol: str,
        page: int | None = None,
        size: int | None = None,
        limit: int | None = None,
        order_by: str | None = None,
        order_type: str | None = None,
        include_fields: List[str] | None = None,
        interval: str | None = None,
        adj_price: bool | None = None,
        start: str | None = None,
        end: str | None = None,
    ) -> StocksMarketSummaryResponse:
        """Retrieve stock historical price, volume and other market data summary asynchronously.

        Parameters
        ----------
        symbol : str
            Stock ticker symbol (e.g., 'AAPL').
        page : int, optional
            Page number for pagination.
        size : int, optional
            Number of items per page.
        limit : int, optional
            Maximum number of records to return.
        order_by : str, optional
            Field name to sort by.
        order_type : str, optional
            Sort order: 'ASC' or 'DESC'.
        include_fields : list of str, optional
            List of specific fields to include.
        interval : str, optional
            Time interval for market data bars.
        adj_price : bool, optional
            Whether to return price-adjusted data.
        start : str, optional
            Start date for historical data.
        end : str, optional
            End date for historical data.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if page is not None:
            params["page"] = page
        if size is not None:
            params["size"] = size
        if limit is not None:
            params["limit"] = limit
        if order_by is not None:
            params["order_by"] = order_by
        if order_type is not None:
            params["order_type"] = order_type
        if include_fields is not None:
            params["include_fields"] = include_fields
        if interval is not None:
            params["interval"] = interval
        if adj_price is not None:
            params["adj_price"] = adj_price
        if start is not None:
            params["start"] = start
        if end is not None:
            params["end"] = end
        return await self._get(
            "/api/qdata/v1/stocks/market-summary",
            cast_to=StocksMarketSummaryResponse,
            options={"params": params},
        )

    async def get_event_remind(
        self,
        *,
        symbol: str,
        page: int | None = None,
        page_size: int | None = None,
    ) -> StockEventRemindResponse:
        """Retrieves important upcoming events to remind for a stock asynchronously.

        Parameters
        ----------
        symbol : str
            Target stock ticker symbol.
        page : int, optional
            Page number.
        page_size : int, optional
            Number of elements per page.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if page is not None:
            params["page"] = page
        if page_size is not None:
            params["page_size"] = page_size
        return await self._get(
            "/api/qdata/v1/stock/event_remind",
            cast_to=StockEventRemindResponse,
            options={"params": params},
        )

    events = get_event_remind

    async def get_fin_indicators(
        self,
        *,
        symbol: str | List[str] | None = None,
        report_type: str | None = None,
        end_date: str | None = None,
        public_date: str | None = None,
        limit: int | None = None,
    ) -> StockFinIndicatorsResponse:
        """Retrieves main financial indicators for a stock asynchronously.

        Parameters
        ----------
        symbol : str or list of str, optional
            Target stock ticker symbol, list of tickers, or comma-separated tickers.
        report_type : str, optional
            Financial report type filter.
        end_date : str, optional
            ISO-8601 end date.
        public_date : str, optional
            Announcement release date filter.
        limit : int, optional
            Max records.
        """
        params: dict[str, Any] = {}
        if symbol is not None:
            symbol_val = ",".join(symbol) if isinstance(symbol, (list, tuple, set)) else symbol
            params["symbol"] = symbol_val
        if report_type is not None:
            params["report_type"] = report_type
        if end_date is not None:
            params["end_date"] = end_date
        if public_date is not None:
            params["public_date"] = public_date
        if limit is not None:
            params["limit"] = limit
        return await self._get(
            "/api/qdata/v1/stock/fin_indicators",
            cast_to=StockFinIndicatorsResponse,
            options={"params": params},
        )

    fin_indicators = get_fin_indicators

    async def get_balance_sheet_statement(
        self,
        *,
        symbol: str | list[str],
        report_type: ReportType | None = None,
        end_date: str | None = None,
        limit: int | None = None,
    ) -> StockBalanceSheetStatementResponse:
        """Retrieves balance sheet statements asynchronously.

        Parameters
        ----------
        symbol : str or list of str
            Target stock ticker, list of tickers, or comma-separated tickers
            (up to 100 symbols).
        report_type : str, optional
            Report type: ``accumulate`` for cumulative reports, or ``year`` /
            ``annual`` for annual reports.
        end_date : str, optional
            Return records whose financial report end date is on or before this date.
        limit : int, optional
            Maximum number of most recent records per symbol (server default: 1).
        """
        return await self._get(
            "/api/qdata/v1/stock/balance_sheet",
            cast_to=StockBalanceSheetStatementResponse,
            options={
                "params": _build_statement_params(
                    symbol=symbol,
                    report_type=report_type,
                    end_date=end_date,
                    limit=limit,
                )
            },
        )

    balance_sheet = get_balance_sheet_statement

    async def get_income_statement(
        self,
        *,
        symbol: str | list[str],
        report_type: ReportType | None = None,
        end_date: str | None = None,
        limit: int | None = None,
    ) -> StockIncomeStatementResponse:
        """Retrieves income statements asynchronously.

        Parameters
        ----------
        symbol : str or list of str
            Target stock ticker, list of tickers, or comma-separated tickers
            (up to 100 symbols).
        report_type : str, optional
            Report type: ``accumulate`` for cumulative reports, or ``year`` /
            ``annual`` for annual reports.
        end_date : str, optional
            Return records whose financial report end date is on or before this date.
        limit : int, optional
            Maximum number of most recent records per symbol (server default: 1).
        """
        return await self._get(
            "/api/qdata/v1/stock/income_statement",
            cast_to=StockIncomeStatementResponse,
            options={
                "params": _build_statement_params(
                    symbol=symbol,
                    report_type=report_type,
                    end_date=end_date,
                    limit=limit,
                )
            },
        )

    income_statement = get_income_statement

    async def get_cashflow_statement(
        self,
        *,
        symbol: str | list[str],
        report_type: ReportType | None = None,
        end_date: str | None = None,
        limit: int | None = None,
    ) -> StockCashflowStatementResponse:
        """Retrieves cash flow statements asynchronously.

        Parameters
        ----------
        symbol : str or list of str
            Target stock ticker, list of tickers, or comma-separated tickers
            (up to 100 symbols).
        report_type : str, optional
            Report type: ``accumulate`` for cumulative reports, or ``year`` /
            ``annual`` for annual reports.
        end_date : str, optional
            Return records whose financial report end date is on or before this date.
        limit : int, optional
            Maximum number of most recent records per symbol (server default: 1).
        """
        return await self._get(
            "/api/qdata/v1/stock/cashflow_statement",
            cast_to=StockCashflowStatementResponse,
            options={
                "params": _build_statement_params(
                    symbol=symbol,
                    report_type=report_type,
                    end_date=end_date,
                    limit=limit,
                )
            },
        )

    cashflow_statement = get_cashflow_statement

    async def get_fin_calendar(
        self,
        *,
        page: int | None = None,
        size: int | None = None,
        order_by: str | None = None,
        order_type: str | None = None,
        fuzzy: str | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        item_type: Literal[999, 1002, 1003, 1004] | None = None,
        market: str | None = None,
        symbol: str | None = None,
    ) -> StockFinCalendarResponse:
        """Query the stock financial calendar asynchronously."""
        params: dict[str, Any] = {}
        for name, value in (
            ("page", page),
            ("size", size),
            ("order_by", order_by),
            ("order_type", order_type),
            ("fuzzy", fuzzy),
            ("item_type", item_type),
            ("market", market),
            ("symbol", symbol),
        ):
            if value is not None:
                params[name] = value
        if start_time is not None:
            params["start_time"] = normalize_naive_iso_datetime(start_time)
        if end_time is not None:
            params["end_time"] = normalize_naive_iso_datetime(end_time)
        return await self._get(
            "/api/qdata/v1/stock/fin_calendar",
            cast_to=StockFinCalendarResponse,
            options={"params": params},
        )

    fin_calendar = get_fin_calendar

    async def get_main_income(
        self,
        *,
        symbol: str,
        page: int | None = None,
        page_size: int | None = None,
    ) -> StockMainIncomeResponse:
        """Retrieves main business income structure for a stock asynchronously.

        Parameters
        ----------
        symbol : str
            Target stock ticker symbol.
        page : int, optional
            Page number.
        page_size : int, optional
            Number of elements per page.
        """
        params: dict[str, Any] = {"symbol": symbol}
        if page is not None:
            params["page"] = page
        if page_size is not None:
            params["page_size"] = page_size
        return await self._get(
            "/api/qdata/v1/stock/main_income",
            cast_to=StockMainIncomeResponse,
            options={"params": params},
        )

    main_income = get_main_income

    async def get_stock_features(
        self,
        symbol: str | list[str],
        start_trading_date: date | None = None,
        end_trading_date: date | None = None ,
        stat_type: str = 'ttm',
        feature_type: str = 'all'
    ) -> FeaturesResponse:
        """
        query stock features with multi symbols, start_date, end_date, stat_type, feature_type
        return a dict with key as symbol, value as list of features

        Parameters
        ----------

        - stat_type : str
            ttm | annual | accumulate.  default ttm.
        - feature_type : str
            all | price | financial.  default all. price return only price features, financial only financial features

        """
        symbol_val = ",".join(symbol) if isinstance(symbol, (list, tuple, set)) else symbol

        params: dict[str, Any] = {"symbol" : symbol_val, "stat_type" : stat_type, "feature_type" : feature_type}

        if start_trading_date is not None:

            params["start_trading_date"] = start_trading_date
            
        if end_trading_date is not None:
            params["end_trading_date"] = end_trading_date

        return await self._get(
            "/api/qdata/v1/stock/features",
            cast_to=FeaturesResponse,
            options={"params": params},
        )

    stock_features = get_stock_features
