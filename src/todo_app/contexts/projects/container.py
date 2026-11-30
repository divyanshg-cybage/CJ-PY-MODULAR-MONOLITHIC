"""Wires the projects context; cross-layer imports are confined here."""

from dependency_injector import containers, providers

from todo_app.contexts.projects.application.commands.create_project import CreateProjectCommand
from todo_app.contexts.projects.infrastructure.db.repositories.sqlalchemy_project_repository import (  # noqa: E501
    SqlAlchemyProjectRepository,
)


class ProjectsContainer(containers.DeclarativeContainer):
    config = providers.Configuration()
    shared = providers.DependenciesContainer()

    project_repository = providers.Factory(SqlAlchemyProjectRepository)

    create_project_command = providers.Factory(
        CreateProjectCommand,
        repository=project_repository,
        publisher=shared.event_publisher,
    )
