from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID
from app.domain.workspace import Workspace


class WorkspaceRepository(ABC):
    @abstractmethod
    async def get_by_id(self, workspace_id: UUID) -> Optional[Workspace]:
        """Retrieve workspace by UUID."""
        pass

    @abstractmethod
    async def get_by_slug(self, slug: str) -> Optional[Workspace]:
        """Retrieve workspace by slug."""
        pass

    @abstractmethod
    async def list_by_user(self, user_id: UUID) -> List[Workspace]:
        """List all workspaces owned by or accessible to a user."""
        pass

    @abstractmethod
    async def create(self, name: str, slug: str, owner_id: UUID) -> Workspace:
        """Create and store a new workspace."""
        pass
