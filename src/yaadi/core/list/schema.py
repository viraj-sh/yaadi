import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class List(BaseModel):
    model_config = ConfigDict(frozen=True, from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    workspace_id: uuid.UUID
    name: str
    created_at: datetime
    updated_at: datetime

class ListCreate(BaseModel):
    user_id: uuid.UUID
    workspace_id: uuid.UUID
    name: str = Field(min_length = 1, max_length = 64)

class ListUpdate(BaseModel):
    name: str | None = Field(default = None, min_length=1, max_length=64)
