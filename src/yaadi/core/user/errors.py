from yaadi.core.errors import AppError


class UserAlreadyExists(AppError):
    code = "user_already_exists"


class UserNotFound(AppError):
    code = "user_not_found"
