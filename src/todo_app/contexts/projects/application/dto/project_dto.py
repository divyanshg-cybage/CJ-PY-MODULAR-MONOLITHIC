from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from uuid import UUID

    from todo_app.contexts.projects.domain.entities.project import Project


@dataclass(frozen=True, slots=True)
class CreateProjectInput:
    name: str
    description: str = ""


@dataclass(frozen=True, slots=True)
class ProjectOutput:
    id: UUID
    tenant_id: UUID
    name: str
    description: str
    status: str

    @classmethod
    def from_entity(cls, project: Project) -> ProjectOutput:
        return cls(
            id=project.id.value,
            tenant_id=project.tenant_id.value,
            name=project.name,
            description=project.description,
            status=project.status.value,
        )
