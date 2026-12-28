# Reference

本分类记录调用方可以依赖的稳定接口、契约与清单。

- [下一代大版本的离线兼容性移除清单](offline-deprecations.md)：待移除接口、替代方案、移除门槛与迁移示例。

## MarketResearch 写入契约（0.1.31）

`create_market_research_result(research_uid, *, body)` 追加一次结果，必须同时提供 HTML `outcome` 和非空白 Markdown `outcome_markdown`；缺失、空字符串、null 或纯空白 Markdown 会在发送前拒绝。历史响应仍允许缺失 Markdown，并按空字符串读取。

同步与异步结果追加均强制 `max_retries=0`，不改变客户端读请求的重试配置。500、超时和连接失败可能存在写入副作用；先读取结果核验，再人工决定恢复，禁止盲目重复追加。HTTP 错误文本同时支持 FastAPI `detail` 和 qdata `message`，原始响应仍保存在异常 `body` 中。

## MarketResearch 结果内容契约（0.1.32）

结果快照可通过可空的 `thumbnail_base64` 字段写入 Base64 编码的缩略封面图，包括创建 research 时的 `initial_result`、追加 result 和修正 result。

research 列表、`public_research` 列表、research 详情和 result 历史查询均接受 `result_content_fields`。该参数使用逗号分隔，可选择 `outcome`、`outcome_markdown` 和 `thumbnail_base64`，例如 `result_content_fields="outcome,thumbnail_base64"`。未选择的内容字段返回 `None`；不传参数时返回全部三个字段。服务端也会按相同选择过滤 `producer_payload`。

纯公开研究使用 `client.analysis.list_public_market_research(page=1, size=10)`；AsyncDojo 使用同名异步方法。此方法固定读取 `/api/qdata/v1/analysis/public_research`，不接受 scope/visibility，公开单篇成果读取见下文。支持行业、研究状态、impact、timeline_source、is_editor_pick、日期、搜索、排序及两组分页参数；false/offset=0 原样保留。响应 PublicResearchListResponse / PublicResearchCardResponse 中 visibility 固定 public，is_editor_pick 必填，observation_window/sector_id/impact 字段必填但允许 null。通用 list_market_research 继续查询原路径，现支持 impact/timeline_source/visibility。


`create_market_research(body=...)` 的 `research_type` 为可选字符串（最多 64 字符，可为 null），同步和异步客户端都省略未传字段，显式传入 null 时保留。`visibility` 支持 `private`、`public`，SDK 为兼容既有调用保留默认 `private`，发送时始终包含该字段。类型化研究卡响应（`return_raw_data=False`）在创建、详情和列表中均提供可选 `research_type`；未返回时为 None。


公开列表无需 API key：`Dojo(anonymous=True, online=True)` 或 `AsyncDojo(anonymous=True, online=True)`。该模式忽略显式/环境 API key，移除 Authorization、Cookie、UserId 和 OrgId，仅允许读取公开列表、公开单篇成果和共享标签目录。默认认证模式保持原样。可选 UserId/OrgId 只能由可信服务端构造；匿名访问不需要这些 Header。


`analysis.update_market_research(research_uid, body=...)` 对应 `PUT /api/qdata/v1/analysis/research/{research_uid}`，同步/异步均返回研究卡详情。`ResearchUpdateRequest` 仅发送显式提供的字段（保留显式 null），例如 `{"visibility":"public","research_type":"daily-event"}` 不会清空 title/description/extra。该方法不追加研究结果，写请求固定 `max_retries=0`；未知响应后应按研究 ID 读取或人工处理，不重放研究结果追加。


通用研究列表 `list_market_research(scope="starred")` 查询当前调用者收藏，支持同步/异步。scope 可取 public/mine/starred；公开列表方法仍不接收 scope。排序值为 asc/desc，不含引号。

## Crypto 行情接口

`client.crypto` 提供加密货币行情接口，`AsyncDojo.crypto` 提供同名的异步方法。所有接口均返回 `{"total_num": int, "data": list}`，`return_raw_data=True` 时返回原始字典，`return_raw_data=False` 时解析为对应的 Pydantic 模型：

| 方法 | 路径 | 响应模型 |
| --- | --- | --- |
| `get_basic_info` | `GET /api/qdata/v1/crypto/basic_info` | `CryptoBasicInfoResponse` |
| `get_ticker` | `GET /api/qdata/v1/crypto/ticker` | `CryptoTickerResponse` |
| `get_depth` | `GET /api/qdata/v1/crypto/depth` | `CryptoDepthResponse` |
| `get_kline` | `GET /api/qdata/v1/crypto/kline` | `CryptoKlineResponse` |
| `get_mark_price` | `GET /api/qdata/v1/crypto/mark_price` | `CryptoMarkPriceResponse` |
| `get_funding_rate` | `GET /api/qdata/v1/crypto/funding_rate` | `CryptoFundingRateResponse` |
| `get_top_longshort` | `GET /api/qdata/v1/crypto/top_longshort` | `CryptoTopLongShortResponse` |

参数与默认值：

- 公共参数：`exchange`（必填，如 `binance`、`okx`、`bitget`）、`bz_type`（业务类型，如 `spot`、`um`、`cm`）。
- `get_basic_info`：`symbols` 支持逗号分隔字符串（如 `"BTCUSDT,ETHUSDT"`）或列表；`limit` 默认 50。
- `get_ticker` / `get_depth`：`symbol` 默认 `"BTCUSDT"`，`end_time` 可选，`limit` 默认 10。
- `get_kline`：`symbol` 默认 `"BTCUSDT"`，`kline_t` 默认 `"1m"`，`start_time` / `end_time` 可选，`limit` 默认 10。
- `get_mark_price`：`bz_type` 默认 `"um"`，`symbol` 默认 `"BTCUSDT"`，`end_time` 可选，`limit` 默认 10。
- `get_funding_rate`：`bz_type` 默认 `"um"`，`symbol` 默认 `"BTCUSDT"`，`start_time` / `end_time` 可选，`limit` 默认 10。
- `get_top_longshort`：`bz_type` 默认 `"um"`，`symbol` 默认 `"BTCUSDT"`，`period` 默认 `"5m"`（可选 `5m`、`15m`、`30m`、`1h`、`2h`、`4h`、`6h`、`12h`、`1d`），`end_time` 可选，`limit` 默认 100。

时间参数接受 `str` 或 `datetime`，发送前按无时区 ISO 格式规范化。`get_top_longshort` 的响应字段保留服务端拼写 `net_positon`。

## 研报分类与个人标签（0.1.36）

以下方法在 Dojo 和 AsyncDojo 中同名。默认返回 JSON，设置 `return_raw_data=False` 可获取类型化响应。

- **建卡**。空卡允许省略观察窗口、板块和影响等级。SDK 仍发送默认的 `visibility="private"`。省略状态时由 qdata 默认设为 `untracked`，依赖自动跟踪的调用方须显式传 `status="tracking"`。有首期成果时须与卡片使用同一观察窗口。
- **标签目录**。`client.tags.list_tags()` 默认查询 `research_topic`，也可用 `tag_scope` 指定 `research_category`、`investment_style` 或登录后的 `research_user_tag`。个人标签的创建和改名共用 `PersonalTagWrite`，也可直接传字典。用 `create_tag(body={"tag_name":"关注"})` 创建，用 `update_tag(tag_id, body={"tag_name":"观察"})` 改名，用 `delete_tag(tag_id)` 删除。写入时 `tag_scope` 默认且仅允许 `research_user_tag`。标签名和建卡时的 `user_tags` 均去除首尾空白，长度为 1 至 256 个字符。返回的标签摘要包含 `tag_id`、`tag_scope`、`tag_name`、`display_name`，无需版本号。
- **卡片**。建卡可传 `card_metadata`，其中 `question` 是可交付的研究问题，`user_tags` 仅用于初始化个人标签。问题随卡片可见，发布卡片也会公开已有问题。请勿填入私人对话、账户或持仓信息。登录列表或详情传 `include_my_tags=True` 获取本人的 `my_tags`。签署前后，所有者均可用 `update_market_research(uid, body={"card_metadata": {"question": "需求增长能否持续？"}})` 单独修改问题，也可同时传入 `title`、`description`。省略问题时保留原值，多次编辑以最后一次成功写入为准。编辑不增加签署版本，不改写历史记录。修改个人标注单独调用卡片 PUT，只传本人要保留的全部 `user_tag_ids`，传 `[]` 清空。搜索时要求命中全部指定的个人标签，包含已删除或他人的标签会返回空结果。
- **成果**。首期和追加可传 `result_metadata`、`is_insight` 及 `topic_ids` 或 `tags.topic` 二选一。主题与精选只在成果上修改。更新时分别带上 `expected_topic_ids` 和 `expected_is_insight`，新增时省略基线。以下两次更新互相独立。

```python
client.analysis.update_market_research(uid, body={"user_tag_ids": []})
client.analysis.update_market_research_result(uid, result_id, body={"is_insight": False, "expected_is_insight": True})
```

两个列表方法默认按卡片分页，传 `page_by="result"` 后可按 `topic_ids` 和 `is_insight` 筛选，不能混用封面视图。组合检索用 `search_market_research(body={"category_codes":["TOP-T1"],"is_insight":True})`，各成果条件须命中同一篇。按卡片返回 `matched_result_id`，按成果返回 `result_id`。用 `get_market_research_result(uid, result_id)` 精确读取，公开路径另传 `public=True`。

### 按业务维度检索

单值业务分类统一写入 `result_metadata.dimensions`，例如 `{"trigger":"POLICY_CHANGE","horizon":"SHORT"}`。`trigger`、`purpose`、`deliverable`、`premise`、`readiness` 都是可选维度。检索时每个维度传非空字符串数组。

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

同一维度命中任一值即可，全部条件须命中同一篇成果。关键词、维度、研究主体和时间范围均可在研报可见范围内组合检索。市场、代码和实体 ID 必须匹配同一主体。`coverage` 随成果返回，没有独立筛选参数。

### 成果分类字段兼容

先部署 qdata，再升级 SDK。成果分类 `result_metadata` 与签署快照 `review` 可独立提交。发布卡片会公开所有历史成果的完整 `result_metadata`，包括 `subjects` 中的嵌套字段。只写入适合随成果交付的信息。卡片转回私有后，读取和搜索恢复私有权限。卡片和成果的 `extra` 可传 question、user_tags 等业务数据，这些字段仅在所有者的非公开视图返回。

签署仍提交 `review`。内部 `result_review` 和 `card_metadata.signing` 由 qdata 维护，调用方无需传入。卡片响应的 `card_metadata` 只包含 `question`。`signed_revision` 仅在所有者的非公开视图返回，普通成果不会递增签署版本。

### 个人签署保存

签署保存、回执查询和版本回读沿用客户端认证信息。qdata 按可信 `UserId` 和卡片所有者隔离签署数据，无需 `OrgId`。建卡首期或追加成果携带 `review` 时，qdata 直接使用 `review.request.operation_id` 作为幂等操作号。签署建卡要求私有，默认 `untracked`，可显式传 `tracking`。`result_metadata` 使用 `qdata-research-metadata/v1`。SDK 透传 `review`，保存范围、模式、分类映射和签署摘要由 Agent 处理。分类中的 `dimensions` 可省略，`coverage` 可省略或仅填写部分证据领域。研究结论、证据完整性和交付类型的业务校验由 Agent 负责。不要向 `extra` 填写分类或签署数据。

签署追加须在成果顶层传当前版本号 `expected_revision`，首次签署建卡省略。历史条目分别返回 `review`、`outcome` 和 `outcome_markdown`。Agent 从 `entry.review.selection` 读取快照并结合正文验签。若同一操作键对应多条记录，qdata 返回 409 `ambiguous_save_operation`。

签署查询复用以下研报方法。只有卡片所有者能读取 `result_review`，普通查询默认省略该字段。

- `get_market_research_save(operation_id)` 通过 `search_market_research(body={"page_by": "result", "operation_id": operation_id})` 获取原请求和回执。
- `get_market_research_revision(uid, revision_id)` 通过 `list_market_research_results(uid, through_revision=revision_id, include_review=True)` 自动翻页，按版本升序组装截至该版的签署历史，跳过普通成果。需要按页读取时可直接调用列表方法。
- `get_market_research_result(uid, result_id, include_review=True)` 按成果 ID 读取签署快照和原文，公开接口不支持该选项。

签署、私人标签和条件更新均关闭自动重试。两种响应模式均校验签署回执。遇到超时或无效回执时，先用 `get_market_research_save(operation_id)` 核对原请求及回执，再用 `get_market_research_revision(uid, revision_id)` 和精确成果接口回读，不自动重发。
