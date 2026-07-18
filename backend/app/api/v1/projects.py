from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, status
from app.api.deps import get_current_user, get_project_service
from app.domain.user import User
from app.schemas.project import ProjectCreate, ProjectResponse
from app.services.project_service import ProjectService

router = APIRouter()


@router.get("/workspaces/{workspace_id}/projects", response_model=List[ProjectResponse])
async def list_projects(
    workspace_id: UUID,
    current_user: User = Depends(get_current_user),
    project_service: ProjectService = Depends(get_project_service)
) -> List[ProjectResponse]:
    return await project_service.list_projects_for_workspace(workspace_id)


@router.post(
    "/workspaces/{workspace_id}/projects",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_project(
    workspace_id: UUID,
    project_in: ProjectCreate,
    current_user: User = Depends(get_current_user),
    project_service: ProjectService = Depends(get_project_service)
) -> ProjectResponse:
    return await project_service.create_project(
        workspace_id=workspace_id,
        name=project_in.name,
        description=project_in.description
    )


@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    project_service: ProjectService = Depends(get_project_service)
) -> ProjectResponse:
    return await project_service.get_project(project_id)
