"""Unit tests for CreateProjectCommand.

Covers TS-60: Backend Development - Create a project.

Acceptance criteria tested:
- AC-01: valid name + description -> project created, status active, event published
- AC-03: empty name -> validation error, nothing persisted or published
- Error path: repository failure propagates and nothing is published
"""

from uuid import uuid4

import pytest

from tests.support.fakes import FakeEventPublisher, FakeProjectRepository
from todo_app.contexts.projects.application.commands.create_project import CreateProjectCommand
from todo_app.contexts.projects.application.dto.project_dto import CreateProjectInput
from todo_app.contexts.projects.domain.value_objects.project_id import ProjectId
from todo_app.contexts.shared.domain.exceptions import DomainValidationError

pytestmark = pytest.mark.asyncio


@pytest.fixture
def repo():
    return FakeProjectRepository()


@pytest.fixture
def publisher():
    return FakeEventPublisher()


@pytest.fixture
def create(repo, publisher):
    return CreateProjectCommand(repo, publisher)


async def test_execute_when_valid_input_persists_active_project_and_publishes(
    create, repo, publisher, tenant_id
):
    admin_id = uuid4()

    out = await create.execute(
        tenant_id, CreateProjectInput("Marketing", "Marketing dept work"), created_by=admin_id
    )

    assert out.name == "Marketing"
    assert out.description == "Marketing dept work"
    assert out.status == "active"
    assert out.tenant_id == tenant_id
    stored = await repo.get(ProjectId(out.id))
    assert stored is not None and stored.created_by == admin_id
    assert [e.name for e in publisher.published] == ["ProjectCreated"]


async def test_execute_when_name_empty_raises_and_persists_nothing(
    create, repo, publisher, tenant_id
):
    with pytest.raises(DomainValidationError):
        await create.execute(tenant_id, CreateProjectInput("   "))
    assert repo.size == 0
    assert publisher.published == []


async def test_execute_when_repository_fails_propagates_and_publishes_nothing(publisher, tenant_id):
    repo = FakeProjectRepository(fail_on_add=RuntimeError("db down"))
    command = CreateProjectCommand(repo, publisher)

    with pytest.raises(RuntimeError, match="db down"):
        await command.execute(tenant_id, CreateProjectInput("Ops"))
    assert repo.size == 0
    assert publisher.published == []
