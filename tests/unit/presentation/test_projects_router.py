"""Projects router handler + serializers, invoked directly with fakes (no app, no DB).

Covers TS-60: Backend Development - Create a project.

Acceptance criteria tested:
- AC-01: the handler runs the command inside a UoW scope and serializes the 201 body
- AC-03: an empty name fails request validation (FastAPI turns this into 422)
"""

from uuid import uuid4

import pytest
from pydantic import ValidationError

from tests.support.api_fakes import FakeCommand, FakeUow, make_container
from todo_app.contexts.projects.application.dto.project_dto import ProjectOutput
from todo_app.contexts.projects.domain.entities.project import Project
from todo_app.contexts.shared.application.request_context import RequestContext
from todo_app.presentation.api.v1.projects import routers as project_routers
from todo_app.presentation.api.v1.projects.serializers import (
    CreateProjectRequest,
    ProjectResponse,
)


def _admin_ctx() -> RequestContext:
    return RequestContext(tenant_id=uuid4(), user_id=uuid4(), roles=frozenset({"admin"}))


def _output(tenant_id, **over) -> ProjectOutput:
    base = {
        "id": uuid4(),
        "tenant_id": tenant_id,
        "name": "Marketing",
        "description": "Marketing dept work",
        "status": "active",
    }
    base.update(over)
    return ProjectOutput(**base)


async def test_create_project_when_admin_executes_command_in_uow_and_serializes():
    ctx = _admin_ctx()
    uow = FakeUow()
    cmd = FakeCommand(result=_output(ctx.tenant_id))
    container = make_container(projects={"create_project_command": cmd})
    payload = CreateProjectRequest(name="Marketing", description="Marketing dept work")

    resp = await project_routers.create_project(payload, ctx=ctx, container=container, uow=uow)

    assert resp.name == "Marketing"
    assert resp.status == "active"
    args, kwargs = cmd.calls[0]
    assert args[0] == ctx.tenant_id
    assert args[1].name == "Marketing"
    assert kwargs["created_by"] == ctx.user_id
    assert uow.begin_calls  # the insert ran inside a transaction scope


def test_create_project_request_to_input():
    inp = CreateProjectRequest(name="Ops", description="d").to_input()
    assert (inp.name, inp.description) == ("Ops", "d")


def test_create_project_request_when_description_omitted_defaults_to_empty():
    assert CreateProjectRequest(name="Ops").to_input().description == ""


def test_create_project_request_when_name_at_max_length_with_padding_is_trimmed_and_accepted():
    name = "x" * Project.MAX_NAME_LENGTH
    assert CreateProjectRequest(name=f"  {name}  ").name == name


@pytest.mark.parametrize("name", ["", "   ", "x" * (Project.MAX_NAME_LENGTH + 1)])
def test_create_project_request_when_name_empty_or_too_long_raises_validation_error(name):
    with pytest.raises(ValidationError):
        CreateProjectRequest(name=name)


def test_create_project_request_when_name_missing_raises_validation_error():
    with pytest.raises(ValidationError):
        CreateProjectRequest.model_validate({"description": "no name"})


def test_project_response_from_output():
    out = _output(uuid4())
    resp = ProjectResponse.from_output(out)
    assert resp.model_dump() == {
        "id": out.id,
        "tenant_id": out.tenant_id,
        "name": out.name,
        "description": out.description,
        "status": out.status,
    }
