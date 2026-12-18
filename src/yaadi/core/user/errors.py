from yaadi.core.errors import AppError


class UserAlreadyExists(AppError):
    code = "user_already_exists"
