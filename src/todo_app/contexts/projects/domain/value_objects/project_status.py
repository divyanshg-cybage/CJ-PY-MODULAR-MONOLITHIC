from enum import StrEnum

from todo_app.contexts.shared.domain.exceptions import DomainValidationError


class ProjectStatus(StrEnum):
    """Lifecycle status of a project; new projects start ``active`` (TS-60 AC-01)."""

    ACTIVE = "active"

    @classmethod
    def parse(cls, raw: str) -> ProjectStatus:
        """
        Parse a persisted status value.

        Args:
            raw: the stored status string (case-insensitive)
        Returns:
            the matching ProjectStatus
        Raises:
            DomainValidationError: when the value is not a known status
        Story: TS-60
        """
        try:
            return cls(str(raw).lower())
        except ValueError as exc:
            raise DomainValidationError(f"Unknown project status: {raw!r}") from exc
