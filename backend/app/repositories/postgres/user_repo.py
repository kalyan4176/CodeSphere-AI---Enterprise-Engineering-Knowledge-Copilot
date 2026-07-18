from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.user import User
from app.interfaces.repositories.user_repo import UserRepository
from app.repositories.postgres.orm_models import UserORM


class PostgresUserRepository(UserRepository):
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        stmt = select(UserORM).where(UserORM.id == user_id)
        result = await self.db.execute(stmt)
        user_orm = result.scalar_one_or_none()
        return User.model_validate(user_orm) if user_orm else None

    async def get_by_email(self, email: str) -> Optional[User]:
        stmt = select(UserORM).where(UserORM.email == email)
        result = await self.db.execute(stmt)
        user_orm = result.scalar_one_or_none()
        return User.model_validate(user_orm) if user_orm else None

    async def create(
        self, email: str, hashed_password: str, full_name: Optional[str] = None
    ) -> User:
        user_orm = UserORM(
            email=email, hashed_password=hashed_password, full_name=full_name
        )
        self.db.add(user_orm)
        await self.db.flush()  # Flushes to get the generated UUID & timestamps
        return User.model_validate(user_orm)
