import uuid

from sqlalchemy import ScalarResult, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from yaadi.core.list.errors import ListAlreadyExists
from yaadi.core.list.model import ListRow


async def add(
    session: AsyncSession,
    *,
    user_id: uuid.UUID,
    workspace_id: uuid.UUID,
    list_name: str,
) -> ListRow:
    row = ListRow(user_id=user_id, workspace_id=workspace_id, name=list_name)
    session.add(row)
    try:
        await session.flush()
    except IntegrityError as exc:
        raise ListAlreadyExists(
            "a list with this name already exists in this workspace"
        ) from exc
    return row


async def get(
    session: AsyncSession,
    *,
    user_id: uuid.UUID,
    workspace_id: uuid.UUID,
    list_id: uuid.UUID,
) -> ListRow | None:
    result = await session.execute(
        select(ListRow).where(
            ListRow.id == list_id,
            ListRow.user_id == user_id,
            ListRow.workspace_id == workspace_id,
        )
    )
    return result.scalar_one_or_none()


async def get_by_name(
    session: AsyncSession,
    *,
    user_id: uuid.UUID,
    workspace_id: uuid.UUID,
    list_name: str,
) -> list[ListRow]:
    result: ScalarResult[ListRow] = await session.scalars(
        select(ListRow).where(
            ListRow.user_id == user_id,
            ListRow.workspace_id == workspace_id,
            func.lower(ListRow.name).contains(list_name.lower()),
        )
    )
    return list(result.all())


async def get_all(
    session: AsyncSession,
    *,
    limit: int,
    offset: int,
    user_id: uuid.UUID,
    workspace_id: uuid.UUID,
) -> list[ListRow]:
    result: ScalarResult[ListRow] = await session.scalars(
        select(ListRow)
        .where(ListRow.user_id == user_id, ListRow.workspace_id == workspace_id)
        .order_by(ListRow.created_at, ListRow.name)
        .limit(limit)
        .offset(offset)
    )
    return list(result.all())


async def update(session: AsyncSession, *, row: ListRow, values: dict) -> ListRow:
    for key, value in values.items():
        setattr(row, key, value)
    try:
        await session.flush()
    except IntegrityError as exc:
        raise ListAlreadyExists(
            "a list with this name already exists in this workspace"
        ) from exc
    return row


async def delete(session: AsyncSession, *, row: ListRow) -> None:
    await session.delete(row)
    await session.flush()
