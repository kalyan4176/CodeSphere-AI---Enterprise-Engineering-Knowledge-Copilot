from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class Document(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    project_id: UUID
    filename: str
    storage_path: str
    content_hash: str
    file_type: str
    size_bytes: int
    status: str = "pending"
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class DocumentChunk(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    document_id: UUID
    chunk_index: int
    content: str
    metadata: dict = Field(default_factory=dict)
    created_at: datetime
