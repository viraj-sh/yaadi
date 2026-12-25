import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class Item(BaseModel):
    model_config = ConfigDict(frozen=True, from_attributes=False)

    id: uuid.UUID
    user_id: uuid.UUID
    workspace_id: uuid.UUID
    list_id: uuid.UUID
    name: str
    description: str | None
    checked: bool
    priority: int | None
    created_at: datetime
    updated_at: datetime


class ItemCreate(BaseModel):
    user_id: uuid.UUID
    workspace_id: uuid.UUID
    list_id: uuid.UUID
    name: str = Field(min_length=1, max_length=128)
    description: str | None = Field(default=None, max_length=1024)
    checked: bool = Field(default=False)
    priority: int | None = Field(default=None, ge=1, le=3)


class ItemUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=128)
    description: str | None = Field(default=None, max_length=1024)
    checked: bool | None = Field(default=None)
    priority: int | None = Field(default=None, ge=1, le=3)
