from typing import Any


class AppError(Exception):
    code = "app_error"

    def __init__(
        self, message: str | None = None, *, details: dict[str, Any] | None = None
    ) -> None:
        self.message = message or self.code
        self.details = details or {}

        super().__init__(self.message)

    def to_dict(self) -> dict[str, str]:
        return {"code": self.code, "message": self.message}



class AppNotStarted(AppError):
    code = "app_not_started"

class DatabaseError(AppError):
    code = "database_error"
