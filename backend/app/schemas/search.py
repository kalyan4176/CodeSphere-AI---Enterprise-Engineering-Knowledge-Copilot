from typing import Optional, Dict, Any
from uuid import UUID
from pydantic import BaseModel


class Citation(BaseModel):
    filename: str
    file_type: str
    storage_path: str


class SearchResult(BaseModel):
    chunk_id: UUID
    document_id: UUID
    content: str
    metadata: Dict[str, Any]
    score: Optional[float] = None
    rrf_score: float
    citation: Optional[Citation] = None
