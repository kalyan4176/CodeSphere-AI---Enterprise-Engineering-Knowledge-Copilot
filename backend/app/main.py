from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.api.v1 import auth, projects, workspaces, documents, search
from app.core.config import settings
from app.core.exceptions import ApplicationError
from app.core.logging import logger

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing database tables...")
    from app.db.session import engine
    from app.db.base import Base
    import app.repositories.postgres.orm_models
    try:
        async with engine.begin() as conn:
            from sqlalchemy import text
            await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables initialized successfully.")
    except Exception as e:
        logger.error(f"Error initializing database: {str(e)}")

    # Auto-initialize S3 storage bucket in MinIO
    logger.info("Initializing storage bucket...")
    from app.services.storage_service import StorageService
    try:
        storage_svc = StorageService()
        storage_svc.ensure_bucket_exists()
    except Exception as e:
        logger.error(f"Error initializing storage bucket: {str(e)}")

    # Auto-initialize Elasticsearch index
    logger.info("Initializing Elasticsearch index...")
    from app.services.index_service import IndexService
    try:
        index_svc = IndexService()
        await index_svc.ensure_index_exists()
    except Exception as e:
        logger.error(f"Error initializing Elasticsearch index: {str(e)}")
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise Engineering Knowledge Copilot Backend API",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.exception_handler(ApplicationError)
async def application_error_handler(
    request: Request, exc: ApplicationError
) -> JSONResponse:
    logger.warning(
        f"Application error on {request.url.path}: {exc.message} (status: {exc.status_code})"
    )
    return JSONResponse(
        status_code=exc.status_code, content={"detail": exc.message}
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    logger.exception(f"Unhandled error on {request.url.path}: {str(exc)}")
    return JSONResponse(
        status_code=500, content={"detail": "Internal server error occurred."}
    )


@app.get("/health", tags=["system"])
async def health_check() -> dict:
    return {"status": "healthy", "service": settings.PROJECT_NAME}


app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(workspaces.router, prefix="/api/v1/workspaces", tags=["Workspaces"])
app.include_router(projects.router, prefix="/api/v1", tags=["Projects"])
app.include_router(documents.router, prefix="/api/v1", tags=["Documents"])
app.include_router(search.router, prefix="/api/v1", tags=["Search"])
