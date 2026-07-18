from typing import List, Optional
from uuid import UUID
from app.core.exceptions import EntityNotFoundError
from app.domain.project import Project
from app.interfaces.repositories.project_repo import ProjectRepository
from app.interfaces.repositories.workspace_repo import WorkspaceRepository


class ProjectService:
    def __init__(
        self, project_repo: ProjectRepository, workspace_repo: WorkspaceRepository
    ):
        self.project_repo = project_repo
        self.workspace_repo = workspace_repo

    async def create_project(
        self, workspace_id: UUID, name: str, description: Optional[str] = None
    ) -> Project:
        # Verify workspace exists
        workspace = await self.workspace_repo.get_by_id(workspace_id)
        if not workspace:
            raise EntityNotFoundError(f"Workspace with ID '{workspace_id}' not found")

        return await self.project_repo.create(
            workspace_id=workspace_id, name=name, description=description
        )

    async def get_project(self, project_id: UUID) -> Project:
        project = await self.project_repo.get_by_id(project_id)
        if not project:
            raise EntityNotFoundError(f"Project with ID '{project_id}' not found")
        return project

    async def list_projects_for_workspace(self, workspace_id: UUID) -> List[Project]:
        # Verify workspace exists
        workspace = await self.workspace_repo.get_by_id(workspace_id)
        if not workspace:
            raise EntityNotFoundError(f"Workspace with ID '{workspace_id}' not found")

        return await self.project_repo.list_by_workspace(workspace_id)
