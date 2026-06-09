from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field

from app.core.constants import DEFAULT_INTENT_TAG, DEFAULT_TECHNICAL_TAG


class StoryClassification(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    tags: list[str] = Field(default_factory=lambda: [DEFAULT_TECHNICAL_TAG])
    intent_tags: list[str] = Field(
        default_factory=lambda: [DEFAULT_INTENT_TAG],
        alias="intentTags",
    )


class StoryClassificationCacheEntry(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    story_id: int
    classification: StoryClassification
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        alias="createdAt",
    )
    model_version: str | None = Field(default=None, alias="modelVersion")
