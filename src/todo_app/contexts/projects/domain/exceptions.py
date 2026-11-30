"""Projects-context domain exceptions."""

from todo_app.contexts.shared.domain.exceptions import DomainValidationError


class EmptyProjectNameError(DomainValidationError):
    """A project name is empty or whitespace only (mapped to HTTP 422)."""

    def __init__(self) -> None:
        super().__init__("Project name must not be empty")


class ProjectNameTooLongError(DomainValidationError):
    """A project name exceeds the persisted column width (mapped to HTTP 422)."""

    def __init__(self, max_length: int) -> None:
        super().__init__(f"Project name must be at most {max_length} characters")
