"""Project aggregate root; the creator is an opaque id, not a `User`, to preserve isolation."""

from dataclasses import dataclass
from typing import TYPE_CHECKING, ClassVar

from todo_app.contexts.projects.domain.events import ProjectCreated
from todo_app.contexts.projects.domain.exceptions import (
    EmptyProjectNameError,
    ProjectNameTooLongError,
)
from todo_app.contexts.projects.domain.value_objects.project_id import ProjectId
from todo_app.contexts.projects.domain.value_objects.project_status import ProjectStatus
from todo_app.contexts.shared.domain.entities.aggregate import AggregateRoot

if TYPE_CHECKING:
    from uuid import UUID

    from todo_app.contexts.shared.domain.value_objects.tenant_id import TenantId


@dataclass(eq=False)
class Project(AggregateRoot):
    MAX_NAME_LENGTH: ClassVar[int] = 200

    id: ProjectId
    tenant_id: TenantId
    name: str
    description: str = ""
    status: ProjectStatus = ProjectStatus.ACTIVE
    created_by: UUID | None = None

    def __post_init__(self) -> None:
        super().__init__()
        self.name = self._validated_name(self.name)

    @classmethod
    def _validated_name(cls, raw: str) -> str:
        # TS-60 AC-03: an empty / whitespace-only name is rejected before anything is persisted.
        name = raw.strip()
        if not name:
            raise EmptyProjectNameError()
        if len(name) > cls.MAX_NAME_LENGTH:
            raise ProjectNameTooLongError(cls.MAX_NAME_LENGTH)
        return name

    @classmethod
    def create(
        cls,
        *,
        tenant_id: TenantId,
        name: str,
        description: str = "",
        created_by: UUID | None = None,
        project_id: ProjectId | None = None,
    ) -> Project:
        """
        Create a new active project and record a ProjectCreated event.

        Args:
            tenant_id: tenant that owns the project
            name: project name (trimmed; must be non-empty)
            description: free-text description
            created_by: id of the admin creating the project, if known
            project_id: explicit identity (generated when omitted)
        Returns:
            the new Project in ``active`` status
        Raises:
            EmptyProjectNameError: when the name is empty or whitespace only
            ProjectNameTooLongError: when the name exceeds MAX_NAME_LENGTH
        Story: TS-60
        """
        project = cls(
            id=project_id or ProjectId.generate(),
            tenant_id=tenant_id,
            name=name,
            description=description,
            created_by=created_by,
        )
        project.record_event(
            ProjectCreated(
                tenant_id=tenant_id.value,
                project_id=project.id.value,
                project_name=project.name,
                created_by=created_by,
            )
        )
        return project
