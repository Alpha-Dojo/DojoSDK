"""Transport contracts shared by the sync and async qdata clients."""

from __future__ import annotations

import inspect
import json
from contextlib import asynccontextmanager
from unittest.mock import Mock

import httpx
import pytest
from pydantic import ValidationError

from dojo import AsyncDojo, Dojo, DojoError
from dojo._exceptions import APIResponseValidationError, APITimeoutError
from dojo.resources.analysis import Analysis
from dojo.types import (
    CategoryTag,
    PersonalTagWrite,
    PrivateTag,
    TagSummary,
    ResearchAggregateResponse,
    ResearchResultSummaryListResponse,
    ResearchTopicTag,
    SaveReceipt,
)

pytestmark = pytest.mark.unit
TAG = "956744a0-34c8-4ad4-a7bb-6dae68064a01"
TOPIC = "5d351a4c-81af-4ef2-803c-000000000005"
PRIVATE = dict(tag_id=TAG, tag_scope="research_user_tag", tag_name="watch", display_name="watch")
CATEGORY = dict(
    tag_id=TOPIC,
    tag_scope="research_category",
    tag_name="chip",
    display_name="chip",
    extra=dict(code="TOP-T1", group_code="T", taxonomy_version="research-category/v1"),
)
CARD = dict(research_uid="r1", title="title", description="desc")
WINDOW = dict(start_date="2026-12-01", end_date="2026-12-02")
ROOT = dict(
    CARD,
    visibility="private",
    status="untracked",
    observation_window=None,
    sector_id=None,
    impact=None,
    owner_user_id="owner",
    timeline_source="producer",
)
RESULT = dict(
    task_name="test",
    observation_window=WINDOW,
    outcome="<p>summary</p>",
    outcome_markdown="full",
    generation_time="2026-12-03T00:00:00Z",
    job_run_id="job",
)
META = dict(
    schema_version="qdata-research-metadata/v1",
    taxonomy_version="research-category/v1",
    category_codes=["TOP-T1"],
    keywords=["HBM"],
    dimensions=dict(
        trigger="ENTITY_FUNDAMENTAL_VALUATION",
        deliverable="DEEP_RESEARCH_MEMO",
        premise="VERIFIED",
        readiness="ADVISORY_COMPLETE",
    ),
    as_of="2026-12-02T00:00:00Z",
    coverage=dict.fromkeys(
        (
            "PRIMARY_FACTUAL",
            "FUNDAMENTAL_VALUATION",
            "MARKET_PRICING_CONSENSUS",
            "CAUSAL_COMPARATIVE",
            "STRUCTURAL_LEGAL_EXECUTION",
            "DISCONFIRMING_AND_GAPS",
        ),
        "SUPPORTED",
    ),
)
SAVED = dict(
    operation_id="op",
    research_uid="r1",
    result_id=901,
    revision_id=1,
    job_run_id="job",
    committed_at="2026-12-03T00:00:00Z",
    request_hash="a" * 64,
    selection_hash="b" * 64,
)
REVIEW = dict(
    request=dict(operation_id="op", selection_hash=SAVED["selection_hash"], intent={"mode": "FULL"}),
    selection={"mode": "FULL"},
    audience_hash="c" * 64,
)
PAGE = dict(page=1, size=10, total_num=1, total_page=1, num=1)


def review_page(entry, *, search=False, page=1, total=1):
    receipt = entry["receipt"]
    signed = dict(actor_id="owner", revision_id=receipt["revision_id"], parent_revision=entry["parent_revision"], review=entry["review"], receipt=receipt)
    row = dict(RESULT, research_uid="r1", result_id=receipt["result_id"], result_review=signed)
    result = dict(PAGE, page=page, size=1, total_num=total, total_page=total, data=[row])
    if search:
        result["page_by"] = "result"
        row.update(owner_user_id="owner", visibility="private", status="untracked")
    return result


@asynccontextmanager
async def transport(async_mode, responses, *, raw=False, anonymous=False):
    seen = []

    def handler(request):
        seen.append(request)
        reply = responses.pop(0)
        if reply == "timeout":
            raise httpx.ReadTimeout("uncertain", request=request)
        return httpx.Response(200, json={"code": 0, "data": reply})

    http, sdk = (httpx.AsyncClient, AsyncDojo) if async_mode else (httpx.Client, Dojo)
    client = http(transport=httpx.MockTransport(handler))
    api = sdk(
        online=True,
        api_key="test",
        http_client=client,
        return_raw_data=raw,
        anonymous=anonymous,
        default_headers={"UserId": "owner", "OrgId": "org"},
    )
    try:
        yield api, seen
        assert not responses
    finally:
        if async_mode:
            await client.aclose()
        else:
            client.close()


async def call(value):
    return await value if inspect.isawaitable(value) else value


@pytest.mark.asyncio
@pytest.mark.parametrize("async_mode", [False, True])
async def test_catalog_and_private_writes(async_mode):
    renamed = dict(PRIVATE, tag_name="renamed", display_name="renamed")
    responses = [dict(PAGE, data=[CATEGORY]), dict(PAGE, data=[PRIVATE]), PRIVATE, renamed, renamed]
    async with transport(async_mode, responses) as (api, seen):
        items = await call(api.tags.list_tags(tag_scope="research_category", lang="en", page=2, size=5, fuzzy="chip"))
        assert isinstance(items.data[0], CategoryTag) and items.data[0].extra.code == "TOP-T1"
        assert seen[0].headers["Lang"] == "en" and seen[0].url.params["page"] == "2"
        items = await call(api.tags.list_tags(tag_scope="research_user_tag", exact_name="watch"))
        assert isinstance(items.data[0], PrivateTag) and items.data[0].model_dump(mode="json") == PRIVATE
        body = {"tag_scope": "research_user_tag", "tag_name": "watch"}
        created = await call(api.tags.create_tag(body=PersonalTagWrite(**body)))
        assert isinstance(created, TagSummary) and created.model_dump(mode="json") == PRIVATE
        assert json.loads(seen[-1].content) == body
        updated = await call(api.tags.update_tag(TAG, body=PersonalTagWrite(tag_name=" renamed ")))
        assert updated.model_dump(mode="json") == renamed
        assert json.loads(seen[-1].content) == {"tag_name": "renamed"}
        assert await call(api.tags.delete_tag(TAG)) == updated
        assert "If-Match" not in seen[-1].headers and not seen[-1].content
        assert seen[-1].url.path == f"/api/qdata/v1/tags/{TAG}"
        assert [r.method for r in seen] == ["GET", "GET", "POST", "PUT", "DELETE"]
        for bad in (dict(body, creator="someone"), dict(body, tag_scope="research_topic"), dict(body, tag_name="x" * 257), dict(body, names={})):
            with pytest.raises(ValidationError):
                await call(api.tags.create_tag(body=bad))


@pytest.mark.asyncio
@pytest.mark.parametrize("async_mode", [False, True])
async def test_card_result_and_search_wire(async_mode):
    topic = dict(tag_id=TOPIC, tag_name="tech", display_name="Tech", tag_scope="research_topic")
    saved = dict(
        ROOT,
        my_tags=[PRIVATE],
        tags=[topic],
        card_metadata=dict(question="why?"),
        latest_result=dict(RESULT, research_uid="r1", result_id=902),
    )
    dimensions = dict(META["dimensions"], horizon="SHORT", trigger="POLICY_CHANGE", deliverable="POLICY_NOTE", readiness="PENDING")
    meta = dict(META, dimensions=dimensions)
    old = dict(
        RESULT,
        result_id=901,
        research_uid="r1",
        status="untracked",
        visibility="private",
        owner_user_id="owner",
        tags=[topic],
        result_metadata=dict(meta, as_of="2026-12-02T00:00:00", category_refs=[dict(CATEGORY["extra"], tag_id=TOPIC)]),
    )
    page = dict(PAGE, data=[old], page_by="result")
    responses = [
        ROOT,
        saved,
        dict(saved, my_tags=[]),
        dict(PAGE, data=[saved]),
        page,
        old,
        {"result_id": 901},
        {"result_id": 901},
        dict(PAGE, data=[dict(saved, matched_result_id=901)]),
        page,
    ]
    async with transport(async_mode, responses) as (api, seen):
        analysis = api.analysis
        empty = await call(analysis.create_market_research(body=CARD))
        assert isinstance(empty, ResearchAggregateResponse) and empty.status == "untracked" and empty.my_tags is None
        assert json.loads(seen[-1].content) == dict(CARD, visibility="private")
        detail = await call(analysis.get_market_research("r1", include_my_tags=True))
        assert detail.latest_result.result_id == 902
        assert detail.my_tags[0].model_dump(mode="json") == PRIVATE and isinstance(detail.tags[0], ResearchTopicTag)
        assert seen[-1].url.params["include_my_tags"] == "true"
        clear = dict(user_tag_ids=[])
        assert (await call(analysis.update_market_research("r1", body=clear))).my_tags == []
        assert json.loads(seen[-1].content) == clear
        cards = await call(analysis.list_market_research(include_my_tags=True, status="untracked"))
        assert cards.data[0].card_metadata.question == "why?"
        results = await call(analysis.list_market_research(page_by="result", topic_ids=[TOPIC, TAG], is_insight=False))
        assert isinstance(results, ResearchResultSummaryListResponse)
        assert seen[-1].url.params["topic_ids"] == f"{TOPIC},{TAG}" and seen[-1].url.params["is_insight"] == "false"
        result = await call(analysis.get_market_research_result("r1", 901, result_content_fields="outcome,outcome_markdown"))
        assert result.result_id == 901
        assert result.result_metadata.category_refs[0].code == "TOP-T1"
        assert result.result_metadata.dimensions == dimensions
        assert "trigger" not in result.result_metadata.model_dump()
        assert result.result_metadata.as_of.isoformat() == "2026-12-02T00:00:00"
        assert seen[-1].url.path.endswith("/r1/results/901")
        assert seen[-1].url.params["result_content_fields"] == "outcome,outcome_markdown"
        marks = dict(is_insight=False, expected_is_insight=True, expected_topic_ids=[TOPIC], tags={"topic": []})
        await call(analysis.update_market_research_result("r1", 901, body=marks))
        assert json.loads(seen[-1].content) == marks
        await call(
            analysis.create_market_research_result("r1", body=dict(RESULT, tags={"topic": [{"tag_name": "tech"}]}, result_metadata=meta))
        )
        data = json.loads(seen[-1].content)
        assert data["tags"]["topic"] == [{"tag_name": "tech"}] and "topic_ids" not in data
        assert "research_metadata" not in data
        assert data["result_metadata"]["dimensions"] == dimensions
        assert not {"trigger", "deliverable", "purpose", "premise", "readiness"}.intersection(data["result_metadata"])
        query = dict(user_tag_ids=[TAG], category_codes=["TOP-T1"], keywords=["HBM"], dimensions={"trigger": ["POLICY_CHANGE"], "horizon": ["SHORT", "LONG"]})
        cards = await call(analysis.search_market_research(body=query))
        assert cards.data[0].matched_result_id == 901 and json.loads(seen[-1].content) == query
        assert not seen[-1].url.query and seen[-1].url.path.endswith("/research/search")
        results = await call(analysis.search_market_research(body=dict(query, page_by="result")))
        assert results.data[0].result_id == 901


@pytest.mark.asyncio
@pytest.mark.parametrize("async_mode", [False, True])
@pytest.mark.parametrize("raw", [False, True])
async def test_signed_save_recovery_and_validation(async_mode, raw):
    lookup = dict(request=REVIEW["request"], receipt=SAVED)
    entry = dict(receipt=SAVED, review=REVIEW, outcome=RESULT["outcome"], outcome_markdown=RESULT["outcome_markdown"], parent_revision=None)
    version = dict(research_uid="r1", revision_id=1, owner_user_id="owner", entries=[entry])
    async with transport(async_mode, [SAVED, "timeout", review_page(entry, search=True), review_page(entry), {"result_id": 901}, ROOT], raw=raw) as (api, seen):
        snapshot = dict(RESULT, review=REVIEW, result_metadata=META, topic_ids=[TOPIC], is_insight=False)
        card = dict(CARD, observation_window=WINDOW, card_metadata=dict(question="why?", user_tags=["watch"]), initial_result=snapshot)
        receipt = await call(api.analysis.create_market_research(body=card))
        assert receipt == SAVED if raw else isinstance(receipt, SaveReceipt)
        sent = json.loads(seen[0].content)
        assert "expected_revision" not in sent["initial_result"]
        snapshot["expected_revision"] = 1
        assert sent["status"] == "untracked" and sent["initial_result"]["review"] == REVIEW
        assert sent["initial_result"]["is_insight"] is False and "expected_topic_ids" not in sent["initial_result"]
        with pytest.raises(APITimeoutError):
            await call(api.analysis.create_market_research_result("r1", body=snapshot))
        with pytest.raises(ValueError):
            await call(api.analysis.get_market_research_save(None))
        recovered = await call(api.analysis.get_market_research_save("op"))
        assert recovered == lookup if raw else recovered.receipt.result_id == 901
        reopened = await call(api.analysis.get_market_research_revision("r1", 1))
        assert reopened == version if raw else reopened.entries[0].receipt.result_id == 901
        assert [r.method for r in seen] == ["POST", "POST", "POST", "GET"]
        assert seen[2].url.path.endswith("/research/search")
        assert json.loads(seen[2].content) == {"page_by": "result", "operation_id": "op"}
        assert seen[3].url.path.endswith("/r1/results")
        assert seen[3].url.params["through_revision"] == "1" and seen[3].url.params["include_review"] == "true"
        for r in seen:
            assert "X-Research-Service-Token" not in r.headers
            assert r.headers["Authorization"] == "Bearer test"
            assert r.headers["UserId"] == "owner" and r.headers["OrgId"] == "org"
            assert "Idempotency-Key" not in r.headers
        with pytest.raises(APIResponseValidationError):
            await call(api.analysis.create_market_research_result("r1", body=snapshot))
        await call(api.analysis.get_market_research("r1"))
        assert "X-Research-Service-Token" not in seen[-1].headers and "Idempotency-Key" not in seen[-1].headers


@pytest.mark.asyncio
@pytest.mark.parametrize("async_mode", [False, True])
@pytest.mark.parametrize("raw", [False, True])
async def test_opaque_review_and_separate_revision_bodies(async_mode, raw):
    request = dict(operation_id="op", selection_hash="agent:hash", intent={"mode": "SELECTED", "destination": {"scope": "KS3"}})
    review = dict(request=request, audience_hash="agent:audience", selection={"external": [1, None], "topics": ["custom"]})
    snapshot = dict(RESULT, review=review, expected_revision=1, extra=dict(question="legacy", review="note", user_tags=["watch"]))
    receipt = dict(SAVED, selection_hash="agent:hash", revision_id=2)
    entry = dict(receipt=receipt, review=review, outcome=RESULT["outcome"], outcome_markdown=RESULT["outcome_markdown"], parent_revision=1)
    first = dict(entry, receipt=dict(SAVED, operation_id="start", result_id=900), parent_revision=None,
                 review=dict(REVIEW, request=dict(REVIEW["request"], operation_id="start")))
    version = dict(research_uid="r1", revision_id=2, owner_user_id="owner", entries=[first, entry])
    lookup = dict(request=request, receipt=receipt)
    responses = [receipt, review_page(entry, search=True), review_page(first, total=2), review_page(entry, total=2, page=2),
                 review_page(entry)["data"][0], review_page(entry)]
    async with transport(async_mode, responses, raw=raw) as (api, seen):
        await call(api.analysis.create_market_research_result("r1", body=snapshot))
        sent = json.loads(seen[0].content)
        assert sent["review"] == review and sent["expected_revision"] == 1
        assert "result_metadata" not in sent and sent["extra"] == snapshot["extra"]
        recovered = await call(api.analysis.get_market_research_save("op"))
        assert recovered == lookup if raw else recovered.request.selection_hash == "agent:hash"
        history = await call(api.analysis.get_market_research_revision("r1", 2))
        assert [r.url.params["page"] for r in seen[2:4]] == ["1", "2"]
        detail = await call(api.analysis.get_market_research_result("r1", 901, include_review=True))
        assert seen[4].url.params["include_review"] == "true"
        assert detail["result_review"]["receipt"] == receipt if raw else detail.result_review.receipt.result_id == 901
        with pytest.raises(APIResponseValidationError):
            await call(api.analysis.get_market_research_revision("r1", 2))
        if raw:
            assert history == version
        else:
            item = history.entries[-1]
            assert "selection" not in item.model_dump() and "destination" not in history.model_dump()
            assert item.review.model_dump() == review
            assert (item.outcome, item.outcome_markdown) == (RESULT["outcome"], RESULT["outcome_markdown"])


@pytest.mark.asyncio
@pytest.mark.parametrize("async_mode", [False, True])
async def test_public_metadata_and_anonymous_access(async_mode):
    page = dict(PAGE, data=[], page_by="result", total_num=0, num=0)
    metadata = dict(
        META,
        category_codes=[],
        category_refs=[],
        dimensions={"horizon": "SHORT", "trigger": "POLICY_CHANGE"},
        subjects=[{"canonical_entity_id": "issuer", "instrument": {"market": "US", "symbol": "ABC"}}],
    )
    exact = dict(RESULT, research_uid="public.v1", result_id=901, result_metadata=metadata)
    card = dict(ROOT, research_uid="public.v1", visibility="public", is_editor_pick=False, card_metadata={"question": "What drives demand?"})
    cards = dict(PAGE, data=[card])
    async with transport(async_mode, [dict(PAGE, data=[CATEGORY]), cards, page, exact], anonymous=True) as (api, seen):
        await call(api.tags.list_tags(tag_scope="research_category"))
        assert "UserId" not in seen[0].headers and "OrgId" not in seen[0].headers
        listed = await call(api.analysis.list_public_market_research())
        item = listed.data[0]
        assert item.card_metadata.model_dump() == card["card_metadata"]
        assert item.signed_revision is None and item.my_tags is None
        result = await call(api.analysis.list_public_market_research(page_by="result", is_insight=False))
        assert result.page_by == "result"
        public = await call(api.analysis.get_market_research_result("public.v1", 901, public=True))
        assert public.result_id == 901 and "my_tags" not in public.model_dump()
        assert public.result_metadata.model_dump(mode="json") == metadata
        assert seen[-1].url.path.endswith("/public_research/public.v1/results/901")
        with pytest.raises(DojoError):
            await call(api.tags.list_tags(tag_scope="research_user_tag"))
        with pytest.raises(DojoError):
            await call(api.analysis.get_market_research_result("r1", 901))

    query = dict(
        scope="public",
        page_by="result",
        dimensions={"horizon": ["SHORT"], "trigger": ["POLICY_CHANGE"]},
        keywords=metadata["keywords"],
        markets=["US"],
        symbols=["ABC"],
        canonical_entity_ids=["issuer"],
        as_of_from=metadata["as_of"],
        as_of_to=metadata["as_of"],
    )
    row = dict(exact, visibility="public", status="untracked", owner_user_id="another")
    async with transport(async_mode, [cards, dict(PAGE, data=[row], page_by="result")]) as (api, seen):
        found = await call(api.analysis.search_market_research(body={"scope": "public"}))
        assert found.data[0].card_metadata == item.card_metadata
        result = await call(api.analysis.search_market_research(body=query))
        assert json.loads(seen[-1].content) == query
        assert result.data[0].result_metadata == public.result_metadata


@pytest.mark.asyncio
@pytest.mark.parametrize("async_mode", [False, True])
async def test_signed_tracking_and_optional_classification(async_mode):
    meta = dict(META, dimensions={"horizon": "SHORT"}, coverage={"PRIMARY_FACTUAL": "MISSING"})
    snapshot = dict(RESULT, review=REVIEW, result_metadata=meta)
    card = dict(CARD, status="tracking", observation_window=WINDOW, card_metadata={"question": "Why?"}, initial_result=snapshot)
    edit = dict(card_metadata={"question": "Updated question?"})
    updated = dict(ROOT, card_metadata=edit["card_metadata"], signed_revision=1)
    async with transport(async_mode, [SAVED, updated, dict(SAVED, operation_id="next", revision_id=2, result_id=902)]) as (api, seen):
        with pytest.raises(ValidationError):
            await call(api.analysis.create_market_research(body=dict(card, visibility="public")))
        await call(api.analysis.create_market_research(body=card))
        sent = json.loads(seen[0].content)
        assert sent["status"] == "tracking" and sent["visibility"] == "private"
        assert sent["initial_result"]["result_metadata"] == meta
        assert sent["initial_result"]["review"]["request"]["operation_id"] == "op"
        current = await call(api.analysis.update_market_research("r1", body=edit))
        assert seen[1].method == "PUT" and json.loads(seen[1].content) == edit
        assert current.card_metadata.question == "Updated question?" and current.signed_revision == 1
        del meta["coverage"]
        snapshot["expected_revision"] = current.signed_revision
        snapshot["review"] = dict(REVIEW, request=dict(REVIEW["request"], operation_id="next"))
        receipt = await call(api.analysis.create_market_research_result("r1", body=snapshot))
        assert receipt.revision_id == 2
        sent = json.loads(seen[2].content)
        assert sent["expected_revision"] == 1 and sent["result_metadata"] == meta


def test_reject_invalid_inputs_before_writing():
    client = Mock()
    api = Analysis(client)
    for body in (dict(user_tag_ids=None), dict(user_tag_ids=[TAG, TAG]), dict(user_tag_ids=[], title="x"), dict(card_metadata=None), dict(card_metadata={"question": ""})):
        with pytest.raises(ValueError):
            api.update_market_research("r", body=body)
    for body in (dict(is_insight=False), dict(tags={"topic": []}, topic_ids=[], expected_topic_ids=[]), dict(topic_ids=None)):
        with pytest.raises(ValueError):
            api.update_market_research_result("r", 901, body=body)
    for body in (
        dict(RESULT, expected_is_insight=True, is_insight=False),
        dict(RESULT, research_entry={}),
        dict(RESULT, result_review={}),
        dict(RESULT, extra={"result_review": {}}),
        dict(RESULT, result_metadata=dict(META, category_codes=["invalid"])),
        dict(RESULT, result_metadata=dict(META, trigger="INVALID_LOCATION")),
        dict(RESULT, extra={"signing": {}}),
        dict(RESULT, expected_revision=1),
    ):
        with pytest.raises(ValueError):
            api.create_market_research_result("r", body=body)
    with pytest.raises(ValueError):
        api.create_market_research(body=dict(CARD, initial_result=RESULT))
    with pytest.raises(ValueError):
        api.list_market_research(page_by="result", result_view="cover")
    with pytest.raises(ValueError):
        api.list_market_research(is_insight=False)
    with pytest.raises(ValueError):
        api.search_market_research(body={"triggers": ["INVALID_LOCATION"]})
    assert not client.mock_calls
