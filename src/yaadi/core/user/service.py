from yaadi.core.clients import Database
from yaadi.core.user import database
from yaadi.core.user.schema import User, UserCreate


class UserService:
    def __init__(self, db: Database) -> None:
        self._db = db

    async def create(self, data: UserCreate) -> User:
        async with self._db.session() as session:
            row = await database.add(session, email=data.email, password_hash=data.password, username=data.username)
        return User.model_validate(row)
