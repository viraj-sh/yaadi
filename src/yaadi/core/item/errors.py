from yaadi.core.errors import AppError


class ItemNotFound(AppError):
    code = "item_not_found"
