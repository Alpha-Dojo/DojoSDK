"""QData catalog, result classification and authenticated save contracts."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal, Union
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictBool, StringConstraints, model_validator


class StrictInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ResearchResponse(BaseModel):
    """Keep missing fields distinct from explicit nulls when parsing qdata responses."""

    model_config = ConfigDict(extra="allow")


class SignedResponse(ResearchResponse):
    """Validate even when returning the original JSON payload."""


SharedScope = Literal["research_topic", "investment_style", "research_category"]
TagScope = Literal[SharedScope, "research_user_tag"]
TagName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=256, pattern=r"^[^\x00]+$")]


class PersonalTagWrite(StrictInput):
    tag_scope: Literal["research_user_tag"] = "research_user_tag"
    tag_name: TagName


class CategoryExtra(StrictInput):
    code: str = Field(pattern=r"^TOP-[MSTIRCHF][1-5]$")
    group_code: Literal["M", "S", "T", "I", "R", "C", "H", "F"]
    taxonomy_version: Literal["research-category/v1"]


class InvestmentStyleExtra(StrictInput):
    code: str = Field(pattern=r"^[a-z][a-z0-9_]{0,63}$")
    description: dict[Literal["zh-Hans", "en"], str] = Field(default_factory=dict)
    icon: str = Field(default="portfolio", pattern=r"^[a-z][a-z0-9-]{0,63}$")
    sort_order: int = Field(default=100, strict=True, ge=0, le=1000000)


class TagSummary(ResearchResponse):
    tag_id: UUID
    tag_scope: TagScope
    tag_name: str
    display_name: str


class PrivateTag(TagSummary):
    tag_scope: Literal["research_user_tag"]


class ResearchTopicTag(TagSummary):
    tag_scope: Literal["research_topic"]


class CategoryTag(TagSummary):
    tag_scope: Literal["research_category"]
    extra: CategoryExtra


class StyleTag(TagSummary):
    tag_scope: Literal["investment_style"]
    extra: InvestmentStyleExtra


class TagListResponse(ResearchResponse):
    page: int
    size: int
    total_num: int
    total_page: int
    num: int
    data: list[Annotated[Union[ResearchTopicTag, CategoryTag, StyleTag, PrivateTag], Field(discriminator="tag_scope")]]


class TagListRequest(StrictInput):
    tag_scope: TagScope = "research_topic"
    page: int | None = Field(default=None, ge=1)
    size: int | None = Field(default=None, ge=1)
    exact_name: str | None = Field(default=None, min_length=1, max_length=256)
    fuzzy: str | None = Field(default=None, min_length=1, max_length=256)


class TopicRef(StrictInput):
    tag_id: UUID | None = None
    tag_name: TagName | None = None

    @model_validator(mode="after")
    def check_reference(self):
        if not self.model_fields_set or any(getattr(self, k) is None for k in self.model_fields_set):
            raise ValueError("A topic requires a non-null tag_id or tag_name")
        return self


class ResearchTags(StrictInput):
    topic: list[TopicRef] = Field(max_length=100)


class ResearchMarks(StrictInput):
    tags: ResearchTags | None = None
    topic_ids: list[UUID] | None = Field(default=None, max_length=100)
    expected_topic_ids: list[UUID] | None = Field(default=None, max_length=100)
    is_insight: StrictBool | None = None
    expected_is_insight: StrictBool | None = None

    @model_validator(mode="after")
    def check_marks(self):
        fields = self.model_fields_set & ResearchMarks.model_fields.keys()
        if any(getattr(self, k) is None for k in fields) or {"tags", "topic_ids"} <= fields:
            raise ValueError("Use either tags or topic_ids and omit unset marks")
        if "expected_topic_ids" in fields and not fields.intersection({"tags", "topic_ids"}):
            raise ValueError("expected_topic_ids requires a topic change")
        if "expected_is_insight" in fields and "is_insight" not in fields:
            raise ValueError("expected_is_insight requires a selection change")
        return self

    def check_write(self, *, update: bool):
        fields = self.model_fields_set
        if ("expected_topic_ids" in fields) != (update and bool({"tags", "topic_ids"} & fields)):
            raise ValueError("Only topic updates require expected_topic_ids")
        if ("expected_is_insight" in fields) != (update and "is_insight" in fields):
            raise ValueError("Only selection updates require expected_is_insight")


class ResearchMarkUpdate(ResearchMarks):
    @model_validator(mode="after")
    def check_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one mark must be changed")
        self.check_write(update=True)
        return self


Keyword = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=48, pattern=r"^[^,#，;；\x00-\x1f]+$")]
Question = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
Digest = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]
Code = Annotated[str, StringConstraints(pattern=r"^TOP-[MSTIRCHF][1-5]$")]
DimensionName = Annotated[str, StringConstraints(pattern=r"^[a-zA-Z][a-zA-Z0-9_-]{0,63}$")]
DimensionValue = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=128)]
DimensionOptions = Annotated[list[DimensionValue], Field(min_length=1, max_length=100)]


class CardQuestion(StrictInput):
    question: Question = Field(description="Research question visible to everyone who can read the card. Publishing the card also publishes this question.")


class CardMetadata(CardQuestion):
    user_tags: list[TagName] = Field(default_factory=list, max_length=16)

    @model_validator(mode="after")
    def distinct_names(self):
        if len(set(name.casefold() for name in self.user_tags)) != len(self.user_tags):
            raise ValueError("duplicate user_tags")
        return self


class ResultMetadata(StrictInput):
    schema_version: Literal["qdata-research-metadata/v1"]
    taxonomy_version: Literal["research-category/v1"]
    category_codes: list[Code] = Field(max_length=26)
    keywords: list[Keyword] = Field(max_length=16)
    as_of: AwareDatetime
    coverage: dict[DimensionValue, DimensionValue] = Field(default_factory=dict)
    dimensions: dict[DimensionName, DimensionValue] = Field(default_factory=dict, max_length=32)
    subjects: list[dict] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_classification(self):
        if self.dimensions.keys() & (type(self).model_fields.keys() | {"category_refs"}):
            raise ValueError("Use the existing result_metadata field for built-in dimensions")
        if len(set(self.category_codes)) != len(self.category_codes):
            raise ValueError("duplicate category_codes")
        if len({word.casefold() for word in self.keywords}) != len(self.keywords):
            raise ValueError("duplicate keywords")
        return self


class SaveRequest(StrictInput):
    operation_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,128}$")
    intent: dict
    selection_hash: str


class SignedReview(StrictInput):
    request: SaveRequest
    audience_hash: str
    # The SDK transports the snapshot without interpreting its contents.
    selection: dict


class SaveReceipt(SignedResponse):
    operation_id: str
    research_uid: str
    result_id: int = Field(strict=True, gt=0)
    revision_id: int = Field(strict=True, gt=0)
    job_run_id: str
    committed_at: AwareDatetime
    request_hash: Digest
    selection_hash: str


class ResultReview(ResearchResponse):
    actor_id: str
    revision_id: int = Field(strict=True, gt=0)
    parent_revision: int | None
    review: SignedReview
    receipt: SaveReceipt


class ResearchSearch(StrictInput):
    operation_id: str | None = Field(default=None, pattern=r"^[A-Za-z0-9_-]{1,128}$")
    page: int = Field(default=1, ge=1)
    size: int = Field(default=10, ge=1, le=100)
    page_by: Literal["research", "result"] = "research"
    scope: Literal["mine", "starred", "public"] | None = None
    status: Literal["tracking", "untracked"] | None = None
    user_tag_ids: list[UUID] = Field(default_factory=list, max_length=16)
    topic_ids: list[UUID] = Field(default_factory=list, max_length=100)
    is_insight: bool | None = Field(default=None, strict=True)
    category_codes: list[Code] = Field(default_factory=list, max_length=26)
    keywords: list[Keyword] = Field(default_factory=list, max_length=16)
    dimensions: dict[DimensionName, DimensionOptions] = Field(default_factory=dict, max_length=32)
    markets: list[str] = Field(default_factory=list, max_length=50)
    symbols: list[str] = Field(default_factory=list, max_length=100)
    canonical_entity_ids: list[str] = Field(default_factory=list, max_length=100)
    as_of_from: AwareDatetime | None = None
    as_of_to: AwareDatetime | None = None

    @model_validator(mode="after")
    def check_interval(self):
        if self.operation_id and (self.page_by != "result" or self.scope == "public"):
            raise ValueError("operation_id requires a private result search")
        if self.as_of_from and self.as_of_to and self.as_of_from > self.as_of_to:
            raise ValueError("Invalid as_of interval")
        return self


class CategoryRef(CategoryExtra):
    tag_id: UUID


class ResultMetadataResponse(ResearchResponse):
    schema_version: str
    taxonomy_version: str
    category_codes: list[str]
    category_refs: list[CategoryRef]
    keywords: list[str] | None = None
    as_of: datetime | None = None
    coverage: dict[str, str] | None = None
    dimensions: dict[str, str] | None = None
    subjects: list[dict] | None = None

class ResearchSaveLookup(SignedResponse):
    request: SaveRequest
    receipt: SaveReceipt

    @model_validator(mode="after")
    def check_receipt(self):
        if self.request.operation_id != self.receipt.operation_id:
            raise ValueError("Save request and receipt disagree")
        return self


class ResearchRevisionEntry(ResearchResponse):
    receipt: SaveReceipt
    parent_revision: int | None
    review: SignedReview
    outcome: str
    outcome_markdown: str


class ResearchRevision(SignedResponse):
    research_uid: str
    revision_id: int = Field(strict=True, gt=0)
    owner_user_id: str
    entries: list[ResearchRevisionEntry]
