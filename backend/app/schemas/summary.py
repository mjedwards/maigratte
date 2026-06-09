from pydantic import BaseModel, ConfigDict


class StorySummary(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    summary: str
