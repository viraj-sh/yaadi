import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from yaadi.core.clients import Database
from yaadi.core.list import database
from yaadi.core.list.errors import ListNotFound
from yaadi.core.list.model import ListRow
from yaadi.core.list.schema import List, ListCreate, ListUpdate
from yaadi.core.workspace.database import get as workspace_get
from yaadi.core.workspace.errors import WorkspaceNotFound


class ListService:
    def __init__(self, db: Database) -> None:
        self._db = db

    async def create(self,*, user_id: uuid.UUID, workspace_id: uuid.UUID, data: ListCreate) -> List:
        async with self._db.session() as session:
            if (
                await workspace_get(
                    session, user_id=user_id, workspace_id=workspace_id
                )
                is None
            ):
                raise WorkspaceNotFound(f"workspace {workspace_id} not found")
            row = await database.add(
                session,
                user_id=user_id,
                workspace_id=workspace_id,
                list_name=data.name,
            )
        return List.model_validate(row)

    async def get(
        self, *, user_id: uuid.UUID, workspace_id: uuid.UUID, list_id: uuid.UUID
    ) -> List:
        async with self._db.session() as session:
            row = await self._require(
                session, user_id=user_id, workspace_id=workspace_id, list_id=list_id
            )
        return List.model_validate(row)

    async def get_by_name(
        self, *, user_id: uuid.UUID, workspace_id: uuid.UUID, list_name: str
    ) -> list[List]:
        async with self._db.session() as session:
            rows = await database.get_by_name(
                session, user_id=user_id, workspace_id=workspace_id, list_name=list_name
            )
        return [List.model_validate(row) for row in rows]

    async def get_all(
        self,
        *,
        user_id: uuid.UUID,
        workspace_id: uuid.UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[List]:
        async with self._db.session() as session:
            rows = await database.get_all(
                session,
                user_id=user_id,
                workspace_id=workspace_id,
                limit=limit,
                offset=offset,
            )
        return [List.model_validate(row) for row in rows]

    async def update(
        self,
        *,
        user_id: uuid.UUID,
        workspace_id: uuid.UUID,
        list_id: uuid.UUID,
        data: ListUpdate,
    ) -> List:
        values = data.model_dump(exclude_none=True)
        async with self._db.session() as session:
            row = await self._require(
                session, user_id=user_id, workspace_id=workspace_id, list_id=list_id
            )
            if values:
                await database.update(session, row=row, values=values)
        return List.model_validate(row)

    async def delete(
        self, *, user_id: uuid.UUID, workspace_id: uuid.UUID, list_id: uuid.UUID
    ) -> None:
        async with self._db.session() as session:
            row = await self._require(
                session, user_id=user_id, workspace_id=workspace_id, list_id=list_id
            )
            await database.delete(session, row=row)

    @staticmethod
    async def _require(
        session: AsyncSession,
        user_id: uuid.UUID,
        workspace_id: uuid.UUID,
        list_id: uuid.UUID,
    ) -> ListRow:
        row = await database.get(
            session, user_id=user_id, workspace_id=workspace_id, list_id=list_id
        )
        if row is None:
            raise ListNotFound(f"list {list_id} not found")
        return row
