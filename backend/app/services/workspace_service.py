import re
from typing import List, Optional
from uuid import UUID
from app.core.exceptions import EntityAlreadyExistsError, EntityNotFoundError
from app.domain.workspace import Workspace
from app.interfaces.repositories.workspace_repo import WorkspaceRepository


class WorkspaceService:
    def __init__(self, workspace_repo: WorkspaceRepository):
        self.workspace_repo = workspace_repo

    async def create_workspace(self, name: str, owner_id: UUID) -> Workspace:
        base_slug = self._slugify(name)
        slug = base_slug
        suffix = 1

        # Check for slug collision and increment if necessary
        while await self.workspace_repo.get_by_slug(slug):
            slug = f"{base_slug}-{suffix}"
            suffix += 1

        return await self.workspace_repo.create(
            name=name, slug=slug, owner_id=owner_id
        )

    async def get_workspace(self, workspace_id: UUID) -> Workspace:
        workspace = await self.workspace_repo.get_by_id(workspace_id)
        if not workspace:
            raise EntityNotFoundError(f"Workspace with ID '{workspace_id}' not found")
        return workspace

    async def list_workspaces_for_user(self, user_id: UUID) -> List[Workspace]:
        return await self.workspace_repo.list_by_user(user_id)

    def _slugify(self, text: str) -> str:
        # Simple slugifier: lowercase, replace spaces and special chars with hyphens
        text = text.lower().strip()
        text = re.sub(r"[^\w\s-]", "", text)
        text = re.sub(r"[\s_-]+", "-", text)
        text = re.sub(r"^-+|-+$", "", text)
        return text if text else "workspace"
