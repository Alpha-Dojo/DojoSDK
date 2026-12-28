# Reference

This category records stable interfaces, contracts, and lists that
callers can rely on.

- [Offline compatibility removals for the next major release](offline-deprecations.md): interfaces pending removal, replacements, the removal gate, and migration examples.

## MarketResearch write contract (0.1.31)

`create_market_research_result(research_uid, *, body)` appends one result and requires HTML `outcome` plus non-blank Markdown `outcome_markdown`. Missing, empty, null, or whitespace-only Markdown is rejected before sending. Historical responses may still omit Markdown and default to an empty string.

Sync and async appends force `max_retries=0` without changing retry configuration for reads. A 500, timeout, or connection failure may follow a successful write; read back the result and resolve manually before appending again. HTTP error messages support both FastAPI `detail` and qdata `message`; the original response remains available as exception `body`.

## MarketResearch result content contract (0.1.32)

Result snapshots accept an optional `thumbnail_base64` field containing a Base64-encoded thumbnail cover image. This applies to `initial_result` during research creation, result appends, and result corrections.

Research lists, `public_research` lists, research detail, and result history queries all accept `result_content_fields`. It is a comma-separated selection of `outcome`, `outcome_markdown`, and `thumbnail_base64`, for example `result_content_fields="outcome,thumbnail_base64"`. Unselected content fields are returned as `None`; omitting the parameter returns all three fields. The server applies the same selection to `producer_payload`.

Use `client.analysis.list_public_market_research(page=1, size=10)` for strictly public research; AsyncDojo provides the same async method. It reads `/api/qdata/v1/analysis/public_research`, accepts no scope/visibility, and adds no public detail or write API. Domain filters, sorting and both pagination forms are supported; false and offset=0 are preserved. PublicResearchListResponse / PublicResearchCardResponse require public visibility and is_editor_pick. The required observation_window/sector_id/impact fields allow null. Existing list_market_research keeps its route and adds impact/timeline_source/visibility filters.


`create_market_research(body=...)` accepts optional `research_type` (a string up to 64 characters, or null) in both sync and async clients. `visibility` accepts `private` or `public`; the SDK preserves the existing `private` default and always sends it. Typed research card responses (`return_raw_data=False`) from create, detail, and list expose optional `research_type`, defaulting to None when absent.


Use `Dojo(anonymous=True, online=True)` or `AsyncDojo(anonymous=True, online=True)` to read the public research list without an API key. This opt-in mode ignores explicit/environment keys, strips Authorization/Cookie, and locally rejects all operations except GET public_research. Default authenticated behavior is unchanged. Optional identity headers must come from a trusted server; anonymous callers need none.


`analysis.update_market_research(research_uid, body=...)` uses `PUT /api/qdata/v1/analysis/research/{research_uid}` and returns the research aggregate in sync and async clients. `ResearchUpdateRequest` sends only explicitly supplied fields, preserving explicit nulls; `{"visibility":"public","research_type":"daily-event"}` leaves title/description/extra untouched. It does not append a result and forces `max_retries=0`. Resolve an unknown response by reading the research ID or manual review without replaying result appends.


Use `list_market_research(scope="starred")` for the current caller's starred research in sync or async mode. Allowed scopes are public/mine/starred; the public-only list still accepts no scope. Sort direction is asc/desc without quotes.

## Crypto market data endpoints

`client.crypto` provides cryptocurrency market data endpoints, and `AsyncDojo.crypto` exposes the same methods asynchronously. Every endpoint returns `{"total_num": int, "data": list}`. With `return_raw_data=True` the raw dictionary is returned; with `return_raw_data=False` the payload is parsed into the corresponding Pydantic model:

| Method | Path | Response model |
| --- | --- | --- |
| `get_basic_info` | `GET /api/qdata/v1/crypto/basic_info` | `CryptoBasicInfoResponse` |
| `get_ticker` | `GET /api/qdata/v1/crypto/ticker` | `CryptoTickerResponse` |
| `get_depth` | `GET /api/qdata/v1/crypto/depth` | `CryptoDepthResponse` |
| `get_kline` | `GET /api/qdata/v1/crypto/kline` | `CryptoKlineResponse` |
| `get_mark_price` | `GET /api/qdata/v1/crypto/mark_price` | `CryptoMarkPriceResponse` |
| `get_funding_rate` | `GET /api/qdata/v1/crypto/funding_rate` | `CryptoFundingRateResponse` |
| `get_top_longshort` | `GET /api/qdata/v1/crypto/top_longshort` | `CryptoTopLongShortResponse` |

Parameters and defaults:

- Common parameters: `exchange` (required, e.g. `binance`, `okx`, `bitget`) and `bz_type` (business type, e.g. `spot`, `um`, `cm`).
- `get_basic_info`: `symbols` accepts a comma-separated string (e.g. `"BTCUSDT,ETHUSDT"`) or a list; `limit` defaults to 50.
- `get_ticker` / `get_depth`: `symbol` defaults to `"BTCUSDT"`, `end_time` is optional, and `limit` defaults to 10.
- `get_kline`: `symbol` defaults to `"BTCUSDT"`, `kline_t` defaults to `"1m"`, `start_time` / `end_time` are optional, and `limit` defaults to 10.
- `get_mark_price`: `bz_type` defaults to `"um"`, `symbol` defaults to `"BTCUSDT"`, `end_time` is optional, and `limit` defaults to 10.
- `get_funding_rate`: `bz_type` defaults to `"um"`, `symbol` defaults to `"BTCUSDT"`, `start_time` / `end_time` are optional, and `limit` defaults to 10.
- `get_top_longshort`: `bz_type` defaults to `"um"`, `symbol` defaults to `"BTCUSDT"`, `period` defaults to `"5m"` (allowed: `5m`, `15m`, `30m`, `1h`, `2h`, `4h`, `6h`, `12h`, `1d`), `end_time` is optional, and `limit` defaults to 100.

Time parameters accept `str` or `datetime` and are normalized to naive ISO format before sending. The `get_top_longshort` response preserves the server field spelling `net_positon`.
