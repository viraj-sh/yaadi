import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from yaadi.core.clients import Database
from yaadi.core.user import database
from yaadi.core.user.errors import InvalidPassword, UserNotFound
from yaadi.core.user.model import UserRow
from yaadi.core.user.schema import User, UserCreate, UserPasswordUpdate, UserUpdate


class UserService:
    def __init__(self, db: Database) -> None:
        self._db = db

    async def create(self, data: UserCreate) -> User:
        async with self._db.session() as session:
            row = await database.add(
                session,
                email=data.email,
                password_hash=data.password,
                username=data.username,
            )
        return User.model_validate(row)

    async def get(self, user_id: uuid.UUID) -> User:
        async with self._db.session() as session:
            row = await self._require(session, user_id=user_id)
        return User.model_validate(row)

    async def get_by_email(self, email: str) -> User:
        async with self._db.session() as session:
            row = await database.get_by_email(session, email=email)
        if row is None:
            raise UserNotFound(f"user with email {email} not found")
        return User.model_validate(row)

    async def list_all(self, limit: int = 50, offset: int = 0) -> list[User]:
        async with self._db.session() as session:
            rows = await database.list_all(session, limit=limit, offset=offset)
        return [User.model_validate(row) for row in rows]

    async def update(self, user_id: uuid.UUID, data: UserUpdate) -> User:
        values = data.model_dump(exclude_none=True)
        async with self._db.session() as session:
            row = await self._require(session, user_id=user_id)
            if values:
                await database.update(session, row=row, values=values)
        return User.model_validate(row)

    async def change_password(
        self, user_id: uuid.UUID, data: UserPasswordUpdate
    ) -> User:
        async with self._db.session() as session:
            row = await self._require(session, user_id=user_id)
            if row.password_hash != data.old_password:
                raise InvalidPassword("current password is incorrect")
            updated_row = await database.update_password(
                session, row=row, password_hash=data.new_password
            )
        return User.model_validate(updated_row)

    async def delete(self, user_id: uuid.UUID) -> None:
        async with self._db.session() as session:
            row = await self._require(session, user_id=user_id)
            await database.delete(session, row=row)

    @staticmethod
    async def _require(session: AsyncSession, user_id: uuid.UUID) -> UserRow:
        row = await database.get(session, user_id=user_id)
        if row is None:
            raise UserNotFound(f"user {user_id} not found")
        return row
