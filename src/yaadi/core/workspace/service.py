import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from yaadi.core.clients import Database
from yaadi.core.user.errors import UserNotFound
from yaadi.core.user.model import UserRow
from yaadi.core.workspace import database
from yaadi.core.workspace.errors import WorkspaceNotFound
from yaadi.core.workspace.model import WorkspaceRow
from yaadi.core.workspace.schema import Workspace, WorkspaceCreate, WorkspaceUpdate


class WorkspaceService:
    def __init__(self, db: Database) -> None:
        self._db = db

    async def create(self, data: WorkspaceCreate) -> Workspace:
        async with self._db.session() as session:
            if await session.get(UserRow, data.user_id) is None:
                raise UserNotFound(f"user {data.user_id} not found")
            row = await database.add(
                session,
                user_id=data.user_id,
                name=data.name,
                description=data.description,
            )
        return Workspace.model_validate(row)

    async def get(self, user_id: uuid.UUID, workspace_id: uuid.UUID) -> Workspace:
        async with self._db.session() as session:
            row = await self._require(
                session, user_id=user_id, workspace_id=workspace_id
            )
        return Workspace.model_validate(row)

    async def get_by_name(
        self, user_id: uuid.UUID, workspace_name: str
    ) -> list[Workspace]:
        async with self._db.session() as session:
            rows = await database.get_by_name(
                session, user_id=user_id, workspace_name=workspace_name
            )
        return [Workspace.model_validate(row) for row in rows]

    async def get_all(
        self, user_id: uuid.UUID, limit: int = 50, offset: int = 0
    ) -> list[Workspace]:
        async with self._db.session() as session:
            rows = await database.get_all(
                session, limit=limit, offset=offset, user_id=user_id
            )
        return [Workspace.model_validate(row) for row in rows]

    async def update(
        self, *, user_id: uuid.UUID, workspace_id: uuid.UUID, data: WorkspaceUpdate
    ) -> Workspace:
        values = data.model_dump(exclude_none=True)
        async with self._db.session() as session:
            row = await self._require(
                session, user_id=user_id, workspace_id=workspace_id
            )
            if values:
                await database.update(session, row=row, values=values)
        return Workspace.model_validate(row)

    async def delete(self, *, user_id: uuid.UUID, workspace_id: uuid.UUID) -> None:
        async with self._db.session() as session:
            row = await self._require(
                session, user_id=user_id, workspace_id=workspace_id
            )
            await database.delete(session, row=row)

    @staticmethod
    async def _require(
        session: AsyncSession, user_id: uuid.UUID, workspace_id: uuid.UUID
    ) -> WorkspaceRow:
        row = await database.get(session, user_id=user_id, workspace_id=workspace_id)
        if row is None:
            raise WorkspaceNotFound(f"workspace {workspace_id} not found")
        return row
