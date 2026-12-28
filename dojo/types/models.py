from __future__ import annotations

from datetime import date, datetime
from uuid import UUID
from typing import Any, Dict, List, Literal, Union
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from dojo._compat import PYDANTIC_V1
from dojo.types.snapshot import SnapshotMetadata
from dojo.types.research import (
    CardMetadata, CardQuestion, PrivateTag, ResearchMarks, ResultMetadata,
    ResultMetadataResponse, ResearchResponse, ResearchTopicTag, ResultReview, SignedReview,
)


class DojoModel(BaseModel):

    if not PYDANTIC_V1:
        model_config = ConfigDict(extra="allow")
    else:

        class Config:
            extra = "allow"


# --- Stocks ---
class CompetitorsResponse(DojoModel):
    symbol: str
    competitors: List[str]


class RiskMetricsResponse(DojoModel):
    symbol: str
    beta: float | None = None
    var: float | None = None
    sharpe: float | None = None
    metrics: Dict[str, Any] | None = None


class MarketHistoryResponse(DojoModel):
    symbol: str
    history: List[Dict[str, Any]]


class CurrentQuoteResponse(DojoModel):
    total_num: int
    data: List[Dict[str, Any]]


class FinancialsResponse(DojoModel):
    symbol: str
    financials: List[Dict[str, Any]]


class StockInfoResponse(DojoModel):
    symbol: str
    name: str | None = None
    exchange: str | None = None
    sector: str | None = None
    industry: str | None = None
    info: Dict[str, Any] | None = None


class StockNewsResponse(DojoModel):
    total_num: int
    data: List[Dict[str, Any]]


class StockSentimentResponse(DojoModel):
    symbol: str
    sentiment_score: float | None = None
    sentiments: List[Dict[str, Any]] | None = None


# --- Market Data ---
class BasicInfoResponse(DojoModel):
    exchange: str
    bz_type: str
    symbols: List[Dict[str, Any]]


class TickerResponse(DojoModel):
    exchange: str
    bz_type: str
    symbol: str | None = None
    price: float | None = None
    volume: float | None = None
    tickers: List[Dict[str, Any]] | None = None


class DepthResponse(DojoModel):
    exchange: str
    bz_type: str
    symbol: str | None = None
    bids: List[List[float]]
    asks: List[List[float]]
    timestamp: int | None = None


class KLineResponse(DojoModel):
    total_num: int
    data: List[Dict[str, Any]]


class MarkPriceResponse(DojoModel):
    exchange: str
    symbol: str | None = None
    mark_price: float
    funding_rate: float | None = None
    timestamp: int | None = None
    prices: List[Dict[str, Any]] | None = None


class FundingRateResponse(DojoModel):
    exchange: str
    symbol: str | None = None
    rates: List[Dict[str, Any]]


class TopLongShortResponse(DojoModel):
    exchange: str
    symbol: str | None = None
    long_short_ratio: float | None = None
    positions: List[Dict[str, Any]] | None = None


class VolatilityResponse(DojoModel):
    exchange: str
    symbol: str | None = None
    volatility: float | None = None
    history: List[Dict[str, Any]] | None = None


class IndicatorResponse(DojoModel):
    exchange: str
    symbol: str | None = None
    indicators: List[Dict[str, Any]]


class IndicesResponse(DojoModel):
    indices: List[Dict[str, Any]]


class InstrumentsResponse(DojoModel):
    instruments: List[Dict[str, Any]]


# --- Macro ---
class MacroNewsResponse(DojoModel):
    news: List[Dict[str, Any]]


class MacroMetricsResponse(DojoModel):
    metrics: List[Dict[str, Any]]


class MacroMetricMetaItem(DojoModel):
    country: str | None = None
    indicator_key: str | None = None
    indicator_name: str | None = None
    category: str | None = None
    update_frequency: str | None = None
    data_source: str | None = None
    unit: str | None = None
    description: str | None = None
    seasonal_adjustment: str | None = None
    series_id: str | None = None
    is_active: bool | None = None


class MacroMetricsMetaResponse(DojoModel):
    total_num: int
    data: List[MacroMetricMetaItem]


class MacroSentimentResponse(DojoModel):
    sentiments: List[Dict[str, Any]]


# --- Benchmark ---
class BenchmarkKLineResponse(DojoModel):
    total_num: int
    data: Union[List[Dict[str, Any]], Dict[str, List[Dict[str, Any]]]]


BenchmarkKlineResponse = BenchmarkKLineResponse


class BenchmarkPriceResponse(DojoModel):
    total_num: int
    data: List[Dict[str, Any]]


class BenchmarkPerformanceResponse(DojoModel):
    total_num: int
    data: List[Dict[str, Any]]


class BenchmarkCatalogResponse(DojoModel):
    total_num: int | None = None
    data: List[Dict[str, Any]] | None = None


# --- Concepts ---
class ConceptInfoResponse(DojoModel):
    concepts: List[Dict[str, Any]]


class ConceptConstituentsResponse(DojoModel):
    concept_id: str | None = None
    constituents: List[Dict[str, Any]]


class ConceptQuoteResponse(DojoModel):
    quotes: List[Dict[str, Any]]


# --- News ---
class NewsResponse(DojoModel):
    news: List[Dict[str, Any]]


class NewsScoreResponse(DojoModel):
    scores: List[Dict[str, Any]]


class NewsTitleResponse(DojoModel):
    titles: List[Dict[str, Any]]


class StockEventResponse(DojoModel):
    events: List[Dict[str, Any]]


class ExternalEventsResponse(DojoModel):
    events: List[Dict[str, Any]]


# --- User ---
class UserTraitsResponse(DojoModel):
    user_id: str | None = None
    traits: Dict[str, Any] | None = None
    success: bool | None = None


class UserAnalyticsResponse(DojoModel):
    success: bool
    message: str | None = None


# --- Sectors ---
class SectorsResponse(DojoModel):
    sectors: List[Dict[str, Any]]


class SectorMetricsResponse(DojoModel):
    metrics: List[Dict[str, Any]]


# --- Strategy ---
class StrategyDemoResponse(DojoModel):
    strategies: List[Dict[str, Any]]


class StrategyPerformanceResponse(DojoModel):
    strategy_id: str
    performance: List[Dict[str, Any]]


# --- Cache ---
class CacheResponse(DojoModel):
    success: bool
    message: str | None = None


# --- News (Added Endpoints) ---
class ExternalEventRelatedNodesResponse(DojoModel):
    event: Dict[str, Any]
    graph_root: Dict[str, Any]
    nodes: List[Dict[str, Any]] | None = None
    edges: List[Dict[str, Any]] | None = None
    meta: Dict[str, Any]


# --- Sector (Added Endpoints) ---
class SectorInfoListResponse(DojoModel):
    total_num: int
    data: List[Dict[str, Any]] | None = None


class SectorInfoCreateRequest(DojoModel):
    items: List[Dict[str, Any]]


class SectorInfoCreateResponse(DojoModel):
    created: int


class SectorSymbolRelationListResponse(DojoModel):
    total_num: int
    data: List[Dict[str, Any]] | None = None


class SectorSymbolRelationCreateRequest(DojoModel):
    items: List[Dict[str, Any]]


class SectorSymbolRelationCreateResponse(DojoModel):
    created: int


# --- Stocks (Added Endpoints) ---
class YStockInfoItem(DojoModel):
    ticker: str
    short_name: str | None = None
    long_name: str | None = None
    market: str | None = None
    full_exchange_name: str | None = None
    city: str | None = None
    zip: str | None = None
    country: str | None = None
    phone: str | None = None
    website: str | None = None
    fax: str | None = None
    industry: str | None = None
    sector: str | None = None


class YStockInfoResponse(DojoModel):
    total_num: int
    data: List[YStockInfoItem]


class StockKlineResponseItem(DojoModel):
    symbol: str | None = None
    kline_t: str | None = None
    bar_time: str
    open: float | None = None
    high: float | None = None
    low: float | None = None
    close: float | None = None
    vol: float | None = None
    amount: float | None = None
    change_p: float | None = None
    tr: float | None = None
    adj_factor_cum: float | None = 1.0
    dividends: float | None = None
    splits: float | None = None

class StockKlineResponseItemV2(DojoModel):
    kline_t: str | None = None
    bar_time: str
    open: float | None = None
    high: float | None = None
    low: float | None = None
    close: float | None = None
    vol: float | None = None
    amount: float | None = None
    change_p: float | None = None
    tr: float | None = None
    adj_factor_cum: float | None = 1.0
    dividends: float | None = None
    splits: float | None = None

class Kline(StockKlineResponseItem):
    """One stock K-line row returned by the snapshot-aware batch API."""


class KlineBatchResult(DojoModel):
    rows: List[Kline]
    snapshot: SnapshotMetadata


class StockKlineResponse(DojoModel):
    total_num: int
    data: Union[List[StockKlineResponseItem], Dict[str, List[StockKlineResponseItemV2]]]


class StockKlineCSResponse(DojoModel):
    total_num: int
    data: Dict[str,List[Dict[str,Any]]] | List[Dict[str, Any]]


class StockMarketSummaryResponse(DojoModel):
    total_num: int
    summary: Dict[str, Any]


class StockSectorIndustrySummaryResponse(DojoModel):
    total_num: int
    summary: Dict[str, Any]


class StockKlineIntervalStatResponse(DojoModel):
    total_num: int
    stats: List[Dict[str, Any]]


class StocksMarketSummaryItem(DojoModel):
    ticker: str
    summary: str


class StocksMarketSummaryResponse(DojoModel):
    total_num: int
    data: List[StocksMarketSummaryItem]


# --- Stocks (OpenAPI sync: events / financial calendar and statements) ---
class StockEventRemindResponse(DojoModel):
    total_num: int | None = None
    data: List[Dict[str, Any]] | None = None


class StockFinIndicatorsResponse(DojoModel):
    total_num: int | None = None
    data: Union[List[Dict[str, Any]], Dict[str, List[Dict[str, Any]]]] | None = None


class StockFinCalendarResponse(DojoModel):
    total_num: int | None = None
    data: List[Dict[str, Any]] | None = None


class StockMainIncomeResponse(DojoModel):
    total_num: int | None = None
    data: List[Dict[str, Any]] | None = None


class StockBalanceSheetStatementResponse(DojoModel):
    total_num: int | None = None
    data: list[dict[str, Any]] | dict[str, list[dict[str, Any]]] | None = None


class StockIncomeStatementResponse(DojoModel):
    total_num: int | None = None
    data: list[dict[str, Any]] | dict[str, list[dict[str, Any]]] | None = None


class StockCashflowStatementResponse(DojoModel):
    total_num: int | None = None
    data: list[dict[str, Any]] | dict[str, list[dict[str, Any]]] | None = None


# --- Forex ---
class ForexCurrentQuoteResponse(DojoModel):
    total_num: int
    data: List[Dict[str, Any]]


class ForexKlineResponse(DojoModel):
    total_num: int
    data: List[Dict[str, Any]]


class ForexSymbolListResponse(DojoModel):
    total_num: int
    data: List[Dict[str, Any]]


# --- Market datasets / legacy sector precomputed compatibility ---
class DatasetResponse(DojoModel):
    data: List[Dict[str, Any]] | None = None
    meta: Dict[str, Any] | None = None
    total_num: int | None = None


class DatasetWriteRequest(DojoModel):
    observations: List[Dict[str, Any]] = Field(min_length=1, max_length=10000)


class StrictDojoModel(DojoModel):
    if not PYDANTIC_V1:
        model_config = ConfigDict(extra="forbid")
    else:

        class Config:
            extra = "forbid"


class ConstituentsObservation(StrictDojoModel):
    trade_date: date
    level1_id: int
    level2_id: int
    level3_id: int
    market: str
    ticker: str
    role: str
    market_cap: float | None = None
    pe: float | None = None


class ConstituentsQuery(StrictDojoModel):
    trade_date: date | None = None
    market: str | None = None
    level1_id: int | None = None
    level2_id: int | None = None
    level3_id: int | None = None
    ticker: str | None = None
    role: str | None = None
    limit: int = Field(default=100, ge=1, le=5000)
    offset: int = Field(default=0, ge=0)


class ConstituentWriteRequest(StrictDojoModel):
    observations: List[ConstituentsObservation] = Field(min_length=1, max_length=10000)


class ConstituentsDeleteRequest(StrictDojoModel):
    market: str
    level1_id: int
    level2_id: int
    level3_id: int
    ticker: str
    role: str


class SectorDailyObservation(StrictDojoModel):
    trade_date: date
    market: str
    level1_id: int
    level2_id: int
    level3_id: int
    scope: str | None = None
    member_count: int | None = None
    member_count_with_return: int | None = None
    total_market_cap: float | None = None
    effective_weight_sum: float | None = None
    weighted_pe: float | None = None
    index_level: float | None = None
    daily_return_pct: float | None = None


class SectorDailyQuery(StrictDojoModel):
    market: str = Field(min_length=2, max_length=8)
    start_date: date
    end_date: date | None = None
    limit: int = Field(default=1000, ge=1, le=10000)
    offset: int = Field(default=0, ge=0)
    scope: str | None = None
    level1_id: int | None = None
    level2_id: int | None = None
    level3_id: int | None = None


class SectorDailyWriteRequest(StrictDojoModel):
    observations: List[SectorDailyObservation] = Field(min_length=1, max_length=10000)


class SectorDailyDeleteRequest(StrictDojoModel):
    trade_date: date
    market: str
    level1_id: int
    level2_id: int
    level3_id: int
    scope: str | None = None


class TickerDailyObservation(StrictDojoModel):
    market: str
    ticker: str
    trade_date: date
    close: float | None = None
    daily_return_pct: float | None = None
    cumulative_return_pct: float | None = None


class TickerDailyQuery(StrictDojoModel):
    market: str = Field(min_length=2, max_length=8)
    start_date: date
    end_date: date | None = None
    limit: int = Field(default=1000, ge=1, le=10000)
    offset: int = Field(default=0, ge=0)
    ticker: str | None = None


class TickerDailyWriteRequest(StrictDojoModel):
    observations: List[TickerDailyObservation] = Field(min_length=1, max_length=10000)


class TickerDailyDeleteRequest(StrictDojoModel):
    trade_date: date
    market: str
    ticker: str


class DatasetWriteResponse(DojoModel):
    data: Dict[str, Any] | None = None
    meta: Dict[str, Any] | None = None


class SectorPrecomputedConstituentsResponse(DatasetResponse):
    pass


class SectorPrecomputedDailyResponse(DatasetResponse):
    pass


class SectorPrecomputedTickerDailyResponse(DatasetResponse):
    pass


class SectorPrecomputedFundamentalsPeriodResponse(DatasetResponse):
    pass


class SectorPrecomputedMarketBenchmarkDailyResponse(DatasetResponse):
    pass


class SectorPrecomputedSectorAlphaFactorsDailyResponse(DatasetResponse):
    pass


class SectorPrecomputedTickerAlphaFactorsDailyResponse(DatasetResponse):
    pass


class SectorPrecomputedSectorHorizonMetricsResponse(DatasetResponse):
    pass


class SectorPrecomputedThemeStateDailyResponse(DatasetResponse):
    pass


class SectorMoverItem(DojoModel):
    rank: int
    sector: Dict[str, Any]
    level1_id: int
    level2_id: int
    level3_id: int
    change_percent: float
    absolute_change_percent: float
    total_market_cap: float
    effective_member_count: int


class SectorMoversMarket(DojoModel):
    as_of: str | None = None
    items: List[SectorMoverItem] = Field(default_factory=list)


class SectorMoversResponse(DojoModel):
    markets: Dict[str, SectorMoversMarket] = Field(default_factory=dict)


# --- Analysis ---
class AnalysisMarketDynamicsResponse(DojoModel):
    total_num: int | None = None
    data: List[Dict[str, Any]] | None = None


class AnalysisTopicDiscoveriesResponse(DojoModel):
    total_num: int | None = None
    data: List[Dict[str, Any]] | None = None


class ResearchRequestModel(DojoModel):
    if not PYDANTIC_V1:
        model_config = ConfigDict(extra="forbid")
    else:

        class Config:
            extra = "forbid"

    @field_validator("extra", check_fields=False)
    @classmethod
    def check_research_extra(cls, value):
        reserved = {"card_metadata", "result_metadata", "result_review", "signing", "signed_revision"}
        if reserved.intersection(value or {}):
            raise ValueError("Research fields cannot be stored in extra")
        return value


class ResearchObservationWindow(DojoModel):
    start_date: str
    end_date: str


class ResearchTimelineItem(DojoModel):
    event_uid: str
    event_time: str
    impact: Literal["strengthen", "weaken"]
    title: str
    summary: str
    source_payload: Dict[str, Any] | None = None
    extra: Dict[str, Any] = Field(default_factory=dict)


class ResearchTimelineResponse(ResearchTimelineItem):
    id: int
    research_uid: str
    position: int


class ResearchResultSnapshotRequest(ResearchRequestModel, ResearchMarks):
    result_metadata: ResultMetadata | None = None
    review: SignedReview | None = None
    expected_revision: int | None = Field(default=None, strict=True, gt=0)
    generation_source: Literal["ai", "manual"] | None = None

    @model_validator(mode="after")
    def check_review(self):
        if any(k in self.model_fields_set and getattr(self, k) is None for k in ("result_metadata", "review", "generation_source")):
            raise ValueError("Omit unset research metadata, review or generation_source")
        if self.expected_revision is not None and not self.review:
            raise ValueError("expected_revision requires a signed append")
        return self

    research_uid: str | None = None
    source_lang: str | None = Field(default=None, max_length=32, pattern=r"^[A-Za-z]{2,8}(-[A-Za-z0-9]{1,8})*$")
    task_name: str
    title: str = Field(default="", max_length=512)
    description: str = ""
    observation_window: ResearchObservationWindow
    probability_tier: str | None = None
    probability_pct: int | None = Field(default=None, ge=0, le=100)
    outcome: str = Field(description="HTML version of the research report.")
    outcome_markdown: str = Field(min_length=1, pattern=r"\S", description="Required non-blank Markdown version of the same research report.")
    thumbnail_base64: str | None = Field(default=None, description="Base64-encoded thumbnail cover image.")
    timeline: List[ResearchTimelineItem] = Field(default_factory=list)
    used_event_uids: List[str] = Field(default_factory=list)
    generation_time: str
    job_run_id: str
    extra: Dict[str, Any] = Field(default_factory=dict)


class ResearchCreateRequest(ResearchRequestModel):
    research_uid: str = Field(min_length=1, max_length=128)
    generation_source: Literal["ai", "manual"] = "ai"
    research_type: str | None = Field(default=None, max_length=64)
    title: str
    description: str
    observation_window: ResearchObservationWindow | None = None
    sector_id: int | None = Field(default=None, gt=0)
    status: Literal["tracking", "untracked"] = "untracked"
    impact: Literal["medium", "high", "severe"] | None = None
    card_metadata: CardMetadata | None = None
    visibility: Literal["private", "public"] = "private"
    owner_user_id: str | None = None
    timeline_source: Literal["producer", "manual"] = "producer"
    extra: Dict[str, Any] = Field(default_factory=dict)
    initial_result: ResearchResultSnapshotRequest | None = None

    @model_validator(mode="after")
    def check_card(self):
        if "card_metadata" in self.model_fields_set and self.card_metadata is None:
            raise ValueError("Omit card_metadata instead of sending null")
        if self.initial_result:
            if self.observation_window != self.initial_result.observation_window:
                raise ValueError("initial_result requires the same observation_window as its card")
            self.initial_result.check_write(update=False)
            if self.initial_result.review and (not self.card_metadata or self.visibility != "private"):
                raise ValueError("Signed creation requires card_metadata and a private card")
        return self


class ResearchUpdateRequest(ResearchRequestModel):
    generation_source: Literal["ai", "manual"] = "ai"
    card_metadata: CardQuestion | None = None
    user_tag_ids: list[UUID] | None = Field(default=None, max_length=16)
    research_type: str | None = Field(default=None, max_length=64)
    title: str | None = Field(default=None, min_length=1, max_length=512)
    description: str | None = Field(default=None, min_length=1)
    observation_window: ResearchObservationWindow | None = None
    sector_id: int | None = Field(default=None, gt=0)
    status: Literal["tracking", "untracked"] | None = None
    impact: Literal["medium", "high", "severe"] | None = None
    visibility: Literal["private", "public"] | None = None
    extra: Dict[str, Any] | None = None

    @model_validator(mode="after")
    def check_fields(self):
        fields = self.model_fields_set
        if not fields:
            raise ValueError("Empty card update")
        if "user_tag_ids" in fields:
            if fields != {"user_tag_ids"}:
                raise ValueError("Personal tags require a separate update")
            if self.user_tag_ids is None or len(set(self.user_tag_ids)) != len(self.user_tag_ids):
                raise ValueError("Expected distinct tag IDs")
        if "card_metadata" in fields and self.card_metadata is None:
            raise ValueError("Omit card_metadata instead of sending null")
        return self


class ResearchTimelineReplaceRequest(ResearchRequestModel):
    items: List[ResearchTimelineItem] = Field(default_factory=list)


class ResearchSectorResponse(DojoModel):
    id: int
    name: str
    name_alias: str | None = None
    description: str | None = None
    description_alias: str | None = None
    level: int
    parent_id: int | None = None
    sensitivity: str | None = None
    properties: Any = None
    extra: Dict[str, Any] = Field(default_factory=dict)


class ResearchResultResponse(DojoModel, ResearchResponse):
    result_review: ResultReview | None = None
    generation_source: Literal["ai", "manual"] | None = None
    result_metadata: ResultMetadataResponse | None = None
    tags: list[ResearchTopicTag] = Field(default_factory=list)
    is_insight: bool = False
    can_edit_tags: bool = False
    thumbnail_url: str | None = None
    content_language: str | None = None
    result_id: int
    research_uid: str
    task_name: str
    title: str = ""
    description: str = ""
    observation_window: ResearchObservationWindow
    probability_tier: str | None = None
    probability_pct: int | None = None
    outcome: str | None = Field(default=None, description="HTML version of the research report when selected.")
    outcome_markdown: str | None = Field(default="", description="Markdown version of the same research report when selected.")
    thumbnail_base64: str | None = Field(default=None, description="Base64-encoded thumbnail cover image when selected.")
    generation_time: str
    job_run_id: str
    producer_payload: Dict[str, Any] = Field(default_factory=dict)
    extra: Dict[str, Any] = Field(default_factory=dict)


class ResearchCardResponse(DojoModel, ResearchResponse):
    generation_source: Literal["ai", "manual"] | None = None
    tags: list[ResearchTopicTag] = Field(default_factory=list)
    has_insight: bool = False
    card_metadata: CardQuestion | None = None
    my_tags: list[PrivateTag] | None = None
    signed_revision: int | None = None
    matched_result_id: int | None = None
    research_uid: str
    research_type: str | None = None
    title: str
    description: str
    observation_window: ResearchObservationWindow | None = Field(...)
    sector_id: int | None = Field(...)
    status: Literal["tracking", "untracked", "near_resolution"]
    impact: Literal["medium", "high", "severe"] | None = Field(...)
    visibility: Literal["private", "public"]
    owner_user_id: str
    timeline_source: Literal["producer", "manual"]
    extra: Dict[str, Any] = Field(default_factory=dict)
    related_sector: ResearchSectorResponse | None = None
    latest_result: ResearchResultResponse | None = None
    latest_probability_tier: str | None = None
    latest_probability_pct: int | None = None


class ResearchAggregateResponse(ResearchCardResponse):
    timeline: List[ResearchTimelineResponse] = Field(default_factory=list)


class ResearchListResponse(DojoModel, ResearchResponse):
    page: int
    size: int
    total_num: int
    total_page: int
    num: int
    data: List[ResearchCardResponse] = Field(default_factory=list)


class PublicResearchCardResponse(ResearchCardResponse):
    visibility: Literal["public"]
    is_editor_pick: bool


class PublicResearchListResponse(ResearchListResponse):
    data: List[PublicResearchCardResponse] = Field(default_factory=list)


class ResearchDeleteResponse(DojoModel):
    result: str = "success"
    research_uid: str


class ResearchResultListResponse(DojoModel, ResearchResponse):
    page: int
    size: int
    total_num: int
    total_page: int
    num: int
    data: List[ResearchResultResponse] = Field(default_factory=list)


class ResearchResultSummaryResponse(ResearchResultResponse):
    status: Literal["tracking", "untracked"]
    visibility: Literal["public", "private"]
    owner_user_id: str
    sector_id: int | None = None
    is_starred: bool = False
    is_pinned: bool = False
    star_count: int = 0
    view_count: int = 0


class ResearchResultSummaryListResponse(ResearchResultListResponse):
    page_by: Literal["result"]
    data: list[ResearchResultSummaryResponse]


class ResearchResultWriteResponse(DojoModel):
    result_id: int


def _normalize_sector_path_id(value: str) -> str:
    path = value.strip().strip("/")
    parts = path.split("/")
    if not path or any(not part.isdigit() or int(part) <= 0 for part in parts):
        raise ValueError("sector_path_id must contain positive integer IDs separated by '/'")
    if len(path) > 512:
        raise ValueError("sector_path_id must be at most 512 characters")
    return path


def _require_timezone_aware(value: datetime, field_name: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field_name} must include a UTC offset or timezone")


class SectorL2EventLocalizedText(ResearchRequestModel):
    en: str = Field(min_length=1)
    zh: str = Field(min_length=1)


class SectorL2EventPayload(ResearchRequestModel):
    title: SectorL2EventLocalizedText
    market: str = Field(min_length=1, max_length=16)
    kind_id: str = Field(min_length=1, max_length=64)
    summary: SectorL2EventLocalizedText
    tickers: List[str] = Field(default_factory=list, max_length=1000)
    evidence: List[str] = Field(min_length=1, max_length=1000)
    signal_type: str = Field(min_length=1, max_length=32)
    source_scope: str = Field(min_length=1, max_length=64)
    event_datetime: datetime

    @field_validator("tickers")
    @classmethod
    def normalize_tickers(cls, value: List[str]) -> List[str]:
        normalized = [ticker.strip() for ticker in value]
        if any(not ticker for ticker in normalized):
            raise ValueError("tickers must contain non-empty strings")
        if any(len(ticker) > 32 for ticker in normalized):
            raise ValueError("each ticker must be at most 32 characters")
        return list(dict.fromkeys(normalized))

    @field_validator("evidence")
    @classmethod
    def normalize_evidence(cls, value: List[str]) -> List[str]:
        normalized = [item.strip() for item in value]
        if any(not item for item in normalized):
            raise ValueError("evidence must contain non-empty strings")
        return list(dict.fromkeys(normalized))

    @model_validator(mode="after")
    def validate_event_datetime(self) -> "SectorL2EventPayload":
        _require_timezone_aware(self.event_datetime, "event_datetime")
        return self


class SectorL2EventCreateRequest(ResearchRequestModel):
    as_of_date: date
    sector_path_id: str
    events: List[SectorL2EventPayload] = Field(min_length=1, max_length=1000)

    @field_validator("sector_path_id")
    @classmethod
    def validate_sector_path_id(cls, value: str) -> str:
        return _normalize_sector_path_id(value)


class SectorL2EventUpdateRequest(ResearchRequestModel):
    title: SectorL2EventLocalizedText | None = None
    market: str | None = Field(default=None, min_length=1, max_length=16)
    kind_id: str | None = Field(default=None, min_length=1, max_length=64)
    summary: SectorL2EventLocalizedText | None = None
    tickers: List[str] | None = Field(default=None, max_length=1000)
    evidence: List[str] | None = Field(default=None, min_length=1, max_length=1000)
    signal_type: str | None = Field(default=None, min_length=1, max_length=32)
    source_scope: str | None = Field(default=None, min_length=1, max_length=64)
    event_datetime: datetime | None = None
    as_of_date: date | None = None
    sector_path_id: str | None = None

    @field_validator("tickers")
    @classmethod
    def normalize_tickers(cls, value: List[str] | None) -> List[str] | None:
        return SectorL2EventPayload.normalize_tickers(value) if value is not None else None

    @field_validator("evidence")
    @classmethod
    def normalize_evidence(cls, value: List[str] | None) -> List[str] | None:
        return SectorL2EventPayload.normalize_evidence(value) if value is not None else None

    @field_validator("sector_path_id")
    @classmethod
    def validate_sector_path_id(cls, value: str | None) -> str | None:
        return _normalize_sector_path_id(value) if value is not None else None

    @model_validator(mode="after")
    def require_update_field(self) -> "SectorL2EventUpdateRequest":
        if not self.model_fields_set:
            raise ValueError("at least one sector L2 event field is required")
        if any(getattr(self, field_name) is None for field_name in self.model_fields_set):
            raise ValueError("updated sector L2 event fields cannot be null")
        if self.event_datetime is not None:
            _require_timezone_aware(self.event_datetime, "event_datetime")
        return self


class SectorL2EventResponse(SectorL2EventPayload):
    id: int
    as_of_date: date
    sector_path_id: str
    sector_id: int
    create_time: datetime | None = None
    update_time: datetime | None = None


class SectorL2EventCreateResponse(DojoModel):
    created: int
    data: List[SectorL2EventResponse] = Field(default_factory=list)


class SectorL2EventListRequest(ResearchRequestModel):
    id: int | None = Field(default=None, ge=1)
    as_of_date: date | None = None
    market: str | None = Field(default=None, max_length=16)
    kind_id: str | None = Field(default=None, max_length=64)
    signal_type: str | None = Field(default=None, max_length=32)
    source_scope: str | None = Field(default=None, max_length=64)
    sector_id: int | None = Field(default=None, ge=1)
    ticker: str | None = Field(default=None, min_length=1, max_length=32)
    event_datetime_from: datetime | None = None
    event_datetime_to: datetime | None = None
    limit: int | None = Field(default=None, ge=1, le=1000)
    offset: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def validate_event_datetime_range(self) -> "SectorL2EventListRequest":
        if self.event_datetime_from is not None:
            _require_timezone_aware(self.event_datetime_from, "event_datetime_from")
        if self.event_datetime_to is not None:
            _require_timezone_aware(self.event_datetime_to, "event_datetime_to")
        if self.event_datetime_from and self.event_datetime_to and self.event_datetime_from > self.event_datetime_to:
            raise ValueError("event_datetime_from must be earlier than or equal to event_datetime_to")
        return self


class SectorL2EventListResponse(DojoModel):
    total_num: int
    data: List[SectorL2EventResponse] = Field(default_factory=list)


# Explicit aliases keep the SDK model vocabulary aligned with the
# market_research* resource names without introducing scenario/prediction
# compatibility names on the wire.
MarketResearchObservationWindow = ResearchObservationWindow
MarketResearchTimelineItem = ResearchTimelineItem
MarketResearchTimelineResponse = ResearchTimelineResponse
MarketResearchResultSnapshotRequest = ResearchResultSnapshotRequest
MarketResearchCreateRequest = ResearchCreateRequest
MarketResearchTimelineReplaceRequest = ResearchTimelineReplaceRequest
MarketResearchSectorResponse = ResearchSectorResponse
MarketResearchResultResponse = ResearchResultResponse
MarketResearchCardResponse = ResearchCardResponse
MarketResearchAggregateResponse = ResearchAggregateResponse
MarketResearchListResponse = ResearchListResponse
MarketResearchDeleteResponse = ResearchDeleteResponse
MarketResearchResultListResponse = ResearchResultListResponse
MarketResearchResultWriteResponse = ResearchResultWriteResponse


class MarketStructuredEventListResponse(DojoModel):
    total_num: int
    data: List[Dict[str, Any]] | None = None


class MarketMacroEventDailyRequest(DojoModel):
    schema_version: str
    task_name: str
    as_of_date: str
    lookback_hours: Any
    coverage: Dict[str, Any]
    events: List[Dict[str, Any]] = Field(max_length=1000)


class MarketStructuredEventIngestResponse(DojoModel):
    accepted_event_count: int
    event_uids: List[str] | None = None


class MarketDynamicsItem(DojoModel):
    market: Literal["us", "hk", "cn"]
    trading_date: str
    event_time: str
    generation_time: str | None = None
    event_rank: str | None = None
    confidence: str | None = None
    driver_status: str | None = None
    index_evidence: str | None = None
    event_summary: Dict[str, Any]
    sector_impacts: List[Dict[str, Any]]


class MarketDynamicsCreateRequest(DojoModel):
    items: List[MarketDynamicsItem]


class MarketDynamicsCreateResponse(DojoModel):
    data: List[Dict[str, Any]] = Field(default_factory=list)


class AttributionFactorItem(DojoModel):
    id: int | None = None
    factor_uid: str | None = None
    claim: Dict[str, Any] | None = None
    sector_id: int | str | None = None
    sector_ref: str | None = None
    market: str | None = None
    factor_topic: str | None = None
    role: str | None = None
    price_direction: str | None = None
    importance: str | None = None
    mechanism: Dict[str, Any] | None = None
    evidence: List[Dict[str, Any]] | None = None
    affected_tickers: List[str] | None = None
    event_time: str | None = None
    generation_time: str | None = None
    attrs: Dict[str, Any] | None = None


class AttributionFactorResponse(DojoModel):
    page: int
    size: int
    total_num: int
    total_page: int
    num: int
    data: List[AttributionFactorItem] | List[Dict[str, Any]] | None = None


class LocalizedText(DojoModel):
    zh: str
    en: str


class AttributionEvidence(DojoModel):
    quote: str = Field(min_length=1)
    url: str | None = None
    title: str | None = None


class AttributionFactorWriteItem(DojoModel):
    claim: LocalizedText
    sector_id: str = Field(min_length=1, max_length=128)
    market: Literal["us", "cn", "hk"]
    factor_topic: Literal[
        "earnings",
        "corporate_action",
        "policy_reg",
        "demand_supply",
        "product_tech",
        "capital_market",
        "market_structure",
        "analyst_revision",
        "exogenous_shock",
        "macro",
    ]
    factor_uid: str | None = Field(default=None, min_length=1, max_length=128)
    evidence: List[AttributionEvidence] | None = None
    affected_tickers: List[str] | None = None
    role: Literal["explains_move", "open_risk", "open_catalyst", "context"] = "explains_move"
    price_direction: Literal["up", "down", "mixed"] | None = None
    importance: Literal["high", "medium", "low"] | None = None
    mechanism: LocalizedText | None = None
    event_time: str | None = None
    payload_status: Literal["ready", "rejected"] = "ready"
    stance: Literal["positive", "negative", "neutral", "mixed"] | None = None
    attrs: Dict[str, Any] | None = None
    created_at: str | None = None
    updated_at: str | None = None


class AttributionFactorWriteRequest(DojoModel):
    items: List[AttributionFactorWriteItem] = Field(min_length=1, max_length=10000)
    generation_time: str | None = None


class AttributionFactorWriteResult(DojoModel):
    id: int
    factor_uid: str
    market: str
    sector_id: int | None = None
    sector_ref: str | None = None
    factor_topic: str
    role: str
    payload_status: str
    price_direction: str | None = None
    importance: str | None = None
    stance: str | None = None
    claim: LocalizedText | None = None
    mechanism: LocalizedText | None = None
    event_time: str | None = None
    generation_time: str | None = None
    evidence: Any = None
    affected_tickers: List[str] | None = None
    attrs: Any = None


class AttributionFactorWriteResponse(DojoModel):
    data: List[AttributionFactorWriteResult] | None = None


class SectorBriefTitle(DojoModel):
    zh: str = Field(min_length=1, max_length=24)
    en: str = Field(min_length=1, max_length=60)


class SectorBriefDetail(DojoModel):
    zh: str = Field(min_length=1, max_length=80)
    en: str = Field(min_length=1, max_length=160)


class SectorBriefRoleLabel(DojoModel):
    zh: str = Field(min_length=1, max_length=8)
    en: str = Field(min_length=1, max_length=24)


class SectorBriefThesis(DojoModel):
    zh: str = Field(min_length=1, max_length=24)
    en: str = Field(min_length=1, max_length=60)


class SectorBriefDriver(DojoModel):
    title: SectorBriefTitle
    detail: SectorBriefDetail | None = None
    importance: Literal["high", "medium", "low"]
    price_direction: Literal["up", "down", "mixed"]


class SectorBriefRisk(DojoModel):
    title: SectorBriefTitle
    detail: SectorBriefDetail | None = None
    importance: Literal["high", "medium", "low"]


class SectorBriefComponent(DojoModel):
    ticker: str = Field(min_length=1, max_length=16, pattern=r"^[A-Za-z0-9.]+$")
    role_label: SectorBriefRoleLabel
    thesis: SectorBriefThesis


class SectorBriefExtractWriteItem(DojoModel):
    market: Literal["us", "cn", "hk"]
    sector_ref: str = Field(min_length=1, max_length=64, pattern=r"^\d+/\d+/\d+$")
    sector_id: str | None = Field(default=None, min_length=1, max_length=64, pattern=r"^\d+/\d+/\d+$")
    as_of_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    key_drivers: List[SectorBriefDriver] = Field(min_length=1, max_length=5)
    key_risks: List[SectorBriefRisk] = Field(default_factory=list, max_length=4)
    top_components: List[SectorBriefComponent] = Field(min_length=1, max_length=8)


class SectorBriefExtractItem(SectorBriefExtractWriteItem):
    id: int
    sector_id: int
    generation_time: str | None = None


class SectorBriefExtractListResponse(DojoModel):
    page: int
    size: int
    total_num: int
    total_page: int
    num: int
    data: List[SectorBriefExtractItem] | List[Dict[str, Any]] | None = None


class SectorBriefExtractWriteRequest(DojoModel):
    items: List[SectorBriefExtractWriteItem] = Field(min_length=1, max_length=10000)
    generation_time: str


class SectorBriefExtractWriteResponse(DojoModel):
    data: List[SectorBriefExtractItem] | None = None
    receipt: Dict[str, Any] | None = None



class EtfHoldingRow(DojoModel):
    symbol: str
    report_date: date
    filing_date: date
    name: str | None = None
    title:str | None = None
    isin: str | None = None
    ticker: str | None = None
    cusip: str | None = None
    balance: float | None = None
    units: str | None = None
    desc_other_units: str | None = None
    value_usd: float | None = None
    pct_value: float | None = None
    payoff_profile: str | None = None
    asset_category: str | None = None
    issuer_category: str | None = None
    currency_code: str | None = None
    investment_country: str | None = None
    restricted: bool | None = None
    is_derivative: bool | None = None
    maturity_date: date | None = None
    annualized_rate: float | None = None
    is_default: bool | None = None
    derivative_type: str | None = None
    notional_amount: float | None = None
    counterparty: str | None = None


class EtfHoldingsResponse(BaseModel):
    total_num: int
    # 多 symbol 时 data 为 dict[str, list[row]]；单 symbol 时 data 为 list[row]
    data: dict[str, list[EtfHoldingRow]] | list[EtfHoldingRow]

class EtfHoldingTargetRow(EtfHoldingRow):
    holding_rank:int | None = None
    period_rank: int | None = None

class EtfTopHoldingTargetResponse(BaseModel):
    total_num: int
    data: list[EtfHoldingTargetRow]


class EtfLabelsResponse(BaseModel):
    total_num: int
    data: list[dict]

class EtfCategoryResponse(BaseModel):
    total_num: int
    data: list[dict]

class FeaturesResponse(BaseModel):
    total_num: int = Field(default=0, description="Total number of stocks match screen conditions.")
    data: dict[str, list[dict]] = Field(default_factory=dict, description="List of stock features for each symbol")


# --- Crypto ---
class CryptoSymbolInfo(DojoModel):
    exchange: str
    bz_type: str
    symbol: str
    status: str
    json_info: Dict[str, Any] = Field(default_factory=dict)


class CryptoBasicInfoResponse(DojoModel):
    total_num: int
    data: List[CryptoSymbolInfo]


class CryptoTickerItem(DojoModel):
    bz_type: str
    symbol: str
    e_time: datetime
    last_price: float
    last_vol: float
    change: float
    change_percent: float
    open: float
    high: float
    low: float
    vol: float
    qty: float
    beg_time: datetime
    end_time: datetime


class CryptoTickerResponse(DojoModel):
    total_num: int
    data: List[CryptoTickerItem]


class CryptoDepthItem(DojoModel):
    bz_type: str
    symbol: str
    t_time: datetime
    bid_prices: str
    bid_qtys: str
    ask_prices: str
    ask_qtys: str


class CryptoDepthResponse(DojoModel):
    total_num: int
    data: List[CryptoDepthItem]


class CryptoKlineItem(DojoModel):
    bz_type: str
    symbol: str
    kline_t: str
    bar_beg_time: datetime
    bar_end_time: datetime
    open: float
    high: float
    low: float
    close: float
    vol: float
    qty: float
    cnt: int
    vol_buy: float
    qty_buy: float
    is_closed: int


class CryptoKlineResponse(DojoModel):
    total_num: int
    data: List[CryptoKlineItem]


class CryptoMarkPriceItem(DojoModel):
    bz_type: str
    symbol: str
    e_time: datetime
    mark_price: float
    index_price: float
    funding_rate: float
    next_funding_time: datetime


class CryptoMarkPriceResponse(DojoModel):
    total_num: int
    data: List[CryptoMarkPriceItem]


class CryptoFundingRateItem(DojoModel):
    bz_type: str
    symbol: str
    funding_time: datetime
    funding_rate: float
    mark_price: float | None = None


class CryptoFundingRateResponse(DojoModel):
    total_num: int
    data: List[CryptoFundingRateItem]


class CryptoTopLongShortItem(DojoModel):
    bz_type: str
    symbol: str
    long_short_ratio: float
    long_position: float
    short_position: float
    net_positon: float
    ts_datetime: datetime


class CryptoTopLongShortResponse(DojoModel):
    total_num: int
    data: List[CryptoTopLongShortItem]
