from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, StringConstraints

from todo_app.contexts.projects.application.dto.project_dto import (
    CreateProjectInput,
    ProjectOutput,
)
from todo_app.contexts.projects.domain.entities.project import Project


class CreateProjectRequest(BaseModel):
    # TS-60 AC-03: an empty / blank name fails request validation with 422 before the use case
    # runs. Strip first so the length limit matches the domain, which also trims.
    name: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=Project.MAX_NAME_LENGTH),
    ]
    description: str = ""

    def to_input(self) -> CreateProjectInput:
        return CreateProjectInput(name=self.name, description=self.description)


class ProjectResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    name: str
    description: str
    status: str

    @classmethod
    def from_output(cls, dto: ProjectOutput) -> ProjectResponse:
        return cls(
            id=dto.id,
            tenant_id=dto.tenant_id,
            name=dto.name,
            description=dto.description,
            status=dto.status,
        )
