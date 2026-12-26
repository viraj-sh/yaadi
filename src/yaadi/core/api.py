from contextlib import AsyncExitStack

from yaadi.core import lifecycle
from yaadi.core.auth import AuthService
from yaadi.core.config import Settings
from yaadi.core.errors import AppNotStarted
from yaadi.core.item import ItemService
from yaadi.core.list import ListService
from yaadi.core.system import SystemService
from yaadi.core.user import UserService
from yaadi.core.workspace import WorkspaceService


class App:
    def __init__(self, config: Settings | None = None) -> None:
        self._config = config or Settings()
        self._stack = AsyncExitStack()
        self._started = False

        self._system: SystemService | None = None
        self._auth: AuthService | None = None
        self._user: UserService | None = None
        self._workspace: WorkspaceService | None = None
        self._list: ListService | None = None
        self._item: ItemService | None = None

    @property
    def system(self) -> SystemService:
        if not self._started or self._system is None:
            raise AppNotStarted("App not started")
        return self._system

    @property
    def auth(self) -> AuthService:
        if not self._started or self._auth is None:
            raise AppNotStarted("App not started")
        return self._auth

    @property
    def user(self) -> UserService:
        if not self._started or self._user is None:
            raise AppNotStarted("App not started")
        return self._user

    @property
    def workspace(self) -> WorkspaceService:
        if not self._started or self._workspace is None:
            raise AppNotStarted("App not started")
        return self._workspace

    @property
    def list(self) -> ListService:
        if not self._started or self._list is None:
            raise AppNotStarted("App not started")
        return self._list

    @property
    def item(self) -> ItemService:
        if not self._started or self._item is None:
            raise AppNotStarted("App not started")
        return self._item

    async def start(self) -> App:
        if self._started:
            return self
        try:
            res = await lifecycle.start(config=self._config, stack=self._stack)
        except BaseException:
            await self._stack.aclose()
            raise

        self._started = True

        self._system = SystemService(res.db)
        self._auth = AuthService(res.db, self._config)
        self._user = UserService(res.db)
        self._workspace = WorkspaceService(res.db)
        self._list = ListService(res.db)
        self._item = ItemService(res.db)
        return self

    async def close(self) -> None:
        if self._started:
            self._started = False
            await self._stack.aclose()

    async def __aenter__(self) -> App:
        return await self.start()

    async def __aexit__(self, *exc_info) -> None:
        await self.close()
