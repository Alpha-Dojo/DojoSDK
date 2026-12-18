"""QData shared catalogs and personal vocabulary."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from dojo._compat import model_dump, model_validate
from dojo.resources.base import AsyncAPIResource, SyncAPIResource
from dojo.types.research import PersonalTagWrite, PrivateTag, TagListRequest, TagListResponse, TagScope

_PATH = "/api/qdata/v1/tags"


def _list_options(scope, page, size, exact_name, fuzzy, lang):
    query = TagListRequest(tag_scope=scope, page=page, size=size, exact_name=exact_name, fuzzy=fuzzy)
    options = {"params": model_dump(query, exclude_none=True)}
    if lang is not None:
        options["headers"] = {"Lang": lang}
    return options


def _write_options(body):
    return {"json": model_dump(model_validate(PersonalTagWrite, body), mode="json", exclude_unset=True), "max_retries": 0}


class Tags(SyncAPIResource):
    def list_tags(
        self,
        *,
        tag_scope: TagScope = "research_topic",
        page: int | None = None,
        size: int | None = None,
        exact_name: str | None = None,
        fuzzy: str | None = None,
        lang: str | None = None,
    ) -> TagListResponse:
        return self._get(_PATH, cast_to=TagListResponse, options=_list_options(tag_scope, page, size, exact_name, fuzzy, lang))

    def create_tag(self, *, body: PersonalTagWrite | dict[str, Any]) -> PrivateTag:
        return self._post(_PATH, cast_to=PrivateTag, options=_write_options(body))

    def update_tag(self, tag_id: str | UUID, *, body: PersonalTagWrite | dict[str, Any]) -> PrivateTag:
        return self._put(f"{_PATH}/{UUID(str(tag_id))}", cast_to=PrivateTag, options=_write_options(body))

    def delete_tag(self, tag_id: str | UUID) -> PrivateTag:
        return self._delete(f"{_PATH}/{UUID(str(tag_id))}", cast_to=PrivateTag, options={"max_retries": 0})


class AsyncTags(AsyncAPIResource):
    async def list_tags(
        self,
        *,
        tag_scope: TagScope = "research_topic",
        page: int | None = None,
        size: int | None = None,
        exact_name: str | None = None,
        fuzzy: str | None = None,
        lang: str | None = None,
    ) -> TagListResponse:
        return await self._get(_PATH, cast_to=TagListResponse, options=_list_options(tag_scope, page, size, exact_name, fuzzy, lang))

    async def create_tag(self, *, body: PersonalTagWrite | dict[str, Any]) -> PrivateTag:
        return await self._post(_PATH, cast_to=PrivateTag, options=_write_options(body))

    async def update_tag(self, tag_id: str | UUID, *, body: PersonalTagWrite | dict[str, Any]) -> PrivateTag:
        return await self._put(f"{_PATH}/{UUID(str(tag_id))}", cast_to=PrivateTag, options=_write_options(body))

    async def delete_tag(self, tag_id: str | UUID) -> PrivateTag:
        return await self._delete(f"{_PATH}/{UUID(str(tag_id))}", cast_to=PrivateTag, options={"max_retries": 0})
