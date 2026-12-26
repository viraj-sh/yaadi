from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from yaadi.core.user.schema import User


class RegisterInput(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    username: str | None = Field(default=None, max_length=64)


class LoginInput(BaseModel):
    email: EmailStr
    password: str


class AuthResult(BaseModel):
    token: str
    user: User
    expires_at: datetime


class RegisterResult(BaseModel):
    verification_required: bool = False
