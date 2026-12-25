import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class Workspace(BaseModel):
    model_config = ConfigDict(frozen=True, from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime


class WorkspaceCreate(BaseModel):
    user_id: uuid.UUID
    name: str = Field(min_length=1, max_length=64)
    description: str | None = Field(default=None, max_length=256)

class WorkspaceUpdate(BaseModel):
    name: str | None = Field(default = None, min_length=1, max_length=64)
    description: str | None = Field(default=None, max_length=256)
