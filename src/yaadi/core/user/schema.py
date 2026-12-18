import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class User(BaseModel):
    model_config = ConfigDict(frozen=True, from_attributes=True)

    id: uuid.UUID
    username: str | None
    email: str
    created_at: datetime
    updated_at: datetime


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    username: str | None = Field(default=None, max_length=64)


class UserUpdate(BaseModel):
    username: str | None = Field(default=None, max_length=64)
    email: EmailStr | None = Field(default=None)


class UserPasswordUpdate(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6)
