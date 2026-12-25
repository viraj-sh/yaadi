import uuid

from sqlalchemy import ScalarResult, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from yaadi.core.item.model import ItemRow


async def add(
    session: AsyncSession,
    *,
    user_id: uuid.UUID,
    workspace_id: uuid.UUID,
    list_id: uuid.UUID,
    item_name: str,
    description: str | None,
    checked: bool = False,
    priority: int | None = None,
) -> ItemRow:
    row = ItemRow(
        user_id=user_id,
        workspace_id=workspace_id,
        list_id=list_id,
        name=item_name,
        description=description,
        checked=checked,
        priority=priority,
    )
    session.add(row)
    await session.flush()
    return row


async def get(
    session: AsyncSession,
    *,
    user_id: uuid.UUID,
    workspace_id: uuid.UUID,
    list_id: uuid.UUID,
    item_id: uuid.UUID,
) -> ItemRow | None:
    result = await session.execute(
        select(ItemRow).where(
            ItemRow.id == item_id,
            ItemRow.user_id == user_id,
            ItemRow.workspace_id == workspace_id,
            ItemRow.list_id == list_id,
        )
    )
    return result.scalar_one_or_none()


async def get_all(
    session: AsyncSession,
    *,
    user_id: uuid.UUID,
    workspace_id: uuid.UUID,
    list_id: uuid.UUID,
    limit: int,
    offset: int,
) -> list[ItemRow]:
    result: ScalarResult[ItemRow] = await session.scalars(
        select(ItemRow)
        .where(
            ItemRow.user_id == user_id,
            ItemRow.workspace_id == workspace_id,
            ItemRow.list_id == list_id,
        )
        .order_by(ItemRow.created_at, ItemRow.name)
        .limit(limit)
        .offset(offset)
    )
    return list(result.all())


async def get_by_name(
    session: AsyncSession,
    *,
    user_id: uuid.UUID,
    workspace_id: uuid.UUID,
    list_id: uuid.UUID,
    item_name: str,
) -> list[ItemRow]:
    result: ScalarResult[ItemRow] = await session.scalars(
        select(ItemRow).where(
            ItemRow.user_id == user_id,
            ItemRow.workspace_id == workspace_id,
            ItemRow.list_id == list_id,
            func.lower(ItemRow.name).contains(item_name.lower()),
        )
    )
    return list(result.all())


async def update(session: AsyncSession, *, row: ItemRow, values: dict) -> ItemRow:
    for key, value in values.items():
        setattr(row, key, value)
    await session.flush()
    return row


async def delete(session: AsyncSession, *, row: ItemRow) -> None:
    await session.delete(row)
    await session.flush()
