from contextlib import AsyncExitStack
from dataclasses import dataclass

from yaadi.core.clients import Database
from yaadi.core.config import Settings
from yaadi.core.user import model  # noqa: F401


@dataclass
class Resources:
    db: Database


async def start(config: Settings, stack: AsyncExitStack) -> Resources:
    db = Database(config)
    await db.start()
    stack.push_async_callback(db.close)
    if config.database_auto_create:
        await db.create_all()
    return Resources(db=db)
