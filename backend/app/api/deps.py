from typing import AsyncGenerator
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.core.exceptions import AuthenticationError
from app.core.security import decode_token
from app.db.session import get_db
from app.domain.user import User
from app.interfaces.repositories.project_repo import ProjectRepository
from app.interfaces.repositories.user_repo import UserRepository
from app.interfaces.repositories.workspace_repo import WorkspaceRepository
from app.interfaces.repositories.document_repo import DocumentRepository
from app.repositories.postgres.project_repo import PostgresProjectRepository
from app.repositories.postgres.user_repo import PostgresUserRepository
from app.repositories.postgres.workspace_repo import PostgresWorkspaceRepository
from app.repositories.postgres.document_repo import PostgresDocumentRepository
from app.services.auth_service import AuthService
from app.services.project_service import ProjectService
from app.services.workspace_service import WorkspaceService
from app.services.storage_service import StorageService
from app.services.parser_service import ParserService
from app.services.document_service import DocumentService
from app.services.llm_service import LLMService
from app.services.index_service import IndexService
from app.services.search_service import SearchService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


async def get_user_repository(
    db: AsyncSession = Depends(get_db)
) -> UserRepository:
    return PostgresUserRepository(db)


async def get_workspace_repository(
    db: AsyncSession = Depends(get_db)
) -> WorkspaceRepository:
    return PostgresWorkspaceRepository(db)


async def get_project_repository(
    db: AsyncSession = Depends(get_db)
) -> ProjectRepository:
    return PostgresProjectRepository(db)


async def get_document_repository(
    db: AsyncSession = Depends(get_db)
) -> DocumentRepository:
    return PostgresDocumentRepository(db)


async def get_auth_service(
    user_repo: UserRepository = Depends(get_user_repository)
) -> AuthService:
    return AuthService(user_repo)


async def get_workspace_service(
    workspace_repo: WorkspaceRepository = Depends(get_workspace_repository)
) -> WorkspaceService:
    return WorkspaceService(workspace_repo)


async def get_project_service(
    project_repo: ProjectRepository = Depends(get_project_repository),
    workspace_repo: WorkspaceRepository = Depends(get_workspace_repository)
) -> ProjectService:
    return ProjectService(project_repo, workspace_repo)


def get_storage_service() -> StorageService:
    return StorageService()


def get_parser_service() -> ParserService:
    return ParserService()


def get_llm_service() -> LLMService:
    return LLMService()


def get_index_service() -> IndexService:
    return IndexService()


async def get_document_service(
    document_repo: DocumentRepository = Depends(get_document_repository),
    project_repo: ProjectRepository = Depends(get_project_repository),
    storage_svc: StorageService = Depends(get_storage_service),
    parser_svc: ParserService = Depends(get_parser_service),
    llm_svc: LLMService = Depends(get_llm_service),
    index_svc: IndexService = Depends(get_index_service)
) -> DocumentService:
    return DocumentService(document_repo, project_repo, storage_svc, parser_svc, llm_svc, index_svc)


async def get_search_service(
    document_repo: DocumentRepository = Depends(get_document_repository),
    index_svc: IndexService = Depends(get_index_service),
    llm_svc: LLMService = Depends(get_llm_service)
) -> SearchService:
    return SearchService(document_repo, index_svc, llm_svc)


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    user_repo: UserRepository = Depends(get_user_repository)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )
    if not token:
        raise credentials_exception

    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        raise credentials_exception

    user_id_str = payload.get("sub")
    if not user_id_str:
        raise credentials_exception

    try:
        from uuid import UUID
        user_id = UUID(user_id_str)
    except ValueError:
        raise credentials_exception

    user = await user_repo.get_by_id(user_id)
    if not user:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user"
        )

    return user
