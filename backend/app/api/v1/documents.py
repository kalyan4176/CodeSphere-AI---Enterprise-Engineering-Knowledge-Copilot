from typing import List
from uuid import UUID
from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
from app.api.deps import get_current_user, get_document_service
from app.domain.user import User
from app.schemas.document import DocumentChunkResponse, DocumentResponse
from app.services.document_service import DocumentService

router = APIRouter()


@router.post(
    "/projects/{project_id}/documents/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
async def upload_document(
    project_id: UUID,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    document_service: DocumentService = Depends(get_document_service),
    current_user: User = Depends(get_current_user)
) -> DocumentResponse:
    """Uploads document to MinIO, records index entry, and triggers background AST/recursive chunking."""
    content = await file.read()
    
    # 1. Ingest document (De-duplication + S3 Upload + DB register)
    doc = await document_service.ingest_document(
        project_id=project_id, filename=file.filename, content=content
    )
    
    # 2. Queue chunking in background
    background_tasks.add_task(
        document_service.process_document_background,
        document_id=doc.id,
        content=content
    )
    
    return doc


@router.get("/projects/{project_id}/documents", response_model=List[DocumentResponse])
async def list_documents(
    project_id: UUID,
    document_service: DocumentService = Depends(get_document_service),
    current_user: User = Depends(get_current_user)
) -> List[DocumentResponse]:
    """Retrieve metadata of all indexed documents in a project."""
    return await document_service.list_documents_for_project(project_id)


@router.get("/documents/{document_id}/chunks", response_model=List[DocumentChunkResponse])
async def list_document_chunks(
    document_id: UUID,
    document_service: DocumentService = Depends(get_document_service),
    current_user: User = Depends(get_current_user)
) -> List[DocumentChunkResponse]:
    """Inspect AST or recursive text splits of a specific document (for verification)."""
    return await document_service.list_chunks_for_document(document_id)


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: UUID,
    document_service: DocumentService = Depends(get_document_service),
    current_user: User = Depends(get_current_user)
) -> None:
    """Wipe document raw data from MinIO and remove database structures."""
    await document_service.delete_document(document_id)
