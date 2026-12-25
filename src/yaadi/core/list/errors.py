from yaadi.core.errors import AppError


class ListAlreadyExists(AppError):
    code = "list_already_exists"


class ListNotFound(AppError):
    code = "list_not_found"
