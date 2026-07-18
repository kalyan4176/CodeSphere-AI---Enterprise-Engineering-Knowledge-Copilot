from datetime import timedelta
from typing import Any, Dict, Optional
from app.core.exceptions import AuthenticationError, EntityAlreadyExistsError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    get_password_hash,
    verify_password,
)
from app.domain.user import User
from app.interfaces.repositories.user_repo import UserRepository


class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def register_user(
        self, email: str, password: str, full_name: Optional[str] = None
    ) -> User:
        existing_user = await self.user_repo.get_by_email(email)
        if existing_user:
            raise EntityAlreadyExistsError(
                f"User with email '{email}' already registered"
            )

        hashed_password = get_password_hash(password)
        return await self.user_repo.create(
            email=email, hashed_password=hashed_password, full_name=full_name
        )

    async def authenticate_user(self, email: str, password: str) -> User:
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise AuthenticationError("Invalid email or password")

        # user.hashed_password is accessible because it's populated on the domain entity from ORM
        # but excluded from outbound JSON schemas.
        if not verify_password(password, user.hashed_password):
            raise AuthenticationError("Invalid email or password")

        if not user.is_active:
            raise AuthenticationError("User account is disabled")

        return user

    def create_tokens(self, user: User) -> Dict[str, str]:
        access_token = create_access_token(subject=user.id)
        refresh_token = create_refresh_token(subject=user.id)
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
