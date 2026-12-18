import uuid

from sqlalchemy import ScalarResult, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from yaadi.core.user.errors import UserAlreadyExists
from yaadi.core.user.model import UserRow


async def add(
    session: AsyncSession,
    *,
    email: str,
    password_hash: str,
    username: str | None = None,
) -> UserRow:
    row = UserRow(email=email, password_hash=password_hash, username=username)
    session.add(row)
    try:
        await session.flush()
    except IntegrityError as exc:
        raise UserAlreadyExists("a user with this email already exists") from exc
    return row


async def get(session: AsyncSession, *, user_id: uuid.UUID) -> UserRow | None:
    return await session.get(UserRow, user_id)


async def get_by_email(session: AsyncSession, *, email: str) -> UserRow | None:
    result = await session.execute(
        select(UserRow).where(func.lower(UserRow.email) == email.lower())
    )
    return result.scalar_one_or_none()


async def list_all(session: AsyncSession, *, limit: int, offset: int) -> list[UserRow]:
    result: ScalarResult[UserRow] = await session.scalars(
        select(UserRow)
        .order_by(UserRow.created_at, UserRow.id)
        .limit(limit)
        .offset(offset)
    )
    return list(result.all())


async def update(session: AsyncSession, *, row: UserRow, values: dict) -> UserRow:
    for key, value in values.items():
        setattr(row, key, value)
    try:
        await session.flush()
    except IntegrityError as exc:
        raise UserAlreadyExists("a user with this email already exists") from exc
    return row


async def update_password(
    session: AsyncSession, *, row: UserRow, password_hash: str
) -> UserRow:
    row.password_hash = password_hash
    await session.flush()
    return row


async def delete(session: AsyncSession, *, row: UserRow) -> None:
    await session.delete(row)
    await session.flush()
