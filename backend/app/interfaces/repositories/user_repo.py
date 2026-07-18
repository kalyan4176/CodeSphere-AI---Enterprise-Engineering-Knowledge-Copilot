from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID
from app.domain.user import User


class UserRepository(ABC):
    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        """Retrieve user by UUID."""
        pass

    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        """Retrieve user by email address."""
        pass

    @abstractmethod
    async def create(
        self, email: str, hashed_password: str, full_name: Optional[str] = None
    ) -> User:
        """Create and store a new user."""
        pass
