from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from todo_app.contexts.projects.domain.entities.project import Project
    from todo_app.contexts.projects.domain.value_objects.project_id import ProjectId


class ProjectRepository(ABC):
    @abstractmethod
    async def add(self, project: Project) -> None: ...

    @abstractmethod
    async def get(self, project_id: ProjectId) -> Project | None: ...
