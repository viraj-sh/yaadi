from contextlib import AsyncExitStack

from yaadi.core import lifecycle
from yaadi.core.config import Settings
from yaadi.core.errors import AppNotStarted
from yaadi.core.system import SystemService


class App:
    def __init__(self, config: Settings| None = None) -> None:
        self._config = config or Settings()
        self._stack = AsyncExitStack()
        self._started = False
        self._system: SystemService | None = None

    @property
    def system(self) -> SystemService:
        if not self._started or self._system is None:
            raise AppNotStarted("App not started")
        return self._system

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
        return self

    async def close(self) -> None:
        if self._started:
            self._started = False
            await self._stack.aclose()

    async def __aenter__(self) -> App:
        return await self.start()

    async def __aexit__(self, *exc_info) -> None:
        await self.close()

