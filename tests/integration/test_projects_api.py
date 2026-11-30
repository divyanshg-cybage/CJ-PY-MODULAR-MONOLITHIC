"""POST /api/v1/projects end-to-end over HTTP (ASGI) against a throwaway SQLite database.

Covers TS-60: Backend Development - Create a project.

Acceptance criteria tested:
- AC-01: admin submits name + description -> 201, status active, project persisted
- AC-02: non-admin request -> 403, no project created
- AC-03: empty name -> 422, no project created
- Error path: DB failure during insert -> 5xx, no partial record
"""

from uuid import UUID

import httpx
import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import OperationalError

from todo_app.contexts.projects.infrastructure.db.models.project_model import ProjectModel
from todo_app.contexts.projects.infrastructure.db.repositories.sqlalchemy_project_repository import (  # noqa: E501
    SqlAlchemyProjectRepository,
)
from todo_app.core.config import Settings
from todo_app.presentation.api.app import create_app

pytestmark = pytest.mark.asyncio

URL = "/api/v1/projects"


def _headers(tenant_id, roles: str) -> dict[str, str]:
    return {"X-Dev-Tenant": str(tenant_id), "X-Dev-Roles": roles}


@pytest.fixture
def client_factory(container):
    def _make() -> httpx.AsyncClient:
        settings = Settings(debug=True, rate_limit_enabled=False)
        app = create_app(settings=settings, container=container)
        # raise_app_exceptions=False: unhandled errors come back as the real 500 response.
        transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
        return httpx.AsyncClient(transport=transport, base_url="http://test")

    return _make


async def _project_rows(container) -> int:
    stmt = select(func.count()).select_from(ProjectModel)
    async with container.shared.database().session() as session:
        return int((await session.execute(stmt)).scalar_one())


async def test_post_when_admin_returns201_with_active_project(client_factory, container, tenant_id):
    async with client_factory() as client:
        resp = await client.post(
            URL,
            json={"name": "Marketing", "description": "Marketing dept work"},
            headers=_headers(tenant_id, "admin"),
        )

    assert resp.status_code == 201
    body = resp.json()
    assert UUID(body["id"])
    assert body["name"] == "Marketing"
    assert body["description"] == "Marketing dept work"
    assert body["status"] == "active"
    assert body["tenant_id"] == str(tenant_id)
    assert await _project_rows(container) == 1


@pytest.mark.parametrize("roles", ["member", ""])
async def test_post_when_not_admin_returns403_and_creates_nothing(
    client_factory, container, tenant_id, roles
):
    async with client_factory() as client:
        resp = await client.post(URL, json={"name": "Ops"}, headers=_headers(tenant_id, roles))

    assert resp.status_code == 403
    assert await _project_rows(container) == 0


@pytest.mark.parametrize("payload", [{"name": ""}, {"name": "   "}, {"description": "no name"}])
async def test_post_when_name_empty_or_missing_returns422_and_creates_nothing(
    client_factory, container, tenant_id, payload
):
    async with client_factory() as client:
        resp = await client.post(URL, json=payload, headers=_headers(tenant_id, "admin"))

    assert resp.status_code == 422
    assert await _project_rows(container) == 0


async def test_post_when_unauthenticated_returns401(client_factory, container):
    async with client_factory() as client:
        resp = await client.post(URL, json={"name": "Ops"})

    assert resp.status_code == 401
    assert await _project_rows(container) == 0


async def test_post_when_db_fails_during_insert_returns5xx_without_partial_record(
    client_factory, container, tenant_id, monkeypatch
):
    original_add = SqlAlchemyProjectRepository.add

    async def failing_add(self, project):
        await original_add(self, project)  # the row reaches the open transaction ...
        raise OperationalError("INSERT INTO projects", {}, Exception("connection lost"))

    monkeypatch.setattr(SqlAlchemyProjectRepository, "add", failing_add)

    async with client_factory() as client:
        resp = await client.post(URL, json={"name": "Ops"}, headers=_headers(tenant_id, "admin"))

    assert resp.status_code >= 500
    assert await _project_rows(container) == 0  # ... and is rolled back, not committed
