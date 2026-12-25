import uuid

from sqlalchemy import ScalarResult, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from yaadi.core.workspace.errors import WorkspaceAlreadyExists
from yaadi.core.workspace.model import WorkspaceRow


async def add(
    session: AsyncSession, *, user_id: uuid.UUID, name: str, description: str | None
) -> WorkspaceRow:
    row = WorkspaceRow(user_id=user_id, name=name, description=description)
    session.add(row)
    try:
        await session.flush()
    except IntegrityError as exc:
        raise WorkspaceAlreadyExists(
            "a workspace with this name already exists"
        ) from exc
    return row


async def get(
    session: AsyncSession, *, user_id: uuid.UUID, workspace_id: uuid.UUID
) -> WorkspaceRow | None:
    result = await session.execute(
        select(WorkspaceRow).where(
            WorkspaceRow.user_id == user_id, WorkspaceRow.id == workspace_id
        )
    )
    return result.scalar_one_or_none()


async def get_by_name(
    session: AsyncSession, *, user_id: uuid.UUID, workspace_name: str
) -> list[WorkspaceRow]:
    result: ScalarResult[WorkspaceRow] = await session.scalars(
        select(WorkspaceRow).where(
            WorkspaceRow.user_id == user_id,
            func.lower(WorkspaceRow.name).contains(workspace_name.lower()),
        )
    )
    return list(result.all())


async def get_all(
    session: AsyncSession, *, limit: int, offset: int, user_id: uuid.UUID
) -> list[WorkspaceRow]:
    result: ScalarResult[WorkspaceRow] = await session.scalars(
        select(WorkspaceRow)
        .where(WorkspaceRow.user_id == user_id)
        .order_by(WorkspaceRow.created_at, WorkspaceRow.name)
        .limit(limit)
        .offset(offset)
    )
    return list(result.all())


async def update(
    session: AsyncSession, *, row: WorkspaceRow, values: dict
) -> WorkspaceRow:
    for key, value in values.items():
        setattr(row, key, value)
    try:
        await session.flush()
    except IntegrityError as exc:
        raise WorkspaceAlreadyExists(
            "a workspace with this name already exists"
        ) from exc
    return row


async def delete(session: AsyncSession, *, row: WorkspaceRow) -> None:
    await session.delete(row)
    await session.flush()
