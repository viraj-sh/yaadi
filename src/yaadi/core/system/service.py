from yaadi.core.clients import Database
from yaadi.core.errors import DatabaseError
from yaadi.core.system import database
from yaadi.core.system.schema import Health


class SystemService:
    def __init__(self, db: Database, started: bool = False):
        self._started = started
        self._db = db

    async def health(self) -> Health:
        if not self._db.is_started:
            return Health(database=False)
        try:
            async with self._db.session() as session:
                await database.ping(session)
        except (DatabaseError, OSError):
            return Health(database=False)
        return Health(database=True)
