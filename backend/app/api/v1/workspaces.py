from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, status
from app.api.deps import get_current_user, get_workspace_service
from app.domain.user import User
from app.schemas.workspace import WorkspaceCreate, WorkspaceResponse
from app.services.workspace_service import WorkspaceService

router = APIRouter()


@router.get("/", response_model=List[WorkspaceResponse])
async def list_workspaces(
    current_user: User = Depends(get_current_user),
    workspace_service: WorkspaceService = Depends(get_workspace_service)
) -> List[WorkspaceResponse]:
    return await workspace_service.list_workspaces_for_user(current_user.id)


@router.post(
    "/", response_model=WorkspaceResponse, status_code=status.HTTP_201_CREATED
)
async def create_workspace(
    workspace_in: WorkspaceCreate,
    current_user: User = Depends(get_current_user),
    workspace_service: WorkspaceService = Depends(get_workspace_service)
) -> WorkspaceResponse:
    return await workspace_service.create_workspace(
        name=workspace_in.name, owner_id=current_user.id
    )


@router.get("/{workspace_id}", response_model=WorkspaceResponse)
async def get_workspace(
    workspace_id: UUID,
    current_user: User = Depends(get_current_user),
    workspace_service: WorkspaceService = Depends(get_workspace_service)
) -> WorkspaceResponse:
    # Note: In future RBAC integrations, we would verify the current user has access to this workspace
    return await workspace_service.get_workspace(workspace_id)
