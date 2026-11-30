from typing import TYPE_CHECKING

from todo_app.contexts.projects.domain.repositories.project_repository import ProjectRepository
from todo_app.contexts.projects.infrastructure.db.models.project_model import ProjectModel
from todo_app.contexts.projects.infrastructure.mappers.project_mapper import ProjectMapper
from todo_app.contexts.shared.infrastructure.db.scoped_session import current_session

if TYPE_CHECKING:
    from todo_app.contexts.projects.domain.entities.project import Project
    from todo_app.contexts.projects.domain.value_objects.project_id import ProjectId


class SqlAlchemyProjectRepository(ProjectRepository):
    async def add(self, project: Project) -> None:
        session = current_session()
        session.add(ProjectMapper.to_model(project))
        # Flush inside the UoW transaction: a DB failure surfaces here and the UoW rolls back,
        # so no partial project row is ever committed (TS-60 error path).
        await session.flush()

    async def get(self, project_id: ProjectId) -> Project | None:
        session = current_session()
        model = await session.get(ProjectModel, project_id.value)
        if model is None or model.is_deleted:
            return None
        return ProjectMapper.to_entity(model)
