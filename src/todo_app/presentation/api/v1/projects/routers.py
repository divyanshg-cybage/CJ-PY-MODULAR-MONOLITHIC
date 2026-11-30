from fastapi import APIRouter, Depends, status

from todo_app.contexts.shared.application.request_context import RequestContext
from todo_app.presentation.api.dependencies import get_container, require_role
from todo_app.presentation.api.runtime import get_uow
from todo_app.presentation.api.v1.projects.serializers import (
    CreateProjectRequest,
    ProjectResponse,
)

ADMIN_ROLE = "admin"

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: CreateProjectRequest,
    ctx: RequestContext = Depends(require_role(ADMIN_ROLE)),
    container=Depends(get_container),
    uow=Depends(get_uow),
) -> ProjectResponse:
    """
    Create a project for the caller's tenant (company admins only).

    Args:
        payload: project name and description
        ctx: verified request context; non-admins are rejected with 403 before this runs
        container: DI container
        uow: unit of work; the insert commits only if the whole operation succeeds
    Returns:
        the created project (201, status ``active``)
    Story: TS-60
    """
    command = container.projects.create_project_command()
    async with uow.begin():
        result = await command.execute(ctx.tenant_id, payload.to_input(), created_by=ctx.user_id)
    return ProjectResponse.from_output(result)
