from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.project import Project
from app.interfaces.repositories.project_repo import ProjectRepository
from app.repositories.postgres.orm_models import ProjectORM


class PostgresProjectRepository(ProjectRepository):
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, project_id: UUID) -> Optional[Project]:
        stmt = select(ProjectORM).where(ProjectORM.id == project_id)
        result = await self.db.execute(stmt)
        project_orm = result.scalar_one_or_none()
        return Project.model_validate(project_orm) if project_orm else None

    async def list_by_workspace(self, workspace_id: UUID) -> List[Project]:
        stmt = select(ProjectORM).where(ProjectORM.workspace_id == workspace_id)
        result = await self.db.execute(stmt)
        projects = result.scalars().all()
        return [Project.model_validate(p) for p in projects]

    async def create(
        self, workspace_id: UUID, name: str, description: Optional[str] = None
    ) -> Project:
        project_orm = ProjectORM(
            workspace_id=workspace_id, name=name, description=description
        )
        self.db.add(project_orm)
        await self.db.flush()
        return Project.model_validate(project_orm)
