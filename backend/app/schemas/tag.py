from pydantic import BaseModel, ConfigDict


class TagDefinition(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    key: str
    label: str
    description: str


class IntentTagDefinition(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    key: str
    label: str
    description: str
