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

Use `client.analysis.list_public_market_research(page=1, size=10)` for strictly public research; AsyncDojo provides the same async method. It reads `/api/qdata/v1/analysis/public_research`, accepts no scope/visibility, and supports read-only access. See below for individual public results. Domain filters, sorting and both pagination forms are supported; false and offset=0 are preserved. PublicResearchListResponse / PublicResearchCardResponse require public visibility and is_editor_pick. The required observation_window/sector_id/impact fields allow null. Existing list_market_research keeps its route and adds impact/timeline_source/visibility filters.


`create_market_research(body=...)` accepts optional `research_type` (a string up to 64 characters, or null) in both sync and async clients. Omitted keys stay absent and explicit nulls are preserved. `visibility` accepts `private` or `public`; the SDK preserves the existing `private` default and always sends it. Typed research card responses (`return_raw_data=False`) from create, detail, and list expose optional `research_type`, defaulting to None when absent.


Use `Dojo(anonymous=True, online=True)` or `AsyncDojo(anonymous=True, online=True)` to read the public research list without an API key. This opt-in mode ignores explicit/environment keys, strips Authorization, Cookie, UserId and OrgId, and permits only public list, public result and shared tag catalog reads. Default authenticated behavior is unchanged. Optional identity headers must come from a trusted server; anonymous callers need none.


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

## Research classification and personal tags (0.1.36)

Dojo and AsyncDojo expose the same methods. JSON is the default. Set `return_raw_data=False` for typed responses.

- **Creation**. Empty cards can omit the observation window, sector and impact. The SDK still sends `visibility="private"`. An omitted status now defaults to `untracked` in qdata. Pass `status="tracking"` explicitly to keep automatic tracking. An initial result requires the same observation window as the card.
- **Catalogs**. `client.tags.list_tags()` defaults to `research_topic`. Set `tag_scope` to `research_category`, `investment_style` or authenticated `research_user_tag`. Create and rename personal tags with a `PersonalTagWrite` or a dictionary. Use `create_tag(body={"tag_name":"Watch"})`, `update_tag(tag_id, body={"tag_name":"Follow"})` and `delete_tag(tag_id)`. Writes default to and only accept `research_user_tag`. Names, including `user_tags` at card creation, must contain 1 to 256 characters after trimming. Personal tag summaries contain `tag_id`, `tag_scope`, `tag_name` and `display_name` without a revision.
- **Cards**. Optional `card_metadata` requires a research `question` and accepts `user_tags` to initialize personal tags. Anyone who can read the card can see its question. Publishing a card also publishes its existing question. Omit private conversation, account and position details. Request `include_my_tags=True` on authenticated card lists and detail for `my_tags`. Owners can call `update_market_research(uid, body={"card_metadata": {"question": "Will demand keep growing?"}})` before or after signing. Include `title` and `description` in the same request to update them too. Omitting the question preserves it. The last successful edit wins and leaves signed history and the revision number unchanged. Update personal annotations separately with the complete set of `user_tag_ids` to keep. Send `[]` to clear your tags. Searches by `user_tag_ids` match all supplied IDs. A deleted tag or one belonging to someone else yields no matches.
- **Results**. Initial results and appends accept `result_metadata`, `is_insight` and either `topic_ids` or `tags.topic`. Only topic and insight edits require their respective baselines `expected_topic_ids` and `expected_is_insight`. The two updates below are independent.

```python
client.analysis.update_market_research(uid, body={"user_tag_ids": []})
client.analysis.update_market_research_result(uid, result_id, body={"is_insight": False, "expected_is_insight": True})
```

Both list methods default to cards. Use `page_by="result"` for `topic_ids` and `is_insight` filters and omit cover view. With `search_market_research(body={"category_codes":["TOP-T1"],"is_insight":True})`, all result filters must match one result. Card pages return `matched_result_id`, result pages return `result_id`. Use `get_market_research_result(uid, result_id)` for a specific result and pass `public=True` for the public route.

### Search by classification dimensions

Write single-valued classifications to `result_metadata.dimensions`, for example `{"trigger":"POLICY_CHANGE","horizon":"SHORT"}`. The dimensions `trigger`, `purpose`, `deliverable`, `premise` and `readiness` are optional. Supply a nonempty list of strings for each search dimension.

```python
client.analysis.search_market_research(body={
    "scope": "public",
    "page_by": "result",
    "dimensions": {"trigger": ["POLICY_CHANGE"], "horizon": ["SHORT", "MEDIUM"]},
    "keywords": ["HBM"],
    "markets": ["US"],
    "symbols": ["NVDA"],
    "as_of_from": "2026-12-01T00:00:00Z",
})
```

Any value within a dimension can match. All conditions must match the same result. Combine keyword, dimension, subject and date range filters across results you can read. Market, symbol and entity ID filters must match the same subject. Results include `coverage` without a separate search filter.

### Result metadata compatibility

Deploy qdata before upgrading the SDK. Submit `result_metadata` and `review` independently. Publishing a card exposes the full `result_metadata` of all its results, including past results and nested fields in `subjects`. Only include information suitable for publication. Making the card private restores private read and search permissions. Card and result `extra` can carry fields such as question and user_tags. Only the owner can read these fields outside public views.

Submit signed results with `review`. The server manages `result_review` and `card_metadata.signing` internally. Card responses expose only `question` in `card_metadata`. Only the owner can read `signed_revision` outside public views. Ordinary results do not increment the signed revision.

### Personal signed saves

Signed saves, receipt lookups and revision reads use the existing client credentials. qdata uses the trusted `UserId` and card ownership to isolate signed data. `OrgId` is optional. For an initial result or append with `review`, qdata uses `review.request.operation_id` directly for idempotency. Signed creation requires a private card. The status defaults to `untracked` and accepts explicit `tracking`. Use `qdata-research-metadata/v1` for `result_metadata`. The SDK passes `review` through. The Agent handles scope, mode, classification mapping and signature verification. Classification accepts omitted `dimensions` and partial or omitted `coverage`. The Agent validates the conclusions, evidence completeness and deliverable choice. Keep classification and review fields out of `extra`.

For signed appends, provide the current `expected_revision` at the result root. Omit it on creation. Each revision entry contains `review`, `outcome` and `outcome_markdown`. The Agent combines `entry.review.selection` with the report bodies for verification. Multiple matches for an operation key return HTTP 409 `ambiguous_save_operation`.

Only the card owner can read `result_review`. Ordinary queries omit it by default.

- `get_market_research_save(operation_id)` recovers the request and receipt via `search_market_research(body={"page_by": "result", "operation_id": operation_id})`.
- `get_market_research_revision(uid, revision_id)` pages through `list_market_research_results(uid, through_revision=revision_id, include_review=True)` in ascending revision order, skipping unsigned results. Call the list method directly to fetch one page at a time.
- `get_market_research_result(uid, result_id, include_review=True)` reads the original content and signed snapshot by result ID. Public reads do not support this option.

Signed saves, personal tag writes and conditional updates disable automatic retries. Both response modes validate signed receipts. After a timeout or invalid receipt, check the request and receipt with `get_market_research_save(operation_id)`. Read the revision with `get_market_research_revision(uid, revision_id)` and fetch the exact result before considering recovery. Do not replay automatically.
