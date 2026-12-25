from yaadi.core.errors import AppError


class WorkspaceAlreadyExists(AppError):
    code = "workspace_already_exists"


class WorkspaceNotFound(AppError):
    code = "workspace_not_found"
