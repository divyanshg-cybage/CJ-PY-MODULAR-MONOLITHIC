"""Unit tests for the Project aggregate.

Covers TS-60: Backend Development - Create a project.

Acceptance criteria tested:
- AC-01: a created project is ``active`` and records a ProjectCreated event
- AC-03: an empty / whitespace-only name is rejected
"""

from uuid import uuid4

import pytest

from todo_app.contexts.projects.domain.entities.project import Project
from todo_app.contexts.projects.domain.exceptions import (
    EmptyProjectNameError,
    ProjectNameTooLongError,
)
from todo_app.contexts.projects.domain.value_objects.project_status import ProjectStatus
from todo_app.contexts.shared.domain.exceptions import DomainValidationError
from todo_app.contexts.shared.domain.value_objects.tenant_id import TenantId


def _tenant() -> TenantId:
    return TenantId(uuid4())


def test_create_when_valid_name_and_description_returns_active_project_with_event():
    tenant = _tenant()
    creator = uuid4()

    project = Project.create(
        tenant_id=tenant, name="Marketing", description="Marketing dept work", created_by=creator
    )

    assert project.status is ProjectStatus.ACTIVE
    assert project.name == "Marketing"
    assert project.description == "Marketing dept work"
    assert project.created_by == creator
    events = project.pull_events()
    assert [e.name for e in events] == ["ProjectCreated"]
    assert events[0].project_id == project.id.value
    assert events[0].project_name == "Marketing"
    assert events[0].tenant_id == tenant.value


def test_create_when_name_has_surrounding_whitespace_trims_name():
    project = Project.create(tenant_id=_tenant(), name="  Ops  ")
    assert project.name == "Ops"


def test_create_when_description_omitted_defaults_to_empty():
    project = Project.create(tenant_id=_tenant(), name="Ops")
    assert project.description == ""
    assert project.created_by is None


@pytest.mark.parametrize("name", ["", "   ", "\t\n"])
def test_create_when_name_empty_or_blank_raises_empty_project_name_error(name):
    with pytest.raises(EmptyProjectNameError):
        Project.create(tenant_id=_tenant(), name=name)


def test_create_when_name_at_max_length_is_accepted():
    name = "x" * Project.MAX_NAME_LENGTH
    assert Project.create(tenant_id=_tenant(), name=name).name == name


def test_create_when_name_exceeds_max_length_raises_project_name_too_long_error():
    with pytest.raises(ProjectNameTooLongError):
        Project.create(tenant_id=_tenant(), name="x" * (Project.MAX_NAME_LENGTH + 1))


def test_project_status_parse_when_known_value_returns_status():
    assert ProjectStatus.parse("ACTIVE") is ProjectStatus.ACTIVE


def test_project_status_parse_when_unknown_value_raises_domain_validation_error():
    with pytest.raises(DomainValidationError):
        ProjectStatus.parse("deleted")
