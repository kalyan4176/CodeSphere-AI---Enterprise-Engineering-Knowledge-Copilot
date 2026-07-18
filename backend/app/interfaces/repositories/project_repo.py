from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID
from app.domain.project import Project


class ProjectRepository(ABC):
    @abstractmethod
    async def get_by_id(self, project_id: UUID) -> Optional[Project]:
        """Retrieve project by UUID."""
        pass

    @abstractmethod
    async def list_by_workspace(self, workspace_id: UUID) -> List[Project]:
        """List all projects in a workspace."""
        pass

    @abstractmethod
    async def create(
        self, workspace_id: UUID, name: str, description: Optional[str] = None
    ) -> Project:
        """Create and store a new project within a workspace."""
        pass
