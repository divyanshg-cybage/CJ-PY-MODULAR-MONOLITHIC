"""SqlAlchemyProjectRepository against a throwaway SQLite database (TS-60)."""

from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError, OperationalError

from todo_app.contexts.projects.domain.entities.project import Project
from todo_app.contexts.projects.domain.value_objects.project_id import ProjectId
from todo_app.contexts.projects.domain.value_objects.project_status import ProjectStatus
from todo_app.contexts.projects.infrastructure.db.models.project_model import ProjectModel
from todo_app.contexts.shared.domain.value_objects.tenant_id import TenantId

pytestmark = pytest.mark.asyncio


async def test_add_and_get_roundtrip(container, tenant_id):
    repo = container.projects.project_repository()
    uow = container.shared.unit_of_work()
    project = Project.create(tenant_id=TenantId(tenant_id), name="Marketing", description="d")

    async with uow.begin(tenant_id):
        await repo.add(project)

    async with uow.begin(tenant_id):
        loaded = await repo.get(project.id)
    assert loaded is not None
    assert loaded.name == "Marketing"
    assert loaded.description == "d"
    assert loaded.status is ProjectStatus.ACTIVE


async def test_get_unknown_returns_none(container, tenant_id):
    repo = container.projects.project_repository()
    async with container.shared.unit_of_work().begin(tenant_id):
        assert await repo.get(ProjectId.generate()) is None


@pytest.mark.parametrize(
    ("column", "value"), [("name", "   "), ("status", "archived")], ids=["blank-name", "bad-status"]
)
async def test_db_check_constraints_reject_invalid_rows(container, tenant_id, column, value):
    fields = {"id": uuid4(), "tenant_id": tenant_id, "name": "Ok", "status": "active"}
    fields[column] = value
    with pytest.raises(IntegrityError):
        async with container.shared.database().session() as session:
            session.add(ProjectModel(**fields))


async def test_failure_after_insert_rolls_back_without_partial_record(container, tenant_id):
    repo = container.projects.project_repository()
    uow = container.shared.unit_of_work()
    project = Project.create(tenant_id=TenantId(tenant_id), name="Doomed")

    with pytest.raises(OperationalError):
        async with uow.begin(tenant_id):
            await repo.add(project)  # row flushed inside the transaction ...
            raise OperationalError("INSERT", {}, Exception("connection lost"))  # ... then DB fails

    async with uow.begin(tenant_id):
        assert await repo.get(project.id) is None
