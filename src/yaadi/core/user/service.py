import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from yaadi.core.clients import Database
from yaadi.core.user import database
from yaadi.core.user.errors import UserNotFound
from yaadi.core.user.model import UserRow
from yaadi.core.user.schema import User, UserUpdate


class UserService:
    def __init__(self, db: Database) -> None:
        self._db = db

    async def get(self, user_id: uuid.UUID) -> User:
        async with self._db.session() as session:
            row = await self._require(session, user_id=user_id)
        return User.model_validate(row)

    async def update(self, user_id: uuid.UUID, data: UserUpdate) -> User:
        values = data.model_dump(exclude_none=True)
        async with self._db.session() as session:
            row = await self._require(session, user_id=user_id)
            if values:
                await database.update(session, row=row, values=values)
        return User.model_validate(row)

    @staticmethod
    async def _require(session: AsyncSession, user_id: uuid.UUID) -> UserRow:
        row = await database.get(session, user_id=user_id)
        if row is None:
            raise UserNotFound(f"user {user_id} not found")
        return row
