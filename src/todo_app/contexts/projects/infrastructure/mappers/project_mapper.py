from todo_app.contexts.projects.domain.entities.project import Project
from todo_app.contexts.projects.domain.value_objects.project_id import ProjectId
from todo_app.contexts.projects.domain.value_objects.project_status import ProjectStatus
from todo_app.contexts.projects.infrastructure.db.models.project_model import ProjectModel
from todo_app.contexts.shared.domain.value_objects.tenant_id import TenantId


class ProjectMapper:
    @staticmethod
    def to_entity(model: ProjectModel) -> Project:
        return Project(
            id=ProjectId(model.id),
            tenant_id=TenantId(model.tenant_id),
            name=model.name,
            description=model.description,
            status=ProjectStatus.parse(model.status),
            created_by=model.created_by,
        )

    @staticmethod
    def to_model(entity: Project) -> ProjectModel:
        return ProjectModel(
            id=entity.id.value,
            tenant_id=entity.tenant_id.value,
            name=entity.name,
            description=entity.description,
            status=entity.status.value,
            created_by=entity.created_by,
            updated_by=entity.created_by,
        )
