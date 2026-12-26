from yaadi.core.errors import AppError


class InvalidCredentials(AppError):
    code = "invalid_credentials"


class InvalidSession(AppError):
    code = "invalid_session"


class SignupDisabled(AppError):
    code = "signup_disabled"


class InvalidCredentials(AppError):
    code = "invalid_credentials"
