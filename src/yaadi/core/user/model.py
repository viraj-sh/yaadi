import uuid
from datetime import UTC, datetime

from pydantic import EmailStr
from sqlalchemy import DateTime, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from yaadi.core.clients import Base


def _now() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


class UserRow(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4, nullable=False
    )
    username: Mapped[str | None] = mapped_column(
        String(64), nullable=True, default=None
    )
    email: Mapped[EmailStr] = mapped_column(
        String(256), index=True, unique=True, nullable=False
    )
    password_hash: Mapped[str] = mapped_column(String(256), nullable=True, default=None)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_now, onupdate=_now
    )
