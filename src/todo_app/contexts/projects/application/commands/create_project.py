from typing import TYPE_CHECKING

from todo_app.contexts.projects.application.dto.project_dto import (
    CreateProjectInput,
    ProjectOutput,
)
from todo_app.contexts.projects.domain.entities.project import Project
from todo_app.contexts.shared.domain.value_objects.tenant_id import TenantId
from todo_app.core.logging import get_logger

if TYPE_CHECKING:
    from logging import Logger
    from uuid import UUID

    from todo_app.contexts.projects.domain.repositories.project_repository import (
        ProjectRepository,
    )
    from todo_app.contexts.shared.domain.events.publisher import EventPublisher


class CreateProjectCommand:
    """Creates an active project for a tenant; the caller enforces admin-only authorization."""

    def __init__(
        self,
        repository: ProjectRepository,
        publisher: EventPublisher,
        logger: Logger | None = None,
    ) -> None:
        self._repository = repository
        self._publisher = publisher
        self._logger = logger or get_logger(__name__)

    async def execute(
        self, tenant_id: UUID, data: CreateProjectInput, *, created_by: UUID | None = None
    ) -> ProjectOutput:
        """
        Create and persist a project, then publish its domain events.

        Args:
            tenant_id: tenant that owns the project
            data: validated name and description
            created_by: id of the requesting admin (audit column)
        Returns:
            the created project, status ``active``
        Raises:
            DomainValidationError: when the name is empty / too long (nothing is persisted)
        Story: TS-60
        """
        project = Project.create(
            tenant_id=TenantId(tenant_id),
            name=data.name,
            description=data.description,
            created_by=created_by,
        )
        await self._repository.add(project)
        await self._publisher.publish_all(project.pull_events())
        self._logger.info(
            "project.created",
            extra={"tenant_id": str(tenant_id), "project_id": str(project.id.value)},
        )
        return ProjectOutput.from_entity(project)
