import uuid
from datetime import datetime
from typing import cast

from sqlalchemy import delete, or_, select
from sqlalchemy.engine import CursorResult
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from yaadi.core.auth.model import SessionRow


async def create_session(
    session: AsyncSession, *, user_id: uuid.UUID, token_hash: str, expires_at: datetime
) -> SessionRow:
    row = SessionRow(user_id=user_id, token_hash=token_hash, expires_at=expires_at)
    session.add(row)
    await session.flush()
    return row


async def find_valid_session(
    session: AsyncSession, *, token_hash: str, now: datetime, idle_cutoff: datetime
) -> SessionRow | None:
    result = await session.execute(
        select(SessionRow)
        .options(joinedload(SessionRow.user))
        .where(
            SessionRow.token_hash == token_hash,
            SessionRow.expires_at > now,
            SessionRow.last_seen_at > idle_cutoff,
        )
    )
    return result.scalar_one_or_none()


async def touch_session(
    session: AsyncSession, *, row: SessionRow, now: datetime
) -> None:
    row.last_seen_at = now
    await session.flush()


async def delete_session_by_token_hash(
    session: AsyncSession, *, token_hash: str
) -> bool:
    row = await session.scalar(
        select(SessionRow).where(SessionRow.token_hash == token_hash)
    )
    if row is None:
        return False
    await session.delete(row)
    await session.flush()
    return True


async def delete_sessions_for_user(
    session: AsyncSession,
    *,
    user_id: uuid.UUID,
    except_session_id: uuid.UUID | None = None,
) -> int:
    stmt = delete(SessionRow).where(SessionRow.user_id == user_id)
    if except_session_id is not None:
        stmt = stmt.where(SessionRow.id != except_session_id)
    result = await session.execute(stmt)
    await session.flush()
    return cast(CursorResult, result).rowcount


async def delete_expired_sessions(
    session: AsyncSession, *, now: datetime, idle_cutoff: datetime
) -> int:
    result = await session.execute(
        delete(SessionRow).where(
            or_(SessionRow.expires_at <= now, SessionRow.last_seen_at <= idle_cutoff)
        )
    )
    await session.flush()
    return cast(CursorResult, result).rowcount
