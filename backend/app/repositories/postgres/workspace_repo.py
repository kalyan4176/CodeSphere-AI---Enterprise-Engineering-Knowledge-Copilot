from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.workspace import Workspace
from app.interfaces.repositories.workspace_repo import WorkspaceRepository
from app.repositories.postgres.orm_models import WorkspaceORM


class PostgresWorkspaceRepository(WorkspaceRepository):
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, workspace_id: UUID) -> Optional[Workspace]:
        stmt = select(WorkspaceORM).where(WorkspaceORM.id == workspace_id)
        result = await self.db.execute(stmt)
        workspace_orm = result.scalar_one_or_none()
        return Workspace.model_validate(workspace_orm) if workspace_orm else None

    async def get_by_slug(self, slug: str) -> Optional[Workspace]:
        stmt = select(WorkspaceORM).where(WorkspaceORM.slug == slug)
        result = await self.db.execute(stmt)
        workspace_orm = result.scalar_one_or_none()
        return Workspace.model_validate(workspace_orm) if workspace_orm else None

    async def list_by_user(self, user_id: UUID) -> List[Workspace]:
        stmt = select(WorkspaceORM).where(WorkspaceORM.owner_id == user_id)
        result = await self.db.execute(stmt)
        workspaces = result.scalars().all()
        return [Workspace.model_validate(w) for w in workspaces]

    async def create(self, name: str, slug: str, owner_id: UUID) -> Workspace:
        workspace_orm = WorkspaceORM(name=name, slug=slug, owner_id=owner_id)
        self.db.add(workspace_orm)
        await self.db.flush()
        return Workspace.model_validate(workspace_orm)
