from pydantic import BaseModel, ConfigDict, Field


class StoryBase(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    title: str
    by: str
    score: int
    descendants: int
    time: int
    url: str | None = None
    text: str | None = None
    tags: list[str] = Field(default_factory=list)
    intent_tags: list[str] = Field(default_factory=list, alias="intentTags")


class StoryListItem(StoryBase):
    pass


class StoryDetail(StoryBase):
    summary: str | None = None
