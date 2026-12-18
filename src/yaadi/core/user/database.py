import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from yaadi.core.user.errors import UserAlreadyExists
from yaadi.core.user.model import UserRow


async def add(session: AsyncSession, *, email: str, password_hash: str, username: str | None = None) -> UserRow:
    row = UserRow(email=email, password_hash=password_hash, username=username)
    session.add(row)
    try:
        await session.flush()
    except IntegrityError as exc:
        raise UserAlreadyExists("a user with this email already exists") from exc
    return row

async def get(session: AsyncSession, *, user_id: uuid.UUID) -> UserRow | None:
    return await session.get(UserRow, user_id)
