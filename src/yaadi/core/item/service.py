import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from yaadi.core.clients import Database
from yaadi.core.item import database
from yaadi.core.item.errors import ItemNotFound
from yaadi.core.item.model import ItemRow
from yaadi.core.item.schema import Item, ItemCreate, ItemUpdate
from yaadi.core.list.database import get as list_get
from yaadi.core.list.errors import ListNotFound


class ItemService:
    def __init__(self, db: Database) -> None:
        self._db = db

    async def create(self,*, user_id: uuid.UUID, workspace_id: uuid.UUID, list_id: uuid.UUID, data: ItemCreate) -> Item:
        async with self._db.session() as session:
            if (
                await list_get(
                    session,
                    user_id=user_id,
                    workspace_id=workspace_id,
                    list_id=list_id,
                )
                is None
            ):
                raise ListNotFound(f"list {list_id} not found")
            row = await database.add(
                session,
                user_id=user_id,
                workspace_id=workspace_id,
                list_id=list_id,
                item_name=data.name,
                description=data.description,
                checked=data.checked,
                priority=data.priority,
            )
        return Item.model_validate(row)

    async def get(
        self,
        *,
        user_id: uuid.UUID,
        workspace_id: uuid.UUID,
        list_id: uuid.UUID,
        item_id: uuid.UUID,
    ) -> Item:
        async with self._db.session() as session:
            row = await self._require(
                session,
                user_id=user_id,
                workspace_id=workspace_id,
                list_id=list_id,
                item_id=item_id,
            )
        return Item.model_validate(row)

    async def get_by_name(
        self,
        *,
        user_id: uuid.UUID,
        workspace_id: uuid.UUID,
        list_id: uuid.UUID,
        item_name: str,
    ) -> list[Item]:
        async with self._db.session() as session:
            rows = await database.get_by_name(
                session,
                user_id=user_id,
                workspace_id=workspace_id,
                list_id=list_id,
                item_name=item_name,
            )
        return [Item.model_validate(row) for row in rows]

    async def get_all(
        self,
        *,
        user_id: uuid.UUID,
        workspace_id: uuid.UUID,
        list_id: uuid.UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Item]:
        async with self._db.session() as session:
            rows = await database.get_all(
                session,
                user_id=user_id,
                workspace_id=workspace_id,
                list_id=list_id,
                limit=limit,
                offset=offset,
            )
        return [Item.model_validate(row) for row in rows]

    async def update(
        self,
        *,
        user_id: uuid.UUID,
        workspace_id: uuid.UUID,
        list_id: uuid.UUID,
        item_id: uuid.UUID,
        data: ItemUpdate,
    ) -> Item:
        values = data.model_dump(exclude_none=True)
        async with self._db.session() as session:
            row = await self._require(
                session,
                user_id=user_id,
                workspace_id=workspace_id,
                list_id=list_id,
                item_id=item_id,
            )
            if values:
                await database.update(session, row=row, values=values)
        return Item.model_validate(row)

    async def delete(
        self,
        *,
        user_id: uuid.UUID,
        workspace_id: uuid.UUID,
        list_id: uuid.UUID,
        item_id: uuid.UUID,
    ) -> None:
        async with self._db.session() as session:
            row = await self._require(
                session,
                user_id=user_id,
                workspace_id=workspace_id,
                list_id=list_id,
                item_id=item_id,
            )
            await database.delete(session, row=row)

    @staticmethod
    async def _require(
        session: AsyncSession,
        user_id: uuid.UUID,
        workspace_id: uuid.UUID,
        list_id: uuid.UUID,
        item_id: uuid.UUID,
    ) -> ItemRow:
        row = await database.get(
            session,
            user_id=user_id,
            workspace_id=workspace_id,
            list_id=list_id,
            item_id=item_id,
        )
        if row is None:
            raise ItemNotFound(f"item {item_id} not found")
        return row
