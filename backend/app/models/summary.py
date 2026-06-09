from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict
from pydantic import Field


class DiscussionComment(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    by: str
    text: str | None = None
    time: int | None = None
    depth: int = 0


class DiscussionSummaryResult(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    summary: str | None = None


class DiscussionSummaryCacheEntry(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    story_id: int
    summary: DiscussionSummaryResult
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        alias="createdAt",
    )
    model_version: str | None = Field(default=None, alias="modelVersion")
